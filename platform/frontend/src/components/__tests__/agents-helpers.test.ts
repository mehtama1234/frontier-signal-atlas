import { describe, expect, it } from "vitest";
import {
  ACTIVE_RUN_STATUSES,
  DEFAULT_BLUEPRINT_ID,
  LOCAL_KPI_FOLLOWUP_BLUEPRINT,
  NODE_STATUS_PALETTE,
  ROOFLINE_PLAN_REVIEW_BLUEPRINT,
  TERMINAL_RUN_STATUSES,
  applyLiveRunEvent,
  buildPlanReviewLaunchBody,
  buildRooflineHandoffUrl,
  canRequestCancellation,
  computeRoutingSavingsPercent,
  encodeUtf8Base64Url,
  extractRunContracts,
  findPendingHumanGate,
  formatFabricPolicySummary,
  formatFeedbackSubmissionError,
  formatLedgerEventMetadata,
  formatLedgerEventSummary,
  formatWordLabel,
  formatWorkerBudgetSummary,
  getNodeStatusColor,
  isActiveRunStatus,
  isTerminalRunStatus,
  parseFabricParamsFromSearch,
  resolveRunNodes,
  selectFocusedNode,
  shouldClearCancelConfirm,
  summarizeTaskProgress,
  type AgentNode,
  type EvidenceBundle,
  type Plan,
  type Run,
} from "../agents/agentsHelpers";

const SAMPLE_BUNDLE: EvidenceBundle = {
  id: "atlas:evidence:kv-cache-quant",
  sources: [
    {
      source_ref: "analysis/trends/kv-cache.json",
      sha256: "abc123def456",
      revision: "rev-1",
      revision_kind: "git_commit",
    },
  ],
  claims: [
    {
      text: "KV cache compression lowers memory bandwidth pressure during decode.",
      disproof_test: "Measure decode tok/s when KV cache fits inside L2.",
      review_status: "accepted",
      claims_allowed: true,
    },
  ],
};

function makeNode(overrides: Partial<AgentNode> = {}): AgentNode {
  return {
    id: "n1",
    role: "import_plan",
    reasoning_mode: "fast",
    status: "pending",
    gate_type: "deterministic",
    gate_log: "",
    retries: 0,
    ...overrides,
  };
}

function makeRun(overrides: Partial<Run> = {}): Run {
  return {
    id: "run-123",
    blueprint_id: DEFAULT_BLUEPRINT_ID,
    status: "running",
    nodes: [makeNode()],
    tokens_saved_by_routing: 400,
    total_tokens_used: 600,
    fabric_ms_saved: 12.5,
    ...overrides,
  };
}

describe("agentsHelpers terminal-run and cancellation state checks", () => {
  it("classifies active vs terminal run statuses accurately", () => {
    for (const status of ["running", "queued"]) {
      expect(ACTIVE_RUN_STATUSES.has(status)).toBe(true);
      expect(isActiveRunStatus(status)).toBe(true);
      expect(isTerminalRunStatus(status)).toBe(false);
    }

    for (const status of [
      "completed",
      "failed",
      "escalated",
      "cancelled",
      "canceled",
      "timed_out",
      "rejected",
      "interrupted",
    ]) {
      expect(TERMINAL_RUN_STATUSES.has(status)).toBe(true);
      expect(isActiveRunStatus(status)).toBe(false);
      expect(isTerminalRunStatus(status)).toBe(true);
    }

    expect(isActiveRunStatus(undefined)).toBe(false);
    expect(isActiveRunStatus(null)).toBe(false);
    expect(isActiveRunStatus("")).toBe(false);
    expect(isTerminalRunStatus(undefined)).toBe(false);
    expect(isTerminalRunStatus(null)).toBe(false);
    expect(isTerminalRunStatus("")).toBe(false);
  });

  it("evaluates cancellation confirmation reset and request eligibility", () => {
    expect(shouldClearCancelConfirm({ status: "running", cancellation_requested: false })).toBe(false);
    expect(shouldClearCancelConfirm({ status: "running", cancellation_requested: true })).toBe(true);
    expect(shouldClearCancelConfirm({ status: "completed", cancellation_requested: false })).toBe(true);
    expect(shouldClearCancelConfirm({ status: "escalated", cancellation_requested: false })).toBe(true);

    expect(canRequestCancellation(undefined)).toBe(false);
    expect(
      canRequestCancellation({ status: "running", can_cancel: true, cancellation_requested: false }),
    ).toBe(true);
    expect(
      canRequestCancellation({ status: "running", can_cancel: true, cancellation_requested: true }),
    ).toBe(false);
    expect(
      canRequestCancellation({ status: "running", can_cancel: false, cancellation_requested: false }),
    ).toBe(false);
    expect(
      canRequestCancellation({ status: "completed", can_cancel: true, cancellation_requested: false }),
    ).toBe(false);
  });
});

