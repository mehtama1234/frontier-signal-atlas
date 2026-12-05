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
  resolves_sample_id?: string | null;
  resolution_evidence?: string | null;
  origin_observation?: { kind: string; id: string; sha256: string } | null;
};
type Audit = { needs_review: boolean; unresolved_sample_ids: string[]; observations: Observation[] };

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
  const [replanRuns, setReplanRuns] = useState<Record<string, string>>({});
  const submission = useRef<string | null>(null);
  const activeResolutions = useRef<Record<string, string>>({});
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
          {o.resolves_sample_id && (
            <p>Resolves reopening · <code>{o.resolves_sample_id}</code> · {o.resolution_evidence}</p>
          )}
          {o.reopen && audit?.unresolved_sample_ids.includes(o.sample_id) && (
            <div>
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
                setAudit(await request<Audit>(path));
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
