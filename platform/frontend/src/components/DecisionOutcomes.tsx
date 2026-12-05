"use client";
import { useEffect, useRef, useState } from "react";
import { request } from "../lib/api";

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
  origin_observation?: { kind: string; id: string; sha256: string } | null;
};
type Audit = { needs_review: boolean; observations: Observation[] };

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
  const [audit, setAudit] = useState<Audit>(),
    [err, setError] = useState(""),
    [busy, setBusy] = useState(false);
  const submission = useRef<string | null>(null);
  useEffect(() => {
    const c = new AbortController();
    request<Audit>(path, "GET", undefined, c.signal)
      .then(setAudit)
      .catch((e) => {
        if (!c.signal.aborted) setError(String(e));
      });
    return () => c.abort();
  }, [path]);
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
      {audit?.observations.length === 0 && (
        <p className="note">No follow-up samples recorded.</p>
      )}
      {audit?.observations.map((o) => (
        <details key={o.sample_id}>
          <summary>
            {o.reopen ? "Reopening condition met" : "Sample recorded"} ·{" "}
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
              <p>Origin SHA-256 · {o.origin_observation.sha256}</p>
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
          <small>
            {o.observer} · {new Date(o.recorded_at).toLocaleString()} ·
            correction time{" "}
            {o.correction_minutes == null
              ? "unmeasured"
              : o.correction_minutes + " minutes"}
          </small>
        </details>
      ))}
      <details>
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
              const state = await request<Audit>(path);
              setAudit(state);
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
      </details>
    </section>
  );
}