describe("agentsHelpers node resolution, task progress, and live event reducer", () => {
  it("resolves nodes from active run or falls back to blueprint skeleton", () => {
    const plan: Plan = {
      id: DEFAULT_BLUEPRINT_ID,
      nodes: [
        { id: "ingest", gate_type: "deterministic", reasoning_mode: "fast" },
        { id: "review", gate_type: "human", reasoning_mode: "think" },
      ],
    };
    const fromBlueprint = resolveRunNodes(undefined, plan);
    expect(fromBlueprint).toHaveLength(2);
    expect(fromBlueprint[0]).toMatchObject({
      id: "ingest",
      role: "ingest",
      status: "pending",
      gate_log: "",
      retries: 0,
    });

    const activeRun = makeRun({
      nodes: [makeNode({ id: "ingest", status: "passed" })],
    });
    expect(resolveRunNodes(activeRun, plan)).toEqual(activeRun.nodes);
    expect(resolveRunNodes(undefined, undefined)).toEqual([]);
  });

  it("selects focused node, finds human gate, and summarizes task progress", () => {
    const nodes: AgentNode[] = [
      makeNode({ id: "a", status: "passed" }),
      makeNode({ id: "b", status: "verifying", gate_type: "human" }),
      makeNode({ id: "c", status: "retrying" }),
      makeNode({ id: "d", status: "escalated" }),
      makeNode({ id: "e", status: "pending" }),
    ];

    expect(selectFocusedNode(nodes, "c")?.id).toBe("c");
    expect(selectFocusedNode(nodes, "")?.id).toBe("b");
    expect(selectFocusedNode([makeNode({ id: "only", status: "passed" })], "")?.id).toBe("only");
    expect(findPendingHumanGate(nodes)?.id).toBe("b");
    expect(findPendingHumanGate([makeNode({ id: "a", gate_type: "human", status: "passed" })])).toBeUndefined();

    expect(summarizeTaskProgress(nodes)).toEqual({
      total: 5,
      passed: 1,
      active: 2,
      escalated: 1,
      pending: 1,
      percentComplete: 20,
    });
    expect(summarizeTaskProgress([])).toEqual({
      total: 0,
      passed: 0,
      active: 0,
      escalated: 0,
      pending: 0,
      percentComplete: 0,
    });
  });

  it("computes routing savings percentage and node palette colors", () => {
    expect(computeRoutingSavingsPercent(undefined)).toBe(0);
    expect(
      computeRoutingSavingsPercent({ tokens_saved_by_routing: 0, total_tokens_used: 0 }),
    ).toBe(0);
    expect(
      computeRoutingSavingsPercent({ tokens_saved_by_routing: 250, total_tokens_used: 750 }),
    ).toBeCloseTo(25, 5);

    expect(getNodeStatusColor("passed")).toBe(NODE_STATUS_PALETTE.passed);
    expect(getNodeStatusColor("escalated")).toBe(NODE_STATUS_PALETTE.escalated);
    expect(getNodeStatusColor("unknown_status")).toBe(NODE_STATUS_PALETTE.pending);
  });

  it("applies live SSE events immutably to run state", () => {
    expect(applyLiveRunEvent(undefined, { node_id: "n1", status: "passed" })).toBeUndefined();

    const base = makeRun({
      nodes: [makeNode({ id: "n1", status: "running", gate_log: "line 1" })],
      fabric_ms_saved: 10.15,
    });
    const afterNode = applyLiveRunEvent(base, {
      node_id: "n1",
      status: "passed",
      retries: 1,
      gate_log: "line 2",
      tokens_used: 900,
      fabric_ms_saved: 4.25,
    });
    expect(afterNode?.total_tokens_used).toBe(900);
    expect(afterNode?.fabric_ms_saved).toBe(14.4);
    expect(afterNode?.nodes[0]).toMatchObject({
      status: "passed",
      retries: 1,
      gate_log: "line 1\nline 2",
    });

    const afterAlert = applyLiveRunEvent(afterNode, {
      event_type: "flywheel_alert",
      role: "verify_plan",
      gate_type: "deterministic",
      reason: "Digest mismatch on candidate",
      decision_run_id: "dec-987654321",
    });
    expect(afterAlert?.flywheel_alerts).toHaveLength(1);
    expect(afterAlert?.flywheel_alerts?.[0].decision_run_id).toBe("dec-987654321");

    const afterAudit = applyLiveRunEvent(afterAlert, {
      event_type: "watchlist_audit",
      watchlist_count: 2,
      watchlist_signal_ids: ["sig-1", "sig-2"],
      fabric_ms_saved: 3.5,
    });
    expect(afterAudit?.watchlist_audits).toEqual([
      {
        watchlist_count: 2,
        watchlist_signal_ids: ["sig-1", "sig-2"],
        fabric_ms_saved: 3.5,
      },
    ]);
  });
});

