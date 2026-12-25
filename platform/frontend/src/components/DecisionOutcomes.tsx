"use client";
import { useRef, useState } from "react";
import { request, useData } from "../lib/api";

type Observation = {
  sample_id: string;
  source: string;
  observer: string;
  environment: string;
  audited: number;
  unsupported: number;
  correction_minutes: number | null;
  note: string;
  reopen: boolean;
  recorded_at: string;
  additional_evidence_required?: string | null;
  resolves_sample_id?: string | null;
  resolution_evidence?: string | null;
  origin_observation?: { kind: string; id: string; sha256: string } | null;
};
type OutcomeEvidencePin = {
  id: string;
  opening_sample_id: string;
  source_reference: string;
  source_revision: string;
  locator: string;
  excerpt_sha256: string;
  independence_attestation: string;
  independent_source_attested: boolean;
  status: string;
  evidence_class: string;
  claims_allowed: false;
  human_review_required: true;
  submitted_by: string;
  meaning_review?: { id: string; contract_version?: string; decision: string; rationale: string; reviewer_id: string; requirement_text?: string; requirement_sha256?: string; requirement_assessment?: string; claims_allowed: false; execution_authorized: false };
};
type Audit = { needs_review: boolean; unresolved_sample_ids: string[]; observations: Observation[]; evidence_pins: OutcomeEvidencePin[] };

