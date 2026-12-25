"use client";
import { useState } from "react";
import type { LabAuditPacket, Summary } from "../../app/operations/types";
import { request } from "../../lib/api";
import { filterRecordedDispositions } from "./operationsHelpers";

export type OperationsLabAuditPacketsSectionProps = {
  canManageLabQueue: boolean;
  auditPackets: {
    data: LabAuditPacket[] | null | undefined;
    error: string | null | undefined;
    retry: () => void;
  };
  replayDispositionItems: Summary["lab_worker"]["queue"]["replay_disposition_items"];
  onAuditPacketsChanged: () => void;
};

export function OperationsLabAuditPacketsSection({
  canManageLabQueue,
  auditPackets,
  replayDispositionItems,
  onAuditPacketsChanged,
}: OperationsLabAuditPacketsSectionProps) {
  const [auditPacketBusy, setAuditPacketBusy] = useState(false);
  const [auditPacketError, setAuditPacketError] = useState("");
  const [auditPacketRationale, setAuditPacketRationale] = useState("");
  const [auditPacketDispositionSelection, setAuditPacketDispositionSelection] = useState<Record<string, string>>({});

  async function uploadLabAuditPacket(file?: File) {
    if (!file) return;
    setAuditPacketBusy(true);
    setAuditPacketError("");
    try {
      const archive: unknown = JSON.parse(await file.text());
      await request("/operations/labs/audit-packets", "POST", { archive });
      onAuditPacketsChanged();
    } catch (error) {
      setAuditPacketError(String(error));
    } finally {
      setAuditPacketBusy(false);
    }
  }

  async function downloadStoredLabAudit(packetId: string) {
    setAuditPacketBusy(true);
    setAuditPacketError("");
    try {
      const archive = await request<unknown>(`/operations/labs/audit-packets/${encodeURIComponent(packetId)}/archive`);
      const blob = new Blob([JSON.stringify(archive, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `verified-lab-audit-${packetId.slice(0, 12)}.json`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (error) {
      setAuditPacketError(String(error));
    } finally {
      setAuditPacketBusy(false);
    }
  }

  async function reviewLabAuditPacket(packetId: string, decision: "accept_for_internal_review" | "request_changes") {
    setAuditPacketBusy(true);
    setAuditPacketError("");
    try {
      await request(`/operations/labs/audit-packets/${encodeURIComponent(packetId)}/review`, "POST", {
        decision,
        rationale: auditPacketRationale,
      });
      setAuditPacketRationale("");
      onAuditPacketsChanged();
    } catch (error) {
      setAuditPacketError(String(error));
    } finally {
      setAuditPacketBusy(false);
    }
  }

  async function linkLabAuditDisposition(packetId: string, sourceExecutionId: string) {
    setAuditPacketBusy(true);
    setAuditPacketError("");
    try {
      await request(
        `/operations/labs/audit-packets/${encodeURIComponent(packetId)}/dispositions/${encodeURIComponent(sourceExecutionId)}/link`,
        "POST",
        {},
      );
      onAuditPacketsChanged();
    } catch (error) {
      setAuditPacketError(String(error));
    } finally {
      setAuditPacketBusy(false);
    }
  }

  return (
    <section className="panel" id="lab-audit-packets" aria-label="Lab audit review packets" style={{ marginTop: "1rem" }}>
      <h2>Verified lab audit review packets</h2>
      <p className="muted">Upload a locally verified archive. The server recomputes its digest report; an independent tenant reviewer can record an immutable decision. This does not promote synthetic results into measured evidence.</p>
      {auditPackets.error && <div className="error request-error" role="alert">
        <span>Audit packets unavailable: {auditPackets.error}</span>
        <button type="button" onClick={auditPackets.retry}>Retry audit packets</button>
      </div>}
      {!auditPackets.data && !auditPackets.error && <p className="muted" role="status">Loading verified audit packets…</p>}
      {canManageLabQueue ? <label className="row">
        <span>Upload audit archive for review</span>
        <input type="file" accept="application/json,.json" disabled={auditPacketBusy}
          onChange={(event) => { const file = event.target.files?.[0]; void uploadLabAuditPacket(file); event.currentTarget.value = ""; }} />
      </label> : null}
      {auditPacketError ? <p className="error" role="alert">{auditPacketError}</p> : null}
      {auditPackets.data?.map((packet) => <article className="card" id={`lab-audit-packet-${packet.id}`} key={packet.id} style={{ marginTop: "0.7rem" }}>
        <div className="row"><strong>{packet.id.slice(0, 12)}</strong><span className="tag">{packet.report.valid ? "digest verified" : "invalid"}</span>
          <span className="tag">{packet.evidence_class}</span><span>{packet.entry_count} attempts{packet.truncated ? " · truncated" : ""}</span></div>
        <p className="muted">Payload fingerprint · {packet.payload_sha256}<br />Manifest fingerprint · {packet.manifest_sha256}<br />Uploaded by {packet.uploaded_by} · {new Date(packet.created_at).toLocaleString()}</p>
        <button className="action" disabled={auditPacketBusy} onClick={() => void downloadStoredLabAudit(packet.id)}>Download retained archive</button>
        <p>{packet.latest_review ? `Latest decision: ${packet.latest_review.decision} by ${packet.latest_review.reviewer}` : "Awaiting independent review"}</p>
        {packet.latest_review?.rationale ? <p className="muted">{packet.latest_review.rationale}</p> : null}
        {canManageLabQueue && packet.can_review ? <>
          <label>Independent review rationale<textarea value={auditPacketRationale} onChange={(event) => setAuditPacketRationale(event.target.value)} maxLength={2000} /></label>
          <div className="row"><button className="action" disabled={auditPacketBusy || auditPacketRationale.trim().length < 12}
            onClick={() => void reviewLabAuditPacket(packet.id, "accept_for_internal_review")}>Accept for internal review</button>
            <button className="action" disabled={auditPacketBusy || auditPacketRationale.trim().length < 12}
              onClick={() => void reviewLabAuditPacket(packet.id, "request_changes")}>Request changes</button></div>
        </> : null}
        {packet.review_history.map((review) => <p className="muted" key={review.id}>{review.decision} · {review.reviewer} · {new Date(review.created_at).toLocaleString()} · {review.rationale}</p>)}
        {packet.linked_dispositions.map((link) => <div className="card" key={link.link_id}>
          <p>Linked resolution {link.source_execution_id} → {link.replay_execution_id} · {link.outcome ?? "unknown"}</p>
          <p className="muted">Integrity {link.integrity_valid ? "verified" : "failed"} · disposition fingerprint {link.disposition_sha256} · link fingerprint {link.link_sha256}</p>
        </div>)}
        {packet.latest_review?.decision === "accept_for_internal_review" && canManageLabQueue ? <div className="row">
          <label>Recorded tenant replay disposition<select value={auditPacketDispositionSelection[packet.id] ?? ""}
            onChange={(event) => setAuditPacketDispositionSelection((values) => ({ ...values, [packet.id]: event.target.value }))}>
            <option value="">Select a disposition</option>
            {filterRecordedDispositions(replayDispositionItems)
              .map((item) => <option key={item.source_execution_id} value={item.source_execution_id}>
                {item.source_execution_id} → {item.replay_execution_id} · {item.outcome}
              </option>)}
          </select></label>
          <button className="action" disabled={auditPacketBusy || !auditPacketDispositionSelection[packet.id]}
            onClick={() => void linkLabAuditDisposition(packet.id, auditPacketDispositionSelection[packet.id])}>Link reviewed packet to disposition</button>
        </div> : null}
      </article>)}
    </section>
  );
}