describe("agentsHelpers mission spec, handoff URL, and query parsing", () => {
  it("parses run, blueprint, and Fabric policy params from URL search", () => {
    expect(parseFabricParamsFromSearch("?run=r-1&blueprint=roofline-plan-review")).toEqual({
      runId: "r-1",
      blueprintId: ROOFLINE_PLAN_REVIEW_BLUEPRINT,
      fabricParams: null,
    });

    const parsed = parseFabricParamsFromSearch(
      "?blueprint=roofline-plan-review&batch_size=16&seq_len=4096&kv=mla&precision=fp8&disaggregate=false&eagle3=false&output_tokens=256&ttft_sla_ms=1500&tpot_sla_ms=30&rl_rollout_fraction=0.5&reward_noise=0.1",
    );
    expect(parsed.fabricParams).toEqual({
      fromFabric: true,
      batch_size: 16,
      seq_len: 4096,
      kv_compression: "mla",
      precision: "fp8",
      disaggregate: false,
      eagle3_enabled: false,
      output_tokens: 256,
      ttft_sla_ms: 1500,
      tpot_sla_ms: 30,
      rl_rollout_fraction: 0.5,
      reward_noise: 0.1,
    });
  });

  it("validates and builds plan-review launch bodies", () => {
    expect(() =>
      buildPlanReviewLaunchBody(ROOFLINE_PLAN_REVIEW_BLUEPRINT, "[]", SAMPLE_BUNDLE),
    ).toThrow("Provide a MissionSpec, PlanBundle, and EvidenceBundle list.");

    const missingAtlasJson = JSON.stringify({
      mission_spec: { evidence_bundle_refs: [SAMPLE_BUNDLE.id] },
      plan_bundle: { candidates: [] },
      evidence_bundles: [{ id: SAMPLE_BUNDLE.id }],
    });
    expect(() =>
      buildPlanReviewLaunchBody(ROOFLINE_PLAN_REVIEW_BLUEPRINT, missingAtlasJson, undefined),
    ).toThrow("Select a source-pinned Atlas evidence bundle first.");

    const wrongIdJson = JSON.stringify({
      mission_spec: { evidence_bundle_refs: [SAMPLE_BUNDLE.id] },
      plan_bundle: { candidates: [] },
      evidence_bundles: [{ id: "other:bundle" }],
    });
    expect(() =>
      buildPlanReviewLaunchBody(ROOFLINE_PLAN_REVIEW_BLUEPRINT, wrongIdJson, SAMPLE_BUNDLE),
    ).toThrow("The contract must reference the selected Atlas evidence bundle ID.");

    const missingRefJson = JSON.stringify({
      mission_spec: { evidence_bundle_refs: ["other:bundle"] },
      plan_bundle: { candidates: [] },
      evidence_bundles: [SAMPLE_BUNDLE],
    });
    expect(() =>
      buildPlanReviewLaunchBody(ROOFLINE_PLAN_REVIEW_BLUEPRINT, missingRefJson, SAMPLE_BUNDLE),
    ).toThrow("MissionSpec evidence_bundle_refs must include the selected Atlas bundle.");

    // Hydrates stub evidence_bundles with full selected bundle when sources/claims omitted
    const hydrated = buildPlanReviewLaunchBody(
      ROOFLINE_PLAN_REVIEW_BLUEPRINT,
      missingAtlasJson,
      SAMPLE_BUNDLE,
    );
    expect(hydrated).toEqual({
      blueprint_id: ROOFLINE_PLAN_REVIEW_BLUEPRINT,
      input_contract: {
        mission_spec: { evidence_bundle_refs: [SAMPLE_BUNDLE.id] },
        plan_bundle: { candidates: [] },
        evidence_bundles: [SAMPLE_BUNDLE],
      },
    });
  });

  it("builds RooflineOS handoff URLs with UTF-8 base64url payloads", () => {
    const fallbackUrl = buildRooflineHandoffUrl(
      SAMPLE_BUNDLE,
      "not valid json",
      "https://roofline.example.com/",
    );
    expect(fallbackUrl.startsWith("https://roofline.example.com/?handoff_b64=")).toBe(true);
    const encoded = decodeURIComponent(fallbackUrl.split("handoff_b64=")[1]);
    const decoded = JSON.parse(Buffer.from(encoded, "base64url").toString("utf8"));
    expect(decoded.mission_spec.id).toBe("mission:atlas-atlas-evidence-kv-cache-quant");
    expect(decoded.evidence_bundles).toEqual([SAMPLE_BUNDLE]);

    const customJson = JSON.stringify({
      mission_spec: { id: "mission:custom-1", title: "Custom mission — λ" },
    });
    const customUrl = buildRooflineHandoffUrl(SAMPLE_BUNDLE, customJson);
    expect(customUrl.startsWith("http://127.0.0.1:8090/?handoff_b64=")).toBe(true);
    const customEncoded = decodeURIComponent(customUrl.split("handoff_b64=")[1]);
    const customDecoded = JSON.parse(Buffer.from(customEncoded, "base64url").toString("utf8"));
    expect(customDecoded.mission_spec).toEqual({
      id: "mission:custom-1",
      title: "Custom mission — λ",
    });

    expect(encodeUtf8Base64Url("hello/world+test=")).not.toMatch(/[+/=]/);
  });

  it("extracts typed run contracts for plan review and local KPI followup", () => {
    const run = makeRun({
      blueprint_id: LOCAL_KPI_FOLLOWUP_BLUEPRINT,
      nodes: [
        makeNode({
          role: "import_plan",
          output_json: { plan_bundle: { candidates: [{ candidate_id: "cand-1" }] } },
        }),
      ],
      platform_contracts: [
        {
          id: "c1",
          contract_type: "ExperimentRun",
          contract: { id: "agentos:local-simulation:sim-1", observations: [] },
        },
        {
          id: "c2",
          contract_type: "LocalBenchmarkRun",
          contract: { benchmark: { median_ms: 1.25 } },
        },
        {
          id: "c3",
          contract_type: "AgentLocalKpiFollowupWorkPlan",
          contract: { proposal_ref: "prop-1" },
        },
        {
          id: "c4",
          contract_type: "AgentLocalKpiFollowupPlanReview",
          contract: { decision: "approve" },
        },
      ],
    });
    const extracted = extractRunContracts(run);
    expect(extracted.planCandidates).toEqual([{ candidate_id: "cand-1" }]);
    expect(extracted.simulation?.id).toBe("agentos:local-simulation:sim-1");
    expect(extracted.localBenchmark?.benchmark.median_ms).toBe(1.25);
    expect(extracted.localKpiWorkPlan?.proposal_ref).toBe("prop-1");
    expect(extracted.localKpiWorkPlanReview?.decision).toBe("approve");
  });
});

