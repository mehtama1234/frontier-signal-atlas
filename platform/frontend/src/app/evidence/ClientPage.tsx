"use client";
import { useState } from "react";
import Link from "next/link";
import { downloadArchive, request, uploadArchive, useData } from "../../lib/api";

type Review = { id: string; decision: string; reviewer: string; rationale: string; created_at: string };
type Bundle = {
  id: string;
  bundle_sha256: string;
  archive_sha256: string;
  verification_report_sha256: string;
  verification_report: Record<string, unknown>;
  evidence_class: string;
  host_attestation: string;
  uploaded_by: string;
  review_status: string;
  reviews: Review[];
  created_at: string;
};
type Signal = { id: string; title?: string; status?: string; claim?: string; description?: string };
type Candidate = {
  id: string;
  signal_id: string;
  proposed_status: string;
  observed_value: number;
  unit: string;
  review_status: string;
  hardware_evidence_link: { bundle_id: string; bundle_sha256: string; review_id: string; evidence_class: string };
};
const metrics = ["mean_elapsed_s", "quality_passes", "quality_failures", "successes", "failures", "attempts"] as const;

function Digest({ label, value }: { label: string; value: string }) {
  return <div className="digest"><span className="muted">{label}</span><code>{value}</code></div>;
}

export default function HardwareEvidencePage() {
  const [refresh, setRefresh] = useState(0);
  const { data: bundles, error: bundleError, retry: retryBundles } = useData<Bundle[]>(`/atlas/hardware-evidence?refresh=${refresh}`);
  const { data: signals, error: signalError, retry: retrySignals } = useData<Signal[]>(`/atlas/watchlist?refresh=${refresh}`);
  const [selectedId, setSelectedId] = useState("");
  const [busy, setBusy] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [reviewDecision, setReviewDecision] = useState<"accept" | "revise" | "reject">("accept");
  const [reviewRationale, setReviewRationale] = useState("");
  const [signalId, setSignalId] = useState("");
  const [condition, setCondition] = useState<"baseline" | "speculative">("baseline");
  const [metric, setMetric] = useState<(typeof metrics)[number]>("mean_elapsed_s");
  const [candidateStatus, setCandidateStatus] = useState("watching");
  const [candidateRationale, setCandidateRationale] = useState("");
  const [candidateResult, setCandidateResult] = useState<Candidate | null>(null);
  const selected = bundles?.find((bundle) => bundle.id === selectedId) ?? bundles?.[0];
  const accessError = [bundleError, signalError].find((value) =>
    value && (/reviewer session required|not allowed for the connected reviewer/i.test(value)),
  );
  const refreshed = () => setRefresh((value) => value + 1);
  const perform = async (label: string, action: () => Promise<unknown>, success: string) => {
    setBusy(label); setError(""); setMessage("");
    try { await action(); setMessage(success); refreshed(); }
    catch (cause) { setError(cause instanceof Error ? cause.message : String(cause)); }
    finally { setBusy(""); }
  };

  return <>
    <div className="eyebrow">AtlasOS · evidence intake</div>
    <h1>Hardware evidence</h1>
    <p className="intro">Retain a measurement bundle, verify its integrity, collect an independent review, then derive an unverified Watchlist candidate from a reported metric.</p>
    <div className="panel evidence-boundary"><strong>Evidence boundary</strong><p>Integrity verification checks package structure and hashes. It does not prove scientific validity, physical hardware identity, or the truth of a measurement. Accepted reviews and derived observations do not change canonical Watchlist status or authorize claims.</p></div>

    {message && <div className="panel evidence-success" role="status">{message}</div>}
    {(error || accessError) && <div className="panel error" role="alert">{error || accessError}</div>}

    <section className="panel">
      <div className="eyebrow">01 · Submit</div><h2>Upload a verified bundle</h2>
      <p className="muted">Choose the bundle ZIP containing <code>manifest.json</code>, <code>measurements.json</code>, and <code>artifact-index.json</code>. The API enforces a 32 MB archive limit.</p>
      <label htmlFor="hardware-bundle">Measurement bundle (.zip)</label>
      <input id="hardware-bundle" type="file" accept=".zip,application/zip" disabled={Boolean(busy)} onChange={(event) => {
        const file = event.target.files?.[0]; if (!file) return;
        void perform("upload", () => uploadArchive(file), `Bundle submitted: ${file.name}`);
        event.currentTarget.value = "";
      }} />
      <span className="muted evidence-inline">Sign in with a reviewer key that has evidence.submit.</span>
    </section>

    <section className="panel">
      <div className="row"><div><div className="eyebrow">02 · Inspect</div><h2>Retained bundles</h2></div><button disabled={Boolean(busy)} onClick={refreshed}>Refresh</button></div>
      {bundles?.length ? <div className="evidence-bundle-grid">{bundles.map((bundle) => <button key={bundle.id} className={`card click evidence-bundle ${selected?.id === bundle.id ? "sel" : ""}`} onClick={() => setSelectedId(bundle.id)}>
        <div className="row"><strong>{bundle.id}</strong><span className="pill">{bundle.review_status}</span></div>
        <p className="muted">{bundle.evidence_class} · host attestation: {bundle.host_attestation}</p>
        <small>{new Date(bundle.created_at).toLocaleString()}</small>
      </button>)}</div> : bundleError ? (
        <div className="error request-error" role="alert">
          <span>Bundle list unavailable: {bundleError} Check your reviewer access, then retry.</span>
          <button type="button" onClick={retryBundles}>Retry retained bundles</button>
        </div>
      ) : !bundles ? (
        <p className="muted" role="status">Loading retained evidence bundles…</p>
      ) : (
        <p className="empty" role="status">No bundles are retained for this reviewer yet.</p>
      )}
      {selected && <div className="evidence-detail">
        <div className="row"><h3>Bundle details</h3><button disabled={Boolean(busy)} onClick={() => void perform("download", async () => {
          const blob = await downloadArchive(selected.id); const href = URL.createObjectURL(blob); const anchor = document.createElement("a"); anchor.href = href; anchor.download = `${selected.archive_sha256}.zip`; anchor.click(); URL.revokeObjectURL(href);
        }, "Verified archive downloaded.")}>Download archive</button></div>
        <Digest label="Bundle verified source fingerprint" value={selected.bundle_sha256}/><Digest label="Archive verified source fingerprint" value={selected.archive_sha256}/><Digest label="Verification report fingerprint" value={selected.verification_report_sha256}/>
        <div className="row evidence-tags"><span className="pill">Verification: {String(selected.verification_report.verification_status ?? "unknown")}</span><span className="pill">Evidence class: {selected.evidence_class}</span><span className="pill">Submitted by: {selected.uploaded_by}</span></div>
        <details><summary>Verification report</summary><pre>{JSON.stringify(selected.verification_report, null, 2)}</pre></details>
        <h3>Independent review history</h3>
        {selected.reviews.length ? <table><thead><tr><th>Decision</th><th>Reviewer</th><th>Rationale</th><th>Created</th></tr></thead><tbody>{selected.reviews.map((review) => <tr key={review.id}><td>{review.decision}</td><td>{review.reviewer}</td><td>{review.rationale}</td><td>{new Date(review.created_at).toLocaleString()}</td></tr>)}</tbody></table> : <p className="muted">No review recorded.</p>}
      </div>}
    </section>

    {selected && <section className="columns evidence-columns">
      <div className="panel"><div className="eyebrow">03 · Review</div><h2>Independent evidence review</h2>
        <p className="muted">The API rejects review by the same reviewer who submitted the bundle. Review binds to both stored digests below.</p>
        <label>Decision<select value={reviewDecision} onChange={(event) => setReviewDecision(event.target.value as typeof reviewDecision)}><option value="accept">Accept</option><option value="revise">Request revision</option><option value="reject">Reject</option></select></label>
        <label>Rationale<textarea value={reviewRationale} onChange={(event) => setReviewRationale(event.target.value)} maxLength={4000} placeholder="Explain what you checked and why this decision follows." /></label>
        <button disabled={Boolean(busy) || !reviewRationale.trim()} onClick={() => void perform("review", () => request(`/atlas/hardware-evidence/${encodeURIComponent(selected.id)}/reviews`, "POST", { bundle_sha256: selected.bundle_sha256, verification_report_sha256: selected.verification_report_sha256, decision: reviewDecision, rationale: reviewRationale }), "Independent review recorded.")}>{busy === "review" ? "Saving…" : "Record review"}</button>
      </div>
      <div className="panel"><div className="eyebrow">04 · Candidate</div><h2>Derive a Watchlist candidate</h2>
        <p className="muted">Requires the latest independent review to accept. The candidate remains <code>candidate_unverified</code> and cannot change the canonical signal status.</p>
        <label>Watchlist signal<select value={signalId} onChange={(event) => setSignalId(event.target.value)}><option value="">Choose a signal</option>{signals?.map((signal) => <option key={signal.id} value={signal.id}>{signal.id}{signal.title ? ` · ${signal.title}` : ""}</option>)}</select></label>
        {signalError && <div className="error request-error" role="alert">
          <span>Watchlist signals unavailable: {signalError} Check that the reviewer has candidate.read.</span>
          <button type="button" onClick={retrySignals}>Retry Watchlist signals</button>
        </div>}
        {signals && signals.length === 0 && <p className="muted" role="status">No Watchlist signals are available for this reviewer.</p>}
        <label>Proposed status<select value={candidateStatus} onChange={(event) => setCandidateStatus(event.target.value)}>{["watching", "confirmed", "falsified", "inconclusive"].map((status) => <option key={status}>{status}</option>)}</select></label>
        <div className="row evidence-selects"><label>Condition<select value={condition} onChange={(event) => setCondition(event.target.value as typeof condition)}><option>baseline</option><option>speculative</option></select></label><label>Metric<select value={metric} onChange={(event) => setMetric(event.target.value as typeof metric)}>{metrics.map((value) => <option key={value}>{value}</option>)}</select></label></div>
        <label>Candidate rationale<textarea value={candidateRationale} onChange={(event) => setCandidateRationale(event.target.value)} maxLength={2000} placeholder="Describe how this value bears on the selected signal." /></label>
        <button disabled={Boolean(busy) || !signalId || !candidateRationale.trim()} onClick={() => {
          setCandidateResult(null);
          void perform("candidate", async () => {
            const result = await request<Candidate>(`/atlas/hardware-evidence/${encodeURIComponent(selected.id)}/watchlist-candidates`, "POST", { signal_id: signalId, proposed_status: candidateStatus, condition, metric, rationale: candidateRationale });
            setCandidateResult(result);
            return result;
          }, "Unverified Watchlist candidate created.");
        }}>{busy === "candidate" ? "Creating…" : "Create unverified candidate"}</button>
        {candidateResult && <div className="card evidence-candidate-result" role="status">
          <div className="eyebrow">Candidate saved</div>
          <strong>{candidateResult.observed_value} {candidateResult.unit} · {candidateResult.proposed_status}</strong>
          <p className="muted">{candidateResult.id} · {candidateResult.review_status}</p>
          <p className="muted">Linked review {candidateResult.hardware_evidence_link.review_id} and bundle {candidateResult.hardware_evidence_link.bundle_id} · {candidateResult.hardware_evidence_link.evidence_class}</p>
          <Link className="action evidence-link" href={`/atlas?observation=${encodeURIComponent(candidateResult.id)}`}>Inspect this Watchlist candidate →</Link>
        </div>}
      </div>
    </section>}
  </>;
}
