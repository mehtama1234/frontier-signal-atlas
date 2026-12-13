"use client";
import { useState } from "react";
import { OperationsGovernancePanel } from "../../components/OperationsGovernancePanel";
import { useData, request } from "../../lib/api";
import { OpsInstrumentWall } from "../../components/boards/OpsInstrumentWall";
import { OperationsReadinessStrip } from "../../components/operations/OperationsReadinessStrip";
import { OperationsLocalKpiSection } from "../../components/operations/OperationsLocalKpiSection";
import { OperationsAgentQueueSection } from "../../components/operations/OperationsAgentQueueSection";
import { OperationsLabWorkerSection } from "../../components/operations/OperationsLabWorkerSection";
import { OperationsLabAuditPacketsSection } from "../../components/operations/OperationsLabAuditPacketsSection";
import { OperationsPublicationAndEvidenceSection } from "../../components/operations/OperationsPublicationAndEvidenceSection";
import { OPERATIONS_JUMP_LINKS } from "../../components/operations/operationsHelpers";
import type { LabAuditPacket, LocalKpiState, Summary } from "./types";

export default function Operations() {
  const [operationsVersion, setOperationsVersion] = useState(0);
  const { data, error, retry: retryOperations } = useData<Summary>(`/operations/summary?revision=${operationsVersion}`);
  const [localKpiVersion, setLocalKpiVersion] = useState(0);
  const localKpi = useData<LocalKpiState>(`/operations/local-kpis?revision=${localKpiVersion}`);
  const [localKpiError, setLocalKpiError] = useState("");
  const [localKpiBusy, setLocalKpiBusy] = useState(false);
  const [auditPacketRevision, setAuditPacketRevision] = useState(0);
  const auditPackets = useData<LabAuditPacket[]>(`/operations/labs/audit-packets?revision=${auditPacketRevision}`);

  async function runLocalKpiAction(path: string, method: string, body: unknown) {
    setLocalKpiBusy(true);
    setLocalKpiError("");
    try {
      await request(path, method, body);
      setLocalKpiVersion((version) => version + 1);
    } catch (error) {
      setLocalKpiError(String(error));
    } finally {
      setLocalKpiBusy(false);
    }
  }

  return (
    <>
      <div className="eyebrow">Platform operations</div>
      <h1>Operations</h1>
      <p className="intro">
        Tenant-scoped durable work and evidence, plus your mapped principal's activity on the shared review ledger.
        Counts describe stored records; they are not service-level guarantees.
      </p>
      <OperationsReadinessStrip />
      {error && <div className="error request-error" role="alert">
        <span>Operations access unavailable: {error}</span>
        <button type="button" onClick={retryOperations}>Retry operations data</button>
      </div>}
      {!data && !error && <p className="muted" role="status">Loading tenant operations…</p>}
      {data && (
        <>
          <div className="row" style={{ margin: "1rem 0" }}>
            <span className="tag">{data.evidence_class}</span>
            <span className="muted">Snapshot: {new Date(data.as_of).toLocaleString()}</span>
          </div>
          <nav className="operations-jumps" aria-label="Operations sections">
            {OPERATIONS_JUMP_LINKS.map(([id, label]) => <a key={id} href={`#${id}`}>{label}</a>)}
          </nav>
          <OpsInstrumentWall summary={data} />
          <OperationsAgentQueueSection jobs={data.agent_jobs} />
          <OperationsLabWorkerSection
            labWorker={data.lab_worker}
            canManageLabQueue={data.can_manage_lab_queue}
            onSummaryChanged={() => setOperationsVersion((version) => version + 1)}
          />
          <OperationsLabAuditPacketsSection
            canManageLabQueue={data.can_manage_lab_queue}
            auditPackets={auditPackets}
            replayDispositionItems={data.lab_worker.queue.replay_disposition_items}
            onAuditPacketsChanged={() => setAuditPacketRevision((version) => version + 1)}
          />
          <OperationsPublicationAndEvidenceSection
            publication={data.publication}
            evidence={data.evidence}
          />
          <OperationsLocalKpiSection
            canManageLabQueue={data.can_manage_lab_queue}
            auditPackets={auditPackets.data ?? undefined}
            localKpi={localKpi}
            localKpiBusy={localKpiBusy}
            localKpiError={localKpiError}
            onRunAction={runLocalKpiAction}
          />
          <section className="panel" id="snapshot-notes" style={{ marginTop: "1rem" }}>
            <h2>How to read this snapshot</h2>
            <ul>{data.limits.map((limit) => <li key={limit}>{limit}</li>)}</ul>
          </section>
        </>
      )}
      <OperationsGovernancePanel />
    </>
  );
}
