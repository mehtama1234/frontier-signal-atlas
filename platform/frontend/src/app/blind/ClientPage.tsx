"use client";

import { useEffect, useRef, useState } from "react";
import { StateBanner } from "../../components/signal-desk-ui/StateBanner";
import { EvSealedBoard } from "../../components/signal-desk-ui/EvSealedBoard";
import { request, useData } from "../../lib/api";
import { ROOFLINEOS_ORIGIN } from "../../components/CommandPalette";

type Phase = "verify" | "correct" | "escalate";
type Item = {
  session_id: string;
  completed: number;
  total: number;
  item?: string;
  question?: string;
  lines?: Record<string, string>;
  selection?: string;
};
type IncomingDriftProposal = {
  proposal_id: string;
  proposal_sha256: string;
  source_run_id: number;
  source_module: string;
  hardware_id: string;
  disproof_signal: string;
  target_atlas_slug: string;
  reason: string;
  status: string;
  claims_allowed: boolean;
};

function decodeBase64UrlJson(encoded: string): IncomingDriftProposal | null {
  try {
    const normalized = encoded.replace(/-/g, "+").replace(/_/g, "/");
    const pad = normalized.length % 4 === 0 ? "" : "=".repeat(4 - (normalized.length % 4));
    const binary = atob(normalized + pad);
    const bytes = Uint8Array.from(binary, (c) => c.charCodeAt(0));
    const parsed = JSON.parse(new TextDecoder().decode(bytes)) as Partial<IncomingDriftProposal>;
    if (!parsed || typeof parsed.proposal_id !== "string" || typeof parsed.proposal_sha256 !== "string") {
      return null;
    }
    return {
      proposal_id: parsed.proposal_id,
      proposal_sha256: parsed.proposal_sha256,
      source_run_id: Number(parsed.source_run_id || 0),
      source_module: String(parsed.source_module || "unknown"),
      hardware_id: String(parsed.hardware_id || "unknown"),
      disproof_signal: String(parsed.disproof_signal || "triggers_disproof"),
      target_atlas_slug: String(parsed.target_atlas_slug || ""),
      reason: String(parsed.reason || ""),
      status: String(parsed.status || "draft_awaiting_meaning_review"),
      claims_allowed: Boolean(parsed.claims_allowed),
    };
  } catch {
    return null;
  }
}

const endpoint = "/decisions/extraction";
const empty = () => ({ verify: 0, correct: 0, escalate: 0 });

