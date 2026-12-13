import { describe, expect, it } from "vitest";
import type { Lab, LabRun } from "../../lib/api";
import {
  buildDispositionPayload,
  buildPhaseHeatmapAriaLabel,
  buildPhaseSweepRequest,
  buildReplayComparisonPayload,
  buildRepositoryLabRowId,
  buildSweepAxis,
  canSubmitDisposition,
  DEFAULT_DISPOSITION_DRAFT,
  DISPOSITION_OUTCOME_OPTIONS,
  formatLabStatus,
  formatWorkerBusyMessage,
  getDispositionDraft,
  getReplayResolutionState,
  hasActiveLabRuns,
  hasLinkedLabInCatalog,
  isBullishCell,
  isTerminalReplayStatus,
  matchesLinkedLab,
  parseRetryAfterSeconds,
  PHASE_MODELS,
  summarizeSweepMatrix,
  type PhaseSweep,
} from "../labs/labsHelpers";

function makeLab(overrides: Partial<Lab> = {}): Lab {
  return {
    id: overrides.id ?? "repo-a:lab-1",
    topic: overrides.topic ?? "Amdahl speedup ceiling",
    repo_id: overrides.repo_id ?? "stanford-cs336",
    lab_id: overrides.lab_id ?? "lab_01_amdahl",
    last_metrics_json: overrides.last_metrics_json ?? { speedup: 2.5 },
    last_takeaway: overrides.last_takeaway ?? "Serial step bounds throughput.",
  };
}

function makeLabRun(overrides: Partial<LabRun> = {}): LabRun {
  return {
    execution_id: overrides.execution_id ?? "exec-001",
    lab_id: overrides.lab_id ?? "lab_01_amdahl",
    created_by: overrides.created_by ?? "reviewer-1",
    status: overrides.status ?? "completed",
    reason: overrides.reason ?? null,
    events: overrides.events ?? [
      { status: "completed", at: "2026-12-13T10:00:00Z" },
    ],
    attempts: overrides.attempts ?? 1,
    recovery_state: overrides.recovery_state ?? null,
    replay_of_execution_id: overrides.replay_of_execution_id ?? null,
    replay_children: overrides.replay_children ?? [],
    result:
      overrides.result !== undefined
        ? overrides.result
        : {
            metrics: { ceiling: 3.2 },
            takeaway: "Ceiling reached.",
            evidence_class: "deterministic_local_lab_simulation",
          },
    disposition: overrides.disposition ?? null,
    audit_packet_links: overrides.audit_packet_links ?? [],
  };
}

describe("buildSweepAxis & buildPhaseSweepRequest", () => {
  it("builds 11-point floating and integer sweep axes cleanly", () => {
    const floatAxis = buildSweepAxis([0.05, 0.95]);
    expect(floatAxis).toHaveLength(11);
    expect(floatAxis[0]).toBe(0.05);
    expect(floatAxis[5]).toBe(0.5);
    expect(floatAxis[10]).toBe(0.95);

    const intAxis = buildSweepAxis([1, 60], true);
    expect(intAxis).toHaveLength(11);
    expect(intAxis[0]).toBe(1);
    expect(intAxis[10]).toBe(60);
    expect(intAxis.every((value) => Number.isInteger(value))).toBe(true);
  });

  it("clamps step count to at least 2 points", () => {
    expect(buildSweepAxis([1, 5], false, 1)).toEqual([1, 5]);
  });

  it("builds phase sweep payloads using model-specific fixed param and integer x for hpma", () => {
    const rsiPayload = buildPhaseSweepRequest("rsi", 50);
    expect(rsiPayload.model).toBe("rsi");
    expect(rsiPayload.fixed_params).toEqual({ cog_speedup: 50 });
    expect(rsiPayload.x_values[0]).toBe(PHASE_MODELS.rsi.x[0]);
    expect(rsiPayload.y_values[10]).toBe(PHASE_MODELS.rsi.y[1]);

    const hpmaPayload = buildPhaseSweepRequest("hpma", 0.94);
    expect(hpmaPayload.fixed_params).toEqual({ p_step: 0.94 });
    expect(hpmaPayload.x_values.every((value) => Number.isInteger(value))).toBe(
      true,
    );
  });
});