export default function DecisionOutcomes({
  id,
  production,
  threshold,
  condition,
}: {
  id: string;
  production: boolean;
  threshold?: number | null;
  condition: string;
}) {
  const path = "/decisions/extraction/runs/" + id + "/outcomes";
  const [auditRevision, setAuditRevision] = useState(0);
  const { data: audit, error: auditLoadError, retry: retryAudit } = useData<Audit>(`${path}?refresh=${auditRevision}`);
  const [err, setError] = useState(""),
    [busy, setBusy] = useState(false);
  const [replanRuns, setReplanRuns] = useState<Record<string, string>>({});
  const [fabricRuns, setFabricRuns] = useState<Record<string, string>>({});
  const [expandedSamples, setExpandedSamples] = useState<Record<string, boolean>>({});
  const submission = useRef<string | null>(null);
  const activeResolutions = useRef<Record<string, string>>({});
  const activeEvidencePins = useRef<Record<string, string>>({});
  const refreshAudit = () => setAuditRevision((revision) => revision + 1);
  return (
    <section className="panel">
      <div className="eyebrow">Outcome monitoring</div>
      <h2>
        {audit?.needs_review
          ? "Reopen this decision"
          : "Follow-up observations"}
      </h2>
      <p>Reopen when {condition}</p>
      {threshold != null && (
        <p>
          Reopen if the share of audited briefs with unsupported claims exceeds{" "}
          {threshold}% in a sample.
        </p>
      )}
      {err && (
        <p role="alert" className="error">
          {err}
        </p>
      )}
      {auditLoadError && <div className="error request-error" role="alert">
        <span>Outcome history unavailable: {auditLoadError}</span>
        <button type="button" onClick={retryAudit}>Retry outcome history</button>
      </div>}
      {!audit && !auditLoadError && <p className="muted" role="status">Loading outcome history…</p>}
      {audit?.observations.length === 0 && (
        <p className="note">No follow-up samples recorded.</p>
      )}
      {audit?.observations.map((o) => (
        <details
          key={o.sample_id}
          open={expandedSamples[o.sample_id] ?? false}
          onToggle={(event) => {
            const open = event.currentTarget.open;
            setExpandedSamples((current) => current[o.sample_id] === open ? current : { ...current, [o.sample_id]: open });
          }}
        >
          <summary>
            {o.resolves_sample_id ? "Resolution recorded" : o.reopen ? "Reopening condition met" : "Sample recorded"} ·{" "}
            {o.environment} · {o.unsupported}/{o.audited} unsupported
          </summary>
          <p>{o.note}</p>
          <p>Evidence · {o.source}</p>
          {o.origin_observation && (
            <div className="mono">
              <p>
                Origin · {o.origin_observation.kind} ·{" "}
                <code>{o.origin_observation.id}</code>
              </p>
              <p>Origin verified source fingerprint · {o.origin_observation.sha256}</p>
              {o.origin_observation.kind === "agent_verifier_event" && (
                <a
                  href={`/agents?run=${encodeURIComponent(o.origin_observation.id.match(/^agent-run:([^:]+):node:/)?.[1] || "")}`}
                >
                  Inspect linked AgentOS run
                </a>
              )}
              {o.origin_observation.kind === "watchlist_observation" && (
                <a href={`/atlas?observation=${encodeURIComponent(o.origin_observation.id)}`}>
                  Inspect linked Atlas observation
                </a>
              )}
            </div>
          )}
          {o.additional_evidence_required && (
            <p>
              Additional evidence needed · {o.additional_evidence_required}
            </p>
          )}
          {audit?.evidence_pins.filter((pin) => pin.opening_sample_id === o.sample_id).map((pin) => (
            <div key={pin.id} className="mono">
              <p>Follow-up pin · {pin.meaning_review?.decision || "awaiting Human Review"} · {pin.evidence_class}</p>
              <p><code>{pin.source_reference}</code> · {pin.source_revision} · {pin.locator}</p>
              <p>Excerpt verified source fingerprint · <code>{pin.excerpt_sha256}</code></p>
              <p>Submitter attestation (not independently verified) · {pin.independence_attestation}</p>
              {pin.meaning_review ? <>
                <p>Reviewer · {pin.meaning_review.reviewer_id} · planning permission only; claims and execution remain disabled.</p>
                {pin.meaning_review.requirement_text && <p>Recorded requirement · <code>{pin.meaning_review.requirement_text}</code> · fingerprint <code>{pin.meaning_review.requirement_sha256}</code></p>}
                {pin.meaning_review.requirement_assessment && <p>Reviewer comparison · {pin.meaning_review.requirement_assessment}</p>}
                {pin.meaning_review.decision === "accept_for_planning" && pin.meaning_review.contract_version !== "1.5.0" && <p>This historical review did not record a requirement comparison. Add a new follow-up pin to create a current review before preparing a Fabric plan.</p>}
              </> : (
                <form onSubmit={async (ev) => {
                  ev.preventDefault(); if (busy) return; setBusy(true); setError("");
                  const form = ev.currentTarget; const d = new FormData(form);
                  try {
                    await request(`${path}/${encodeURIComponent(o.sample_id)}/evidence-pins/${encodeURIComponent(pin.id)}/reviews`, "POST", { decision: d.get("meaning_decision"), rationale: d.get("meaning_rationale"), requirement_assessment: d.get("requirement_assessment") });
                    refreshAudit();
                  } catch (e) { setError(String(e)); } finally { setBusy(false); }
                }}>
                  <fieldset disabled={busy || !o.additional_evidence_required}><h3>Human Review</h3><p>A different signed-in reviewer from the submitter must compare the pinned source with this exact recorded requirement before deciding whether it can inform planning.</p>
                    <p>Recorded requirement · <code>{o.additional_evidence_required || "No requirement recorded"}</code></p>
                    <label>Decision<select name="meaning_decision"><option value="accept_for_planning">Accept for planning</option><option value="request_more_evidence">Request more evidence</option><option value="reject">Reject</option></select></label>
                    <label>How does this source address the requirement?<textarea required minLength={10} name="requirement_assessment" /></label>
                    <label>Rationale<textarea required minLength={10} name="meaning_rationale" /></label><button className="primary">Record review</button>
                  </fieldset>
                </form>
              )}
              {pin.meaning_review?.decision === "accept_for_planning" && pin.meaning_review.contract_version === "1.5.0" && <form onSubmit={async (ev) => {
                ev.preventDefault(); if (busy) return; setBusy(true); setError(""); const d = new FormData(ev.currentTarget);
                try {
                  const run = await request<{ id: string }>(`${path}/${encodeURIComponent(o.sample_id)}/evidence-pins/${encodeURIComponent(pin.id)}/fabric-plan`, "POST", { seq_len: Number(d.get("seq_len")), batch_size: Number(d.get("batch_size")), output_tokens: Number(d.get("output_tokens")), ttft_sla_ms: Number(d.get("ttft_sla_ms")), tpot_sla_ms: Number(d.get("tpot_sla_ms")), device_memory_gb: Number(d.get("device_memory_gb")) });
                  setFabricRuns((prev) => ({ ...prev, [pin.id]: run.id }));
                } catch (e) { setError(String(e)); } finally { setBusy(false); }
              }}><fieldset disabled={busy}><h3>Prepare revised Fabric plan</h3><p>Produces repeatable simulated candidates. No candidate is selected, deployed, or treated as measured.</p>
                <label>Device memory ceiling (GB)<input required type="number" min="1" step="any" name="device_memory_gb" defaultValue="80" /></label>
                <label>Context word pieces<input required type="number" min="1" name="seq_len" defaultValue="2048" /></label>
                <label>Batch size<input required type="number" min="1" name="batch_size" defaultValue="8" /></label>
                <label>Output word pieces<input required type="number" min="1" name="output_tokens" defaultValue="128" /></label>
                <label>First-Word Wait Limit (ms)<input required type="number" min="1" step="any" name="ttft_sla_ms" defaultValue="3000" /></label>
                <label>Per-Word Speed Limit (ms)<input required type="number" min="1" step="any" name="tpot_sla_ms" defaultValue="50" /></label>
                <button className="primary">Create AgentOS plan review</button>
              </fieldset></form>}
              {fabricRuns[pin.id] && <p>AgentOS plan review created · <a href={`/agents?run=${encodeURIComponent(fabricRuns[pin.id])}`}>Open AgentOS run</a></p>}
            </div>
          ))}
          {o.resolves_sample_id && (
            <p>Resolves reopening · <code>{o.resolves_sample_id}</code> · {o.resolution_evidence}</p>
          )}
          {o.reopen && audit?.unresolved_sample_ids.includes(o.sample_id) && (
            <div>
              <form onSubmit={async (ev) => {
                ev.preventDefault();
                if (busy) return;
                setBusy(true);
                setError("");
                const form = ev.currentTarget;
                const d = new FormData(form);
                activeEvidencePins.current[o.sample_id] ??= crypto.randomUUID();
                try {
                  await request(`${path}/${encodeURIComponent(o.sample_id)}/evidence-pins`, "POST", {
                    evidence_id: activeEvidencePins.current[o.sample_id],
                    source_reference: d.get("evidence_source_reference"),
                    source_revision: d.get("evidence_source_revision"),
                    locator: d.get("evidence_locator"),
                    excerpt: d.get("evidence_excerpt"),
                    independent_source_attested: true,
                    independence_attestation: d.get("independence_attestation"),
                  });
                  refreshAudit();
                  delete activeEvidencePins.current[o.sample_id];
                  form.reset();
                } catch (e) {
                  setError(String(e));
                } finally {
                  setBusy(false);
                }
              }}>
                <fieldset disabled={busy}>
                  <h3>Pin follow-up evidence</h3>
                  <p>The excerpt is hashed and discarded. Independence is a submitter attestation and still needs Human Review.</p>
                  <label>Source reference<input required name="evidence_source_reference" /></label>
                  <label>Source revision<input required name="evidence_source_revision" /></label>
                  <label>Page, section, or line locator<input required name="evidence_locator" /></label>
                  <label>Exact excerpt to hash<textarea required name="evidence_excerpt" /></label>
                  <label>Why is this source independent?<textarea required minLength={10} name="independence_attestation" /></label>
                  <button className="primary">Pin evidence for review</button>
                </fieldset>
              </form>
              <p>Use the pinned reopening to create a local AgentOS checklist. It uses no provider, writes no external data, and waits for human review.</p>
              <button
                type="button"
                disabled={busy}
                onClick={async () => {
                  if (busy) return;
                  setBusy(true);
                  setError("");
                  try {
                    const started = await request<{ id: string }>(
                      `/departments/decisions/${encodeURIComponent(id)}/outcomes/${encodeURIComponent(o.sample_id)}/replan`,
                      "POST",
                      {},
                    );
                    setReplanRuns((previous) => ({ ...previous, [o.sample_id]: started.id }));
                  } catch (e) {
                    setError(String(e));
                  } finally {
                    setBusy(false);
                  }
                }}
              >
                Prepare local replan
              </button>
              {replanRuns[o.sample_id] && (
                <p>
                  Replan run created · <a href={`/agents?run=${encodeURIComponent(replanRuns[o.sample_id])}`}>Open AgentOS replan</a>
                </p>
              )}
            <form onSubmit={async (ev) => {
              ev.preventDefault();
              if (busy || !o.origin_observation) return;
              setBusy(true);
              setError("");
              const form = ev.currentTarget;
              const d = new FormData(form);
              activeResolutions.current[o.sample_id] ??= crypto.randomUUID();
              try {
                await request(path, "POST", {
                  sample_id: activeResolutions.current[o.sample_id],
                  source: d.get("resolution_source"),
                  observer: d.get("resolution_observer"),
                  environment: production ? "production" : "shadow",
                  audited: 1,
                  unsupported: 0,
                  correction_minutes: null,
                  condition_observed: false,
                  origin_observation: { kind: o.origin_observation.kind, id: o.origin_observation.id },
                  resolves_sample_id: o.sample_id,
                  resolution_evidence: d.get("resolution_evidence"),
                  note: d.get("resolution_note"),
                });
                refreshAudit();
                delete activeResolutions.current[o.sample_id];
                form.reset();
              } catch (e) {
                setError(String(e));
              } finally {
                setBusy(false);
              }
            }}>
              <fieldset disabled={busy}>
                <h3>Resolve this reopening</h3>
                <p>Keep the pinned origin above and record evidence that addresses: {o.additional_evidence_required}</p>
                <label>Resolution evidence reference<input required name="resolution_source" /></label>
                <label>Resolution evidence<textarea required name="resolution_evidence" /></label>
                <label>Observer<input required name="resolution_observer" /></label>
                <label>Outcome note<textarea required name="resolution_note" /></label>
                <button className="primary">Record resolution</button>
              </fieldset>
            </form>
            </div>
          )}
          <small>
            {o.observer} · {new Date(o.recorded_at).toLocaleString()} ·
            correction time{" "}
            {o.correction_minutes == null
              ? "unmeasured"
              : o.correction_minutes + " minutes"}
          </small>
        </details>
      ))}
      {audit && <details>
        <summary>Record an audited sample</summary>
        <form
          onSubmit={async (ev) => {
            ev.preventDefault();
            if (busy) return;
            setBusy(true);
            setError("");
            const form = ev.currentTarget,
              d = new FormData(form);
            submission.current ??= crypto.randomUUID();
            try {
              await request(path, "POST", {
                sample_id: submission.current,
                source: d.get("source"),
                observer: d.get("observer"),
                environment: d.get("environment"),
                audited: Number(d.get("audited")),
                unsupported: Number(d.get("unsupported")),
                correction_minutes:
                  d.get("minutes") === "" ? null : Number(d.get("minutes")),
                note: d.get("note"),
                condition_observed: d.has("condition"),
              });
              refreshAudit();
              submission.current = null;
              form.reset();
            } catch (e) {
              setError(String(e));
            } finally {
              setBusy(false);
            }
          }}
        >
          <fieldset disabled={busy}>
            <div className="controls">
              <label>
                Observation environment
                <select name="environment">
                  <option value="shadow">Shadow evaluation</option>
                  {production && (
                    <option value="production">Production pilot</option>
                  )}
                </select>
              </label>
              <label>
                Audited briefs
                <input required type="number" min="1" name="audited" />
              </label>
              <label>
                Briefs with unsupported claims
                <input required type="number" min="0" name="unsupported" />
              </label>
            </div>
            <label>
              Sample or evidence reference
              <input required name="source" />
            </label>
            <label>
              Observer
              <input required name="observer" />
            </label>
            <label>
              Measured correction minutes (optional)
              <input type="number" min="0" step="any" name="minutes" />
            </label>
            <label>
              Observed outcome
              <textarea required name="note" />
            </label>
            <label>
              <input type="checkbox" name="condition" />
              The signed reopening condition occurred in this sample.
            </label>
            <button className="primary">Save observation</button>
          </fieldset>
        </form>
      </details>}
    </section>
  );
}
