"use client";

import type { LabRun } from "../../lib/api";
import {
  buildReplayComparisonPayload,
  canSubmitDisposition,
  DISPOSITION_OUTCOME_OPTIONS,
  formatLabStatus,
  getDispositionDraft,
  getReplayResolutionState,
  MAX_DISPOSITION_RATIONALE_LENGTH,
  MIN_DISPOSITION_RATIONALE_LENGTH,
  type DispositionDraft,
} from "./labsHelpers";

type LabExecutionHistorySectionProps = {
  runs: LabRun[] | undefined;
  error: string;
  onRetry: () => void;
  dispositionDrafts: Record<string, DispositionDraft>;
  dispositionBusy: string;
  dispositionError: string;
  onDraftChange: (executionId: string, draft: DispositionDraft) => void;
  onRecordDisposition: (executionId: string) => void | Promise<void>;
};

export function LabExecutionHistorySection({
  runs,
  error,
  onRetry,
  dispositionDrafts,
  dispositionBusy,
  dispositionError,
  onDraftChange,
  onRecordDisposition,
}: LabExecutionHistorySectionProps) {
  return (
    <section className="panel" aria-label="Lab execution history">
      <h2>Recent lab executions</h2>
      {dispositionError ? (
        <p className="error" role="alert">
          {dispositionError}
        </p>
      ) : null}
      {error && (
        <div className="error request-error" role="alert">
          <span>Recent lab executions unavailable: {error}</span>
          <button type="button" onClick={onRetry}>
            Retry lab history
          </button>
        </div>
      )}
      {!runs && !error && (
        <p className="muted" role="status">
          Loading recent lab executions…
        </p>
      )}
      {runs?.length === 0 && (
        <p className="empty" role="status">
          No lab executions recorded for this tenant.
        </p>
      )}
      {!!runs?.length && (
        <div className="scroll">
          <table>
            <thead>
              <tr>
                <th>Lab / lineage</th>
                <th>Status</th>
                <th>Updated</th>
                <th>Details and disposition</th>
              </tr>
            </thead>
            <tbody>
              {runs.map((run) => {
                const lastEvent = run.events[run.events.length - 1];
                const resolution = getReplayResolutionState(run);
                const draft = getDispositionDraft(dispositionDrafts, run.execution_id);

                return (
                  <tr key={run.execution_id} id={`lab-run-${run.execution_id}`}>
                    <td>
                      {run.lab_id}
                      {run.replay_of_execution_id ? (
                        <div>
                          Replay of{" "}
                          <a href={`#lab-run-${run.replay_of_execution_id}`}>
                            {run.replay_of_execution_id}
                          </a>
                        </div>
                      ) : null}
                      {run.replay_children?.map((child) => (
                        <div key={child.execution_id}>
                          Replay →{" "}
                          <a href={`#lab-run-${child.execution_id}`}>
                            {child.execution_id}
                          </a>{" "}
                          · {formatLabStatus(child.status)}
                        </div>
                      ))}
                    </td>
                    <td>{formatLabStatus(run.status)}</td>
                    <td>
                      <time dateTime={lastEvent.at}>
                        {new Date(lastEvent.at).toLocaleString()}
                      </time>
                    </td>
                    <td>
                      {run.reason || "—"}
                      {run.result ? (
                        <details>
                          <summary>
                            Recorded result · {formatLabStatus(run.result.evidence_class)}
                          </summary>
                          <p>{run.result.takeaway || "No takeaway recorded."}</p>
                          <pre>{JSON.stringify(run.result.metrics, null, 2)}</pre>
                        </details>
                      ) : null}
                      {run.replay_children?.length
                        ? run.replay_children.map((child) => {
                            const replay = runs.find(
                              (candidate) => candidate.execution_id === child.execution_id,
                            );
                            return (
                              <details key={`compare-${child.execution_id}`}>
                                <summary>Compare original with replay</summary>
                                <p>
                                  Original: {formatLabStatus(run.status)} · replay:{" "}
                                  {formatLabStatus(child.status)}
                                </p>
                                <p>
                                  Original result:{" "}
                                  {run.result?.takeaway || "No result was recorded."}
                                </p>
                                <p>
                                  Replay result:{" "}
                                  {replay?.result?.takeaway || "No result was recorded."}
                                </p>
                                <details>
                                  <summary>Recorded metric comparison</summary>
                                  <pre>
                                    {JSON.stringify(
                                      buildReplayComparisonPayload(run, replay),
                                      null,
                                      2,
                                    )}
                                  </pre>
                                </details>
                              </details>
                            );
                          })
                        : null}
                      {run.disposition ? (
                        <section aria-label={`Final disposition for ${run.execution_id}`}>
                          <strong>
                            Final disposition · {formatLabStatus(run.disposition.outcome)}
                          </strong>
                          <p>{run.disposition.rationale}</p>
                          <p className="muted">
                            Recorded by {run.disposition.created_by} ·{" "}
                            {new Date(run.disposition.created_at).toLocaleString()}
                          </p>
                          <p className="muted">
                            Evidence digests · source{" "}
                            {run.disposition.source_metrics_sha256 || "none"} · replay{" "}
                            {run.disposition.replay_metrics_sha256 || "none"}
                          </p>
                          {run.audit_packet_links?.map((link) => (
                            <details key={link.link_id}>
                              <summary>
                                Verified audit packet source record ·{" "}
                                {link.integrity_valid ? "integrity valid" : "integrity failed"}
                              </summary>
                              <p>
                                <a href={link.review_href}>
                                  Inspect reviewed packet {link.packet_id} in Operations
                                </a>
                              </p>
                              <p>Packet verified source fingerprint · {link.packet_sha256}</p>
                              <p>
                                Payload · {link.payload_sha256} · manifest ·{" "}
                                {link.manifest_sha256}
                              </p>
                              <p>
                                Independent review · {link.review_decision_id} by{" "}
                                {link.reviewer} · {link.review_decision_sha256}
                              </p>
                              <p>
                                Disposition · {link.disposition_id} ·{" "}
                                {link.disposition_sha256}
                              </p>
                              <p>
                                Link · {link.link_sha256} · evidence class ·{" "}
                                {link.evidence_class}
                              </p>
                            </details>
                          ))}
                        </section>
                      ) : null}
                      {resolution.needsResolution && resolution.replayChild ? (
                        resolution.isTerminal ? (
                          <section aria-label={`Resolve replay pair ${run.execution_id}`}>
                            <h3>Record final disposition</h3>
                            <label>
                              Outcome{" "}
                              <select
                                value={draft.outcome}
                                onChange={(event) =>
                                  onDraftChange(run.execution_id, {
                                    ...draft,
                                    outcome: event.target.value,
                                  })
                                }
                              >
                                {DISPOSITION_OUTCOME_OPTIONS.map((option) => (
                                  <option key={option.value} value={option.value}>
                                    {option.label}
                                  </option>
                                ))}
                              </select>
                            </label>
                            <label>
                              Rationale{" "}
                              <textarea
                                minLength={MIN_DISPOSITION_RATIONALE_LENGTH}
                                maxLength={MAX_DISPOSITION_RATIONALE_LENGTH}
                                value={draft.rationale}
                                onChange={(event) =>
                                  onDraftChange(run.execution_id, {
                                    ...draft,
                                    rationale: event.target.value,
                                  })
                                }
                              />
                            </label>
                            <button
                              className="action"
                              disabled={
                                dispositionBusy === run.execution_id ||
                                !canSubmitDisposition(draft)
                              }
                              onClick={() => void onRecordDisposition(run.execution_id)}
                            >
                              {dispositionBusy === run.execution_id
                                ? "Recording…"
                                : "Record final disposition"}
                            </button>
                          </section>
                        ) : (
                          <p className="muted">
                            Disposition is available after replay{" "}
                            {resolution.replayChild.execution_id} reaches a terminal state.
                          </p>
                        )
                      ) : null}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
