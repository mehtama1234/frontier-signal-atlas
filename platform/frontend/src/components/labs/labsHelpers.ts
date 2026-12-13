import type { Lab, LabRun } from "../../lib/api";

export type PhaseModelSpec = {
  name: string;
  x: readonly [number, number];
  y: readonly [number, number];
  fixed: string;
  label: string;
  range: readonly [number, number, number, number];
};

export const PHASE_MODELS = {
  rsi: {
    name: "RSI · Amdahl ceiling",
    x: [0.05, 0.95],
    y: [1, 4],
    fixed: "cog_speedup",
    label: "Cognitive speedup",
    range: [1, 100, 1, 50],
  },
  hpma: {
    name: "HPMA · Error cascades",
    x: [1, 60],
    y: [0.5, 1],
    fixed: "p_step",
    label: "Per-step accuracy",
    range: [0.5, 1, 0.01, 0.94],
  },
  spot_compute: {
    name: "Spot compute · Clearing price",
    x: [1, 7],
    y: [1, 6],
    fixed: "repl",
    label: "Replacement price ($/hr)",
    range: [1, 10, 0.25, 2.5],
  },
  kelly_survival: {
    name: "Kelly · Non-ergodic survival",
    x: [0, 3],
    y: [0.1, 0.9],
    fixed: "mu",
    label: "Annual drift",
    range: [0.05, 1, 0.01, 0.35],
  },
} as const satisfies Record<string, PhaseModelSpec>;

export type PhaseModelId = keyof typeof PHASE_MODELS;

export type PhaseSweep = {
  matrix: number[][];
  threshold: number;
  x_label: string;
  y_label: string;
  z_label: string;
};

export type PhaseSweepRequest = {
  model: PhaseModelId;
  x_values: number[];
  y_values: number[];
  fixed_params: Record<string, number>;
};

export type SweepSummary = {
  totalCells: number;
  bullishCells: number;
  bearishCells: number;
  bullishRatio: number;
  minValue: number | null;
  maxValue: number | null;
};

export type LinkedLabRef = {
  repo: string;
  lab: string;
};

export type DispositionDraft = {
  outcome: string;
  rationale: string;
};

export type DispositionOutcomeOption = {
  value: string;
  label: string;
};

export type ReplayComparisonPayload = {
  evidence_class: "deterministic_local_lab_simulation";
  original: Record<string, unknown> | null;
  replay: Record<string, unknown> | null;
};

export const PHASE_SWEEP_STEPS = 11;
export const ACTIVE_RUN_STATUSES = ["queued", "running"] as const;
export const TERMINAL_REPLAY_STATUSES = [
  "completed",
  "failed",
  "rejected",
  "timed_out",
] as const;
export const MIN_DISPOSITION_RATIONALE_LENGTH = 8;
export const MAX_DISPOSITION_RATIONALE_LENGTH = 1000;

export const DEFAULT_DISPOSITION_DRAFT: DispositionDraft = {
  outcome: "prior_outcome_remains_unknown",
  rationale: "",
};

export const DISPOSITION_OUTCOME_OPTIONS: readonly DispositionOutcomeOption[] = [
  { value: "replay_result_accepted", label: "Accept the replay result" },
  { value: "replay_result_rejected", label: "Reject the replay result" },
  {
    value: "prior_outcome_remains_unknown",
    label: "Leave the prior outcome unresolved",
  },
] as const;

export function buildSweepAxis(
  bounds: readonly [number, number],
  integer = false,
  steps = PHASE_SWEEP_STEPS,
): number[] {
  const safeSteps = Math.max(2, Math.floor(steps));
  const [start, end] = bounds;
  const span = end - start;
  const denominator = safeSteps - 1;
  return Array.from({ length: safeSteps }, (_, i) =>
    Number((start + (span * i) / denominator).toFixed(integer ? 0 : 3)),
  );
}

export function buildPhaseSweepRequest(
  model: PhaseModelId,
  fixedValue: number,
  steps = PHASE_SWEEP_STEPS,
): PhaseSweepRequest {
  const spec = PHASE_MODELS[model];
  return {
    model,
    x_values: buildSweepAxis(spec.x, model === "hpma", steps),
    y_values: buildSweepAxis(spec.y, false, steps),
    fixed_params: { [spec.fixed]: fixedValue },
  };
}

export function isBullishCell(value: number, threshold: number): boolean {
  return value >= threshold;
}

