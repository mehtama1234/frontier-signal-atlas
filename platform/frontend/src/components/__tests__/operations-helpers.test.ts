import { describe, expect, it, vi } from "vitest";
import {
  OPERATIONS_JUMP_LINKS,
  buildOutcomeLineageDetail,
  buildProposalLineageDetail,
  computeLeaseCountdown,
  computeQueueUtilization,
  fetchAtlasReadiness,
  filterAcceptedValidPackets,
  filterRecordedDispositions,
  formatAgeSeconds,
  formatBenchmarkKindPrefix,
  formatCount,
  formatTokenLabel,
  normalizeReadinessPayload,
  normalizeWorkerStatus,
  shortenDigest,
  type LabAuditPacket,
  type LocalKpiFollowup,
  type LocalKpiOutcome,
  type Summary,
} from "../operations/operationsHelpers";

describe("operationsHelpers formatting and status normalizers", () => {
  it("formats counts and nullish values", () => {
    expect(formatCount(0)).toBe("0");
    expect(formatCount(1240)).toBe("1,240");
    expect(formatCount(null)).toBe("—");
    expect(formatCount(undefined)).toBe("—");
  });

  it("formats elapsed age across seconds, minutes, hours, and days", () => {
    expect(formatAgeSeconds(null)).toBe("No activity yet");
    expect(formatAgeSeconds(14.6)).toBe("15 sec ago");
    expect(formatAgeSeconds(185)).toBe("3 min ago");
    expect(formatAgeSeconds(7200)).toBe("2.0 hr ago");
    expect(formatAgeSeconds(172800)).toBe("2.0 days ago");
  });

  it("normalizes underscore tokens and shortens digests", () => {
    expect(formatTokenLabel("accept_for_internal_review")).toBe("accept for internal review");
    expect(formatTokenLabel(null)).toBe("—");
    expect(formatTokenLabel(undefined, "none")).toBe("none");
    expect(shortenDigest("abcdef1234567890ffff", 16)).toBe("abcdef1234567890…");
    expect(shortenDigest("short", 16)).toBe("short");
    expect(shortenDigest(null)).toBe("");
  });

  it("normalizes worker status tones and labels", () => {
    expect(normalizeWorkerStatus("healthy")).toEqual({ code: "healthy", label: "healthy", tone: "ok" });
    expect(normalizeWorkerStatus("not_configured")).toEqual({
      code: "not_configured",
      label: "not configured",
      tone: "muted",
    });
    expect(normalizeWorkerStatus("unavailable")).toEqual({
      code: "unavailable",
      label: "unavailable",
      tone: "error",
    });
    expect(normalizeWorkerStatus("misconfigured")).toEqual({
      code: "misconfigured",
      label: "misconfigured",
      tone: "error",
    });
    expect(normalizeWorkerStatus(undefined)).toEqual({
      code: "unknown",
      label: "unknown",
      tone: "warn",
    });
  });

  it("exposes all expected operations section jump links", () => {
    const ids = OPERATIONS_JUMP_LINKS.map(([id]) => id);
    expect(ids).toContain("agentos-work-queue");
    expect(ids).toContain("lab-worker-recovery");
    expect(ids).toContain("local-kpi-rules");
    expect(ids).toHaveLength(9);
  });
});

describe("queue utilization and lease countdown calculations", () => {
  it("computes slot utilization percentages and warns at 90% or above", () => {
    const normal = computeQueueUtilization({ running: 2, queued: 1, execution_limit: 4 }, 4);
    expect(normal).toEqual({
      slotLimit: 4,
      runningCount: 2,
      queuedCount: 1,
      utilPct: 50,
      queuePct: 25,
      barColor: "#78e4c1",
    });

    const saturated = computeQueueUtilization({ running: 4, queued: 4, execution_limit: 0 }, 4);
    expect(saturated.slotLimit).toBe(4);
    expect(saturated.utilPct).toBe(100);
    expect(saturated.barColor).toBe("#efc98d");
  });

  it("computes lease countdown remaining seconds, percentage, and threshold colors", () => {
    expect(computeLeaseCountdown(60, 10)).toEqual({
      initialRemaining: 60,
      remaining: 50,
      pct: 83,
      barColor: "#78e4c1",
    });
    expect(computeLeaseCountdown(60, 35)).toEqual({
      initialRemaining: 60,
      remaining: 25,
      pct: 42,
      barColor: "#efc98d",
    });
    expect(computeLeaseCountdown(60, 50)).toEqual({
      initialRemaining: 60,
      remaining: 10,
      pct: 17,
      barColor: "#fb9892",
    });
    expect(computeLeaseCountdown(10, 25).remaining).toBe(0);
  });
});