describe("phase sweep classification, summary, and aria label", () => {
  const sampleSweep: PhaseSweep = {
    matrix: [
      [0.4, 0.9],
      [1.0, 1.5],
    ],
    threshold: 1.0,
    x_label: "Parallel share",
    y_label: "Hardware multiplier",
    z_label: "Effective speedup",
  };

  it("classifies bullish vs bearish cells inclusively at the threshold", () => {
    expect(isBullishCell(0.999, 1.0)).toBe(false);
    expect(isBullishCell(1.0, 1.0)).toBe(true);
    expect(isBullishCell(1.5, 1.0)).toBe(true);
  });

  it("summarizes sweep matrix counts, ratio, min, and max", () => {
    expect(summarizeSweepMatrix(sampleSweep)).toEqual({
      totalCells: 4,
      bullishCells: 2,
      bearishCells: 2,
      bullishRatio: 0.5,
      minValue: 0.4,
      maxValue: 1.5,
    });

    expect(
      summarizeSweepMatrix({ ...sampleSweep, matrix: [] }),
    ).toEqual({
      totalCells: 0,
      bullishCells: 0,
      bearishCells: 0,
      bullishRatio: 0,
      minValue: null,
      maxValue: null,
    });
  });

  it("builds the accessible aria-label for a selected heatmap cell", () => {
    const label = buildPhaseHeatmapAriaLabel(sampleSweep, [0.2, 0.8], [1, 2], [
      1, 1,
    ]);
    expect(label).toBe(
      "Effective speedup phase sweep across Parallel share and Hardware multiplier. Threshold 1; selected point 0.8 by 2 is bull at 1.500.",
    );

    const bearLabel = buildPhaseHeatmapAriaLabel(
      sampleSweep,
      [0.2, 0.8],
      [1, 2],
      [0, 0],
    );
    expect(bearLabel).toContain("is bear at 0.400.");
  });
});

describe("lab run status normalization and polling helpers", () => {
  it("replaces underscores with spaces in status strings", () => {
    expect(formatLabStatus("timed_out")).toBe("timed out");
    expect(formatLabStatus("replay_result_accepted")).toBe(
      "replay result accepted",
    );
    expect(formatLabStatus("completed")).toBe("completed");
  });

  it("recognizes terminal replay statuses", () => {
    expect(isTerminalReplayStatus("completed")).toBe(true);
    expect(isTerminalReplayStatus("failed")).toBe(true);
    expect(isTerminalReplayStatus("rejected")).toBe(true);
    expect(isTerminalReplayStatus("timed_out")).toBe(true);
    expect(isTerminalReplayStatus("queued")).toBe(false);
    expect(isTerminalReplayStatus("running")).toBe(false);
    expect(isTerminalReplayStatus("interrupted")).toBe(false);
  });

  it("detects active queued or running lab runs", () => {
    expect(hasActiveLabRuns(undefined)).toBe(false);
    expect(hasActiveLabRuns([])).toBe(false);
    expect(hasActiveLabRuns([makeLabRun({ status: "completed" })])).toBe(false);
    expect(hasActiveLabRuns([makeLabRun({ status: "queued" })])).toBe(true);
    expect(hasActiveLabRuns([makeLabRun({ status: "running" })])).toBe(true);
  });
});

describe("retry-after parsing and busy worker messages", () => {
  it("clamps Retry-After values between min and max seconds", () => {
    expect(parseRetryAfterSeconds(null)).toBe(1);
    expect(parseRetryAfterSeconds(undefined)).toBe(1);
    expect(parseRetryAfterSeconds("")).toBe(1);
    expect(parseRetryAfterSeconds("not-a-number")).toBe(1);
    expect(parseRetryAfterSeconds("0")).toBe(1);
    expect(parseRetryAfterSeconds("12")).toBe(12);
    expect(parseRetryAfterSeconds("180")).toBe(60);
  });

  it("formats singular and plural busy worker messages", () => {
    expect(formatWorkerBusyMessage(1)).toBe(
      "The lab worker is busy. Try again in 1 second. Your selected lab is saved.",
    );
    expect(formatWorkerBusyMessage(5)).toBe(
      "The lab worker is busy. Try again in 5 seconds. Your selected lab is saved.",
    );
  });
});