export function summarizeSweepMatrix(sweep: PhaseSweep): SweepSummary {
  let totalCells = 0;
  let bullishCells = 0;
  let minValue: number | null = null;
  let maxValue: number | null = null;

  for (const row of sweep.matrix) {
    for (const value of row) {
      totalCells += 1;
      if (isBullishCell(value, sweep.threshold)) {
        bullishCells += 1;
      }
      if (minValue === null || value < minValue) {
        minValue = value;
      }
      if (maxValue === null || value > maxValue) {
        maxValue = value;
      }
    }
  }

  return {
    totalCells,
    bullishCells,
    bearishCells: totalCells - bullishCells,
    bullishRatio: totalCells > 0 ? bullishCells / totalCells : 0,
    minValue,
    maxValue,
  };
}

export function buildPhaseHeatmapAriaLabel(
  sweep: PhaseSweep,
  x: readonly number[],
  y: readonly number[],
  cell: readonly [number, number],
): string {
  const [col, row] = cell;
  const value = sweep.matrix[row][col];
  const regime = isBullishCell(value, sweep.threshold) ? "bull" : "bear";
  return `${sweep.z_label} phase sweep across ${sweep.x_label} and ${sweep.y_label}. Threshold ${sweep.threshold}; selected point ${x[col]} by ${y[row]} is ${regime} at ${value.toFixed(3)}.`;
}

export function formatLabStatus(status: string): string {
  return status.replaceAll("_", " ");
}

export function isTerminalReplayStatus(status: string): boolean {
  return (TERMINAL_REPLAY_STATUSES as readonly string[]).includes(status);
}

export function hasActiveLabRuns(runs: readonly LabRun[] | undefined): boolean {
  if (!runs?.length) return false;
  return runs.some((run) =>
    (ACTIVE_RUN_STATUSES as readonly string[]).includes(run.status),
  );
}

export function parseRetryAfterSeconds(
  retryAfter: string | null | undefined,
  minSeconds = 1,
  maxSeconds = 60,
): number {
  if (retryAfter === null || retryAfter === undefined || retryAfter.trim() === "") {
    return minSeconds;
  }
  const hintedSeconds = Number(retryAfter);
  if (!Number.isFinite(hintedSeconds)) {
    return minSeconds;
  }
  return Math.max(minSeconds, Math.min(maxSeconds, hintedSeconds));
}

export function formatWorkerBusyMessage(retrySeconds: number): string {
  return `The lab worker is busy. Try again in ${retrySeconds} second${retrySeconds === 1 ? "" : "s"}. Your selected lab is saved.`;
}

export function buildRepositoryLabRowId(repoId: string, labId: string): string {
  return `repository-lab-${encodeURIComponent(repoId)}-${encodeURIComponent(labId)}`;
}

export function matchesLinkedLab(
  lab: Pick<Lab, "repo_id" | "lab_id">,
  linkedLab: LinkedLabRef | null,
): boolean {
  return !!linkedLab && linkedLab.repo === lab.repo_id && linkedLab.lab === lab.lab_id;
}

export function hasLinkedLabInCatalog(
  labs: readonly Pick<Lab, "repo_id" | "lab_id">[] | undefined,
  linkedLab: LinkedLabRef | null,
): boolean {
  if (!linkedLab || !labs?.length) return false;
  return labs.some((lab) => matchesLinkedLab(lab, linkedLab));
}

export function getDispositionDraft(
  drafts: Record<string, DispositionDraft>,
  executionId: string,
): DispositionDraft {
  return drafts[executionId] ?? DEFAULT_DISPOSITION_DRAFT;
}

export function canSubmitDisposition(
  draft: DispositionDraft | undefined,
): boolean {
  if (!draft) return false;
  return draft.rationale.trim().length >= MIN_DISPOSITION_RATIONALE_LENGTH;
}

export function buildDispositionPayload(
  draft: DispositionDraft | undefined,
): { outcome: string; rationale: string } | null {
  if (!draft || !canSubmitDisposition(draft)) return null;
  return {
    outcome: draft.outcome,
    rationale: draft.rationale.trim(),
  };
}

export function getReplayResolutionState(run: LabRun): {
  needsResolution: boolean;
  replayChild: NonNullable<LabRun["replay_children"]>[number] | null;
  isTerminal: boolean;
} {
  const replayChild = run.replay_children?.[0] ?? null;
  const needsResolution =
    run.recovery_state === "terminal_outcome_unknown" &&
    !!replayChild &&
    !run.disposition;
  return {
    needsResolution,
    replayChild,
    isTerminal: replayChild ? isTerminalReplayStatus(replayChild.status) : false,
  };
}

export function buildReplayComparisonPayload(
  run: LabRun,
  replay: LabRun | undefined,
): ReplayComparisonPayload {
  return {
    evidence_class: "deterministic_local_lab_simulation",
    original: run.result?.metrics ?? null,
    replay: replay?.result?.metrics ?? null,
  };
}