describe("audit packet, disposition, and lineage helpers", () => {
  it("filters only valid independently accepted audit packets", () => {
    const packets: LabAuditPacket[] = [
      {
        id: "pkt-valid",
        created_at: "2026-12-01T00:00:00Z",
        uploaded_by: "ops-a",
        can_review: false,
        archive_sha256: "a".repeat(64),
        payload_sha256: "b".repeat(64),
        manifest_sha256: "c".repeat(64),
        report_sha256: "d".repeat(64),
        evidence_class: "local_lab_run",
        entry_count: 5,
        truncated: false,
        report: { valid: true, evidence_class: "local_lab_run", errors: [] },
        latest_review: {
          reviewer: "rev-1",
          decision: "accept_for_internal_review",
          rationale: "Digests match.",
          created_at: "2026-12-01T01:00:00Z",
        },
        review_history: [],
        linked_dispositions: [],
        limits: [],
      },
      {
        id: "pkt-invalid",
        created_at: "2026-12-01T00:00:00Z",
        uploaded_by: "ops-b",
        can_review: false,
        archive_sha256: "e".repeat(64),
        payload_sha256: "f".repeat(64),
        manifest_sha256: "0".repeat(64),
        report_sha256: "1".repeat(64),
        evidence_class: "local_lab_run",
        entry_count: 2,
        truncated: false,
        report: { valid: false, evidence_class: "local_lab_run", errors: ["digest mismatch"] },
        latest_review: {
          reviewer: "rev-1",
          decision: "accept_for_internal_review",
          rationale: "Should be excluded by report.valid=false.",
          created_at: "2026-12-01T01:00:00Z",
        },
        review_history: [],
        linked_dispositions: [],
        limits: [],
      },
    ];

    expect(filterAcceptedValidPackets(undefined)).toEqual([]);
    expect(filterAcceptedValidPackets(packets).map((p) => p.id)).toEqual(["pkt-valid"]);
  });

  it("filters only recorded replay dispositions and formats benchmark prefixes", () => {
    const items: Summary["lab_worker"]["queue"]["replay_disposition_items"] = [
      {
        source_execution_id: "exec-1",
        lab_id: "lab-a",
        source_status: "uncertain",
        replay_execution_id: "exec-2",
        replay_status: "completed",
        decision_status: "recorded",
        outcome: "use_replay",
        rationale: "Verified match",
        recorded_by: "rev-1",
        recorded_at: "2026-12-01T00:00:00Z",
        source_metrics_sha256: null,
        replay_metrics_sha256: null,
        review_href: "/labs",
      },
      {
        source_execution_id: "exec-3",
        lab_id: "lab-b",
        source_status: "uncertain",
        replay_execution_id: null,
        replay_status: null,
        decision_status: "awaiting_replay",
        outcome: null,
        rationale: null,
        recorded_by: null,
        recorded_at: null,
        source_metrics_sha256: null,
        replay_metrics_sha256: null,
        review_href: "/labs",
      },
    ];

    expect(filterRecordedDispositions(items).map((item) => item.source_execution_id)).toEqual(["exec-1"]);
    expect(formatBenchmarkKindPrefix("replan_measurement")).toBe("Reviewed replan · ");
    expect(formatBenchmarkKindPrefix("followup_measurement")).toBe("Follow-up repeat · ");
    expect(formatBenchmarkKindPrefix("initial_measurement")).toBe("Initial · ");
  });

  it("builds outcome and proposal lineage details", () => {
    const outcome: LocalKpiOutcome = {
      id: "out-1",
      state: "breach",
      value: 142.5,
      unit: "ms",
      follow_up_state: "open",
      review_status: "accepted",
      benchmark_ref: "bench-1",
      outcome_sha256: "1234567890abcdef1234567890abcdef",
      source_agentos_run: {
        id: "run-1",
        status: "completed",
        created_by: "ops-1",
        event_count: 12,
        latest_event_type: "done",
        latest_event_sequence: 12,
        latest_event_sha256: "fedcba0987654321",
      },
      repeat_followup_measurement: false,
      repeat_measurement_contract_type: null,
      repeat_measurement_plan_ref: null,
      follow_up_resolution: null,
      follow_up_resolution_agentos_run: null,
      reopened_by: null,
      review: null,
    };

    const outcomeLineage = buildOutcomeLineageDetail(outcome);
    expect(outcomeLineage.title).toBe("KPI Outcome · breach (142.500 ms)");
    expect(outcomeLineage.evidenceClass).toBe("local_measurement_only");
    expect(outcomeLineage.chain.map((step) => step.stage)).toEqual([
      "Benchmark",
      "KPI Outcome",
      "AgentOS Run",
      "Resolution",
    ]);

    const proposal: LocalKpiFollowup = {
      id: "prop-1",
      state: "open",
      objective: "Verify planner latency reduction",
      outcome_ref: "out-1",
      outcome_sha256: "1234567890abcdef1234567890abcdef",
      proposed_steps: ["measure_local_planner"],
      authored_by: "ops-1",
      sha256: "abcdefabcdefabcdef",
      review: null,
      agentos_run: null,
      measurement_authorization: null,
      measurement: null,
      reopening: null,
      replan_decision: null,
      replan_decision_authenticated_reviewer_id: null,
      replan_fabric_plan: null,
      replan_fabric_plan_sha256: null,
      replan_fabric_plan_review: null,
      replan_fabric_plan_review_authenticated_reviewer_id: null,
      replan_simulation_authorization: null,
      replan_simulation_authorization_authenticated_reviewer_id: null,
      replan_experiment: null,
      replan_measurement_authorization: null,
      replan_measurement_authorization_authenticated_reviewer_id: null,
      replan_benchmark: null,
    };

    const proposalLineage = buildProposalLineageDetail(proposal);
    expect(proposalLineage.title).toBe("Follow-up Proposal · prop-1");
    expect(proposalLineage.chain.map((step) => step.stage)).toEqual([
      "Benchmark",
      "KPI Outcome",
      "Proposal",
      "Resolution",
    ]);
  });
});