describe("agentsHelpers event log and telemetry formatting", () => {
  it("formats word labels, ledger event summaries, and metadata lines", () => {
    expect(formatWordLabel("job_recovered_after_crash")).toBe("job recovered after crash");

    expect(formatLedgerEventSummary({})).toBe("Legacy event");
    expect(
      formatLedgerEventSummary({
        event_type: "worker_recovered",
        job_attempt: 2,
        recovered_from_attempt: 1,
        run_status: "running",
      }),
    ).toBe("worker recovered · attempt 2 · recovered after attempt 1 · run running");

    expect(
      formatLedgerEventMetadata({
        created_at: "2026-12-13T18:00:00Z",
        sequence: 7,
        event_sha256: "aaaa",
        previous_sha256: "bbbb",
      }),
    ).toBe(
      "Recorded 2026-12-13T18:00:00Z · ledger sequence 7 · event fingerprint aaaa · previous fingerprint bbbb",
    );
  });

  it("formats worker budget, Fabric policy summary, and feedback errors", () => {
    expect(
      formatWorkerBudgetSummary({
        status: "running",
        attempts: 1,
        context_sha256: "deadbeef",
        max_run_wall_time_seconds: 60,
        active_wall_time_seconds: 12.345,
        remaining_wall_time_seconds: 47.655,
        wall_time_budget_exhausted: false,
      }),
    ).toBe("Active worker budget · 60s total · 12.35s used · 47.66s remaining");

    expect(
      formatWorkerBudgetSummary({
        status: "escalated",
        attempts: 2,
        context_sha256: "deadbeef",
        max_run_wall_time_seconds: 60,
        active_wall_time_seconds: 60,
        remaining_wall_time_seconds: 0,
        wall_time_budget_exhausted: true,
      }),
    ).toContain("· exhausted and escalated");

    expect(
      formatFabricPolicySummary({
        fromFabric: true,
        batch_size: 8,
        seq_len: 2048,
        kv_compression: "gqa",
        precision: "bf16",
        disaggregate: true,
        eagle3_enabled: true,
        output_tokens: 128,
        ttft_sla_ms: 3000,
        tpot_sla_ms: 50,
        rl_rollout_fraction: 0.25,
        reward_noise: 0,
      }),
    ).toBe(
      "Fabric policy (simulated) · batch 8 · seq 2048 · GQA · BF16 · DistServe · TTFT ≤ 3000 ms",
    );

    expect(formatFeedbackSubmissionError(new Error("Unauthorized"), 401)).toContain(
      "signed proposer identity is invalid or expired",
    );
    expect(formatFeedbackSubmissionError(new Error("Forbidden"), 403)).toContain(
      "atlas:feedback:propose permission",
    );
    expect(formatFeedbackSubmissionError(new Error("Gateway timeout"), 504)).toBe(
      "Gateway timeout",
    );
    expect(formatFeedbackSubmissionError("plain string error")).toBe("plain string error");
  });
});