describe("linked lab catalog matching and row IDs", () => {
  it("encodes repository and lab IDs into deterministic DOM row IDs", () => {
    expect(buildRepositoryLabRowId("org/repo", "lab 01")).toBe(
      "repository-lab-org%2Frepo-lab%2001",
    );
  });

  it("matches linked labs against catalog entries", () => {
    const lab = makeLab({ repo_id: "rl-first-principles", lab_id: "td_zero" });
    expect(
      matchesLinkedLab(lab, { repo: "rl-first-principles", lab: "td_zero" }),
    ).toBe(true);
    expect(
      matchesLinkedLab(lab, { repo: "rl-first-principles", lab: "other" }),
    ).toBe(false);
    expect(matchesLinkedLab(lab, null)).toBe(false);

    expect(
      hasLinkedLabInCatalog([lab], {
        repo: "rl-first-principles",
        lab: "td_zero",
      }),
    ).toBe(true);
    expect(
      hasLinkedLabInCatalog([lab], { repo: "missing", lab: "td_zero" }),
    ).toBe(false);
    expect(
      hasLinkedLabInCatalog(undefined, {
        repo: "rl-first-principles",
        lab: "td_zero",
      }),
    ).toBe(false);
  });
});

describe("disposition drafts, replay resolution, and comparison payloads", () => {
  it("provides default disposition draft and enforces minimum rationale length", () => {
    expect(getDispositionDraft({}, "exec-1")).toEqual(DEFAULT_DISPOSITION_DRAFT);
    expect(DISPOSITION_OUTCOME_OPTIONS).toHaveLength(3);

    expect(canSubmitDisposition(undefined)).toBe(false);
    expect(
      canSubmitDisposition({
        outcome: "replay_result_accepted",
        rationale: "   short ",
      }),
    ).toBe(false);
    expect(
      canSubmitDisposition({
        outcome: "replay_result_accepted",
        rationale: "  Verified replay metrics match expected bounds.  ",
      }),
    ).toBe(true);

    expect(
      buildDispositionPayload({
        outcome: "replay_result_accepted",
        rationale: "  Verified replay metrics match expected bounds.  ",
      }),
    ).toEqual({
      outcome: "replay_result_accepted",
      rationale: "Verified replay metrics match expected bounds.",
    });
    expect(
      buildDispositionPayload({
        outcome: "replay_result_accepted",
        rationale: "short",
      }),
    ).toBeNull();
  });

  it("evaluates replay pair resolution eligibility and terminal state", () => {
    const unresolvedTerminal = makeLabRun({
      recovery_state: "terminal_outcome_unknown",
      disposition: null,
      replay_children: [
        {
          execution_id: "exec-002",
          status: "completed",
          attempts: 1,
          recovery_state: "recovered",
        },
      ],
    });
    expect(getReplayResolutionState(unresolvedTerminal)).toEqual({
      needsResolution: true,
      replayChild: unresolvedTerminal.replay_children![0],
      isTerminal: true,
    });

    const unresolvedRunning = makeLabRun({
      recovery_state: "terminal_outcome_unknown",
      disposition: null,
      replay_children: [
        {
          execution_id: "exec-003",
          status: "running",
          attempts: 1,
          recovery_state: "replaying",
        },
      ],
    });
    expect(getReplayResolutionState(unresolvedRunning)).toEqual({
      needsResolution: true,
      replayChild: unresolvedRunning.replay_children![0],
      isTerminal: false,
    });

    const alreadyResolved = makeLabRun({
      recovery_state: "terminal_outcome_unknown",
      replay_children: unresolvedTerminal.replay_children,
      disposition: {
        id: "disp-1",
        replay_execution_id: "exec-002",
        outcome: "replay_result_accepted",
        rationale: "Confirmed deterministic replay output.",
        created_by: "reviewer-2",
        created_at: "2026-12-13T10:15:00Z",
        source_metrics_sha256: "aaa",
        replay_metrics_sha256: "bbb",
      },
    });
    expect(getReplayResolutionState(alreadyResolved).needsResolution).toBe(
      false,
    );
  });

  it("builds replay comparison payloads with null fallbacks", () => {
    const original = makeLabRun({
      result: {
        metrics: { latency_ms: 14 },
        takeaway: "Original run",
        evidence_class: "deterministic_local_lab_simulation",
      },
    });
    const replay = makeLabRun({
      execution_id: "exec-002",
      result: {
        metrics: { latency_ms: 14 },
        takeaway: "Replay run",
        evidence_class: "deterministic_local_lab_simulation",
      },
    });

    expect(buildReplayComparisonPayload(original, replay)).toEqual({
      evidence_class: "deterministic_local_lab_simulation",
      original: { latency_ms: 14 },
      replay: { latency_ms: 14 },
    });

    expect(
      buildReplayComparisonPayload(
        makeLabRun({ result: null }),
        undefined,
      ),
    ).toEqual({
      evidence_class: "deterministic_local_lab_simulation",
      original: null,
      replay: null,
    });
  });
});