describe("normalizeReadinessPayload and fetchAtlasReadiness", () => {
  it("normalizes ready, degraded, and offline readiness payloads", () => {
    const ready = normalizeReadinessPayload(200, { status: "ready", database: "ok" }, "2026-12-13T17:00:00Z");
    expect(ready).toEqual({
      state: "ready",
      label: "Atlas API ready",
      database: "ok",
      httpStatus: 200,
      checkedAt: "2026-12-13T17:00:00Z",
      detail: "Database ok",
    });

    const degraded = normalizeReadinessPayload(
      503,
      { status: "not_ready", database: "error" },
      "2026-12-13T17:00:00Z",
    );
    expect(degraded.state).toBe("degraded");
    expect(degraded.label).toBe("Atlas API degraded");
    expect(degraded.database).toBe("error");

    const offline = normalizeReadinessPayload(404, null, "2026-12-13T17:00:00Z");
    expect(offline.state).toBe("offline");
    expect(offline.label).toBe("Atlas API offline");
  });

  it("fetches /api/v1/ready and returns ready when backend responds 200", async () => {
    const mockFetch = vi.fn<typeof fetch>().mockResolvedValue(
      new Response(JSON.stringify({ status: "ready", database: "ok" }), {
        status: 200,
        headers: { "Content-Type": "application/json" },
      }),
    );

    const result = await fetchAtlasReadiness(mockFetch);
    expect(mockFetch).toHaveBeenCalledWith("/api/v1/ready", expect.objectContaining({ method: "GET" }));
    expect(result.state).toBe("ready");
    expect(result.httpStatus).toBe(200);
    expect(result.database).toBe("ok");
  });

  it("falls back gracefully to offline when fetch throws or returns non-JSON 404", async () => {
    const failingFetch = vi.fn<typeof fetch>().mockRejectedValue(new Error("connect ECONNREFUSED"));
    const offlineResult = await fetchAtlasReadiness(failingFetch);
    expect(offlineResult.state).toBe("offline");
    expect(offlineResult.httpStatus).toBeNull();
    expect(offlineResult.detail).toContain("ECONNREFUSED");

    const static404Fetch = vi.fn<typeof fetch>().mockResolvedValue(
      new Response("<html>Not Found</html>", { status: 404 }),
    );
    const staticResult = await fetchAtlasReadiness(static404Fetch);
    expect(staticResult.state).toBe("offline");
    expect(staticResult.httpStatus).toBe(404);
  });
});