export default function BlindReview() {
  const { data: reviewer, error: reviewerError } = useData<{ reviewer_id: string }>("/reviewer/identity");
  const [run, setRun] = useState("");
  const [view, setView] = useState<Item>();
  const [choice, setChoice] = useState("");
  const [phase, setPhase] = useState<Phase>("verify");
  const [fallback, setFallback] = useState("");
  const [live, setLive] = useState(false);
  const [busy, setBusy] = useState(false);
  const [restoreStatus, setRestoreStatus] = useState<"idle" | "loading" | "failed">("idle");
  const [error, setError] = useState("");
  const [incomingDrift, setIncomingDrift] = useState<IncomingDriftProposal | null>(null);
  const stamp = useRef<number | null>(null);
  const elapsed = useRef(empty());
  const activePhase = useRef<Phase>("verify");
  const itemId = useRef("");
  const pending = useRef<Record<string, unknown> | null>(null);

  const interruption = useRef({ count: 0, seconds: 0, since: 0 });

  function stopClock() {
    if (stamp.current !== null) {
      elapsed.current[activePhase.current] += (performance.now() - stamp.current) / 1000;
      stamp.current = null;

    }
    setLive(false);
  }
  function pause() {
    if (stamp.current === null) return;
    stopClock();
    interruption.current.count += 1;
    interruption.current.since = Date.now();
    sessionStorage.setItem("blind-clock:" + itemId.current, JSON.stringify({
      elapsed: elapsed.current, phase: activePhase.current, interruption: interruption.current
    }));
  }
  function begin(next: Phase) {
    stopClock();
    if (interruption.current.since) {
      interruption.current.seconds += Math.max(0, Date.now() - interruption.current.since) / 1000;
      interruption.current.since = 0;
    }
    activePhase.current = next;
    setPhase(next);
    stamp.current = performance.now();
    setLive(true);
  }
  function display(item: Item) {
    stamp.current = null;
    itemId.current = item.item || "";
    const saved = sessionStorage.getItem("blind-clock:" + itemId.current);
    const snapshot = saved ? JSON.parse(saved) : null;
    elapsed.current = snapshot?.elapsed ?? snapshot ?? empty();
    interruption.current = snapshot?.interruption ?? { count: 0, seconds: 0, since: 0 };
    activePhase.current = snapshot?.phase ?? "verify";
    setPhase(activePhase.current);
    setLive(false);
    setChoice(item.selection || "");
    setFallback("");
    setView(item);
    setRestoreStatus("idle");
    pending.current = null;
  }
  async function restoreSavedSession(sessionRun = run) {
    const saved = localStorage.getItem("blind-session:" + sessionRun);
    if (!saved) { setRestoreStatus("idle"); return; }
    setRestoreStatus("loading"); setError("");
    try {
      display(await request<Item>(endpoint + "/blind/" + saved));
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
      setRestoreStatus("failed");
    }
  }
  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const id = params.get("run") || "";
    setRun(id);
    void restoreSavedSession(id);
    const driftEncoded = params.get("drift_b64");
    if (driftEncoded) {
      const decoded = decodeBase64UrlJson(driftEncoded);
      if (decoded) setIncomingDrift(decoded);
    }
    const hidden = () => { if (document.hidden) pause(); };
    window.addEventListener("blur", pause);
    window.addEventListener("pagehide", pause);
    document.addEventListener("visibilitychange", hidden);
    return () => {
      window.removeEventListener("blur", pause);
      window.removeEventListener("pagehide", pause);
      document.removeEventListener("visibilitychange", hidden);
    };
  }, []);
  async function start() {
    setBusy(true); setError("");
    try {
      const item = await request<Item>(endpoint + "/runs/" + encodeURIComponent(run) + "/blind",
        "POST", { reviewer: "authenticated reviewer" });
      localStorage.setItem("blind-session:" + run, item.session_id);
      window.history.replaceState(null, "", `/blind?run=${encodeURIComponent(run)}`);
      display(item);
    } catch (e) { setError(String(e)); } finally { setBusy(false); }
  }
  async function startCascadeV4() {
    setBusy(true); setError("");
    try {
      const published = await request<{ id: string }>(endpoint + "/published-v4", "POST");
      setRun(published.id);
      const item = await request<Item>(
        endpoint + "/runs/" + encodeURIComponent(published.id) + "/blind",
        "POST",
        { reviewer: "authenticated reviewer" }
      );
      localStorage.setItem("blind-session:" + published.id, item.session_id);
      window.history.replaceState(null, "", `/blind?run=${encodeURIComponent(published.id)}`);
      display(item);
    } catch (e) { setError(String(e)); } finally { setBusy(false); }
  }
  async function submit(resolution: string) {
    if (!view?.item) return;
    stopClock(); setBusy(true); setError("");
    pending.current ??= {
      item: view.item, final_selection: choice || "ABSENT", resolution,
      interruptions: interruption.current.count, paused_seconds: interruption.current.seconds,
      verify_seconds: elapsed.current.verify, correct_seconds: elapsed.current.correct,
      escalate_seconds: elapsed.current.escalate,
      fallback_cost_usd: fallback.trim() === "" ? null : Number(fallback)
    };
    try {
      const next = await request<Item>(endpoint + "/blind/" + view.session_id, "POST", pending.current);
      sessionStorage.removeItem("blind-clock:" + view.item);
      display(next);
    } catch (e) { setError(String(e)); } finally { setBusy(false); }
  }
  return <main className="panel">
    <h1>Blinded extraction review</h1>
    <p className="intro">Review a frozen comparison without seeing which system produced each answer. Your judgments stay tied to this reviewer session; system assignments appear only in the completed receipt.</p>
    {incomingDrift && (
      <section className="drift-banner" data-testid="incoming-drift-feedback-banner" role="region" aria-label="Incoming RooflineOS drift feedback proposal">
        <StateBanner
          tone="hold"
          label={incomingDrift.status}
          meaning="claims_allowed: false"
          head={`Incoming RooflineOS Drift Proposal · ${incomingDrift.proposal_id}`}
          line={`${incomingDrift.reason} (Source Run #${incomingDrift.source_run_id} · ${incomingDrift.source_module} on ${incomingDrift.hardware_id} · Signal: ${incomingDrift.disproof_signal} · Target: ${incomingDrift.target_atlas_slug || "unspecified"} · SHA-256: ${incomingDrift.proposal_sha256})`}
        />
        <div className="drift-banner-actions">
          <a
            href={`${ROOFLINEOS_ORIGIN}/?tab=mission&run_id=${incomingDrift.source_run_id}`}
            target="_blank"
            rel="noopener noreferrer"
            className="journey-switch"
          >
            Inspect Run #{incomingDrift.source_run_id} in RooflineOS ↗
          </a>
          <button type="button" className="btn-inline" onClick={() => setIncomingDrift(null)}>
            Dismiss banner
          </button>
        </div>
      </section>
    )}
    <details style={{ margin: "10px 0 16px" }} data-testid="atlas-evsealed-reference">
      <summary className="btn-inline" style={{ display: "inline-block" }}>
        Signal Desk Reference Board: Sealed Predictions (EvSealed)
      </summary>
      <div style={{ marginTop: "10px", overflowX: "auto" }}>
        <EvSealedBoard />
      </div>
    </details>
    {reviewer?.reviewer_id
      ? <p className="tag" role="status">Signed in as {reviewer.reviewer_id}; this account is recorded as the reviewer.</p>
      : <p className={reviewerError ? "error" : "muted"} role={reviewerError ? "alert" : "status"}>{reviewerError || "Checking reviewer access…"}</p>}
    {error && <p role="alert">{error}</p>}
    {!view && restoreStatus === "loading" && <p role="status">Restoring your saved review…</p>}
    {!view && restoreStatus === "failed" && <button type="button" disabled={busy} onClick={() => void restoreSavedSession()}>
      Retry restoring saved review
    </button>}
    {!view && restoreStatus === "idle" && <>
      <form onSubmit={ev => { ev.preventDefault(); void start(); }}>
        <label>Comparison ID<input value={run} required onChange={e=>setRun(e.target.value)}/></label>
        <button disabled={busy || !reviewer?.reviewer_id || !run.trim()}>Start review</button>
      </form>
      <div style={{ marginTop: "0.75rem" }}>
        <button type="button" disabled={busy || !reviewer?.reviewer_id} onClick={() => void startCascadeV4()}>
          Start Blinded Cascade v4 Session
        </button>
      </div>
    </>}
    {view && !view.item && <><h2>Review complete</h2><p>{view.completed} judgments recorded.</p>
      <p>Use session ID <code>{view.session_id}</code> to attach the timed judgments to this comparison.</p>
      <a href={"/api/v1"+endpoint+"/blind/"+view.session_id+"/receipt"}>Open review receipt</a> · <a href="/">Return to decision desk</a></>}
    {view?.item && <><p>Question {view.completed + 1} of {view.total}</p>
      <div className="blind-progress">
        <progress value={view.completed} max={view.total} aria-label="Review progress" />
        <span className="muted">{view.completed} of {view.total} recorded</span>
      </div>
      {!live && <button disabled={busy || !!pending.current} onClick={()=>begin(phase)}>Resume timed {phase === "verify" ? "verification" : phase === "correct" ? "correction" : "escalation"}</button>}
      {live && <><button onClick={pause}>Pause timer</button><h2>{view.question}</h2>
        <p>Extractor selection <strong>{view.selection}</strong></p>
        {Object.entries(view.lines || {}).map(([label,line])=><p key={label}><b>{label}</b> {line}</p>)}
        {phase === "verify" && <>
          <button disabled={busy || ![...Object.keys(view.lines || {}),"ABSENT"].includes(view.selection || "")} onClick={()=>submit("accept")}>Accept as supplied</button>
          <button onClick={()=>begin("correct")}>Start correction</button>
        </>}
        {phase !== "escalate" && <button onClick={()=>begin("escalate")}>Start escalation</button>}
        {phase === "escalate" && <label>Measured fallback charge in USD (leave blank if unknown)
          <input type="number" min="0" step="any" value={fallback} onChange={e=>setFallback(e.target.value)}/></label>}
        {phase !== "verify" && <><label>Final selection<select value={choice} onChange={e=>setChoice(e.target.value)}>
          <option value="">Select a line</option>{[...Object.keys(view.lines || {}),"ABSENT"].map(x=><option key={x}>{x}</option>)}
        </select></label><button disabled={busy || ![...Object.keys(view.lines || {}),"ABSENT"].includes(choice)}
          onClick={()=>submit(phase === "correct" ? "correct" : "escalated")}>Accept final selection</button></>}
        <button disabled={busy} onClick={()=>submit("unresolved")}>Leave unresolved</button>
      </>}
      {pending.current && error && <button disabled={busy} onClick={()=>submit("unresolved")}>Retry saved judgment</button>}
    </>}
  </main>;
}
