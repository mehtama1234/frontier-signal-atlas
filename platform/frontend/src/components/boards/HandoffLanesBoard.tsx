"use client";

import { words } from "../../lib/api";

export type HandoffLaneNode = {
  id: string;
  role: string;
  reasoning_mode: string;
  status: string;
  gate_type: string;
  retries: number;
};

export interface HandoffLanesBoardProps {
  nodes: HandoffLaneNode[];
  onSelectNode: (nodeId: string) => void;
  selectedNodeId?: string;
}

type LaneIndex = 0 | 1 | 2;

const LANES: ReadonlyArray<{
  index: LaneIndex;
  title: string;
  subtitle: string;
}> = [
  {
    index: 0,
    title: "Agent Draft",
    subtitle: "Proposes candidate output",
  },
  {
    index: 1,
    title: "Deterministic Verifier",
    subtitle: "Checks schema, digests & bounds",
  },
  {
    index: 2,
    title: "Human Gate / Output",
    subtitle: "Owner sign-off or escalated stop",
  },
];

const STATUS_STYLE: Record<
  string,
  { color: string; bg: string; border: string }
> = {
  passed: {
    color: "#7bdfba",
    bg: "rgba(123, 223, 186, 0.14)",
    border: "rgba(123, 223, 186, 0.45)",
  },
  pending: {
    color: "#a2afbe",
    bg: "rgba(129, 144, 164, 0.14)",
    border: "rgba(129, 144, 164, 0.35)",
  },
  running: {
    color: "#85cafa",
    bg: "rgba(133, 202, 250, 0.14)",
    border: "rgba(133, 202, 250, 0.45)",
  },
  verifying: {
    color: "#d1b5fd",
    bg: "rgba(209, 181, 253, 0.14)",
    border: "rgba(209, 181, 253, 0.45)",
  },
  retrying: {
    color: "#edbd79",
    bg: "rgba(237, 189, 121, 0.14)",
    border: "rgba(237, 189, 121, 0.45)",
  },
  escalated: {
    color: "#fb9a98",
    bg: "rgba(251, 154, 152, 0.18)",
    border: "rgba(251, 154, 152, 0.6)",
  },
};

function classifyLane(node: HandoffLaneNode): LaneIndex {
  const gate = node.gate_type.toLowerCase();
  if (gate === "human" || gate === "output" || node.status === "escalated") {
    return 2;
  }
  if (
    node.status === "verifying" ||
    node.status === "retrying" ||
    node.status === "passed" ||
    gate.includes("verif") ||
    gate.includes("determin") ||
    gate.includes("schema")
  ) {
    return 1;
  }
  return 0;
}

export function HandoffLanesBoard({
  nodes,
  onSelectNode,
  selectedNodeId,
}: HandoffLanesBoardProps) {
  const laneBuckets: Record<LaneIndex, HandoffLaneNode[]> = {
    0: [],
    1: [],
    2: [],
  };

  for (const node of nodes) {
    laneBuckets[classifyLane(node)].push(node);
  }

  const escalatedCount = nodes.filter((n) => n.status === "escalated").length;
  const humanGateCount = nodes.filter(
    (n) => n.gate_type.toLowerCase() === "human",
  ).length;
  const totalRetries = nodes.reduce((sum, n) => sum + (n.retries || 0), 0);

  return (
    <div
      className="mt-4 rounded-lg border border-[#293341] bg-[#0e141f] p-4"
      role="region"
      aria-label="Handoff lanes board"
    >
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <div>
          <div className="mono text-[11px] uppercase tracking-wider text-[#78e4c1]">
            HandoffLanes · Bounded Loop Control
          </div>
          <p className="m-0 mt-0.5 text-xs text-[#a2afbe]">
            Agent Draft → Deterministic Verifier → Human Gate / Output
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2 text-xs">
          <span className="rounded border border-[#293341] bg-[#131a26] px-2 py-0.5 text-[#a2afbe]">
            {nodes.length} {nodes.length === 1 ? "node" : "nodes"}
          </span>
          <span className="rounded border border-[#293341] bg-[#131a26] px-2 py-0.5 text-[#edbd79]">
            {totalRetries} {totalRetries === 1 ? "retry" : "retries"}
          </span>
          {humanGateCount > 0 && (
            <span className="rounded border border-[#78e4c1]/40 bg-[#78e4c1]/10 px-2 py-0.5 text-[#78e4c1]">
              {humanGateCount} human {humanGateCount === 1 ? "gate" : "gates"}
            </span>
          )}
          {escalatedCount > 0 && (
            <span className="rounded border border-[#fb9a98]/60 bg-[#fb9a98]/15 px-2 py-0.5 font-medium text-[#fb9a98]">
              {escalatedCount} escalated {escalatedCount === 1 ? "stop" : "stops"}
            </span>
          )}
        </div>
      </div>

      {nodes.length === 0 ? (
        <p className="muted text-sm">No department nodes available.</p>
      ) : (
        <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
          {LANES.map((lane) => {
            const laneNodes = laneBuckets[lane.index];
            return (
              <div
                key={lane.index}
                className="flex flex-col rounded-md border border-[#293341] bg-[#131a26] p-3"
                aria-label={`${lane.title} lane`}
              >
                <div className="mb-2.5 flex items-start justify-between gap-2 border-b border-[#293341] pb-2">
                  <div>
                    <div className="flex items-center gap-1.5 text-sm font-semibold text-[#e6edf5]">
                      <span>{lane.title}</span>
                      {lane.index < 2 && (
                        <span
                          aria-hidden="true"
                          className="text-xs text-[#78e4c1]"
                        >
                          →
                        </span>
                      )}
                    </div>
                    <div className="text-[11px] text-[#a2afbe]">
                      {lane.subtitle}
                    </div>
                  </div>
                  <span className="mono rounded bg-[#0b0f17] px-1.5 py-0.5 text-[11px] text-[#a2afbe]">
                    {laneNodes.length}
                  </span>
                </div>

                {laneNodes.length === 0 ? (
                  <div className="flex flex-1 items-center justify-center rounded border border-dashed border-[#293341] p-4 text-center text-xs text-[#8394a7]">
                    No nodes currently in {lane.title.toLowerCase()}
                  </div>
                ) : (
                  <ul className="m-0 flex list-none flex-col gap-2 p-0">
                    {laneNodes.map((node) => {
                      const st =
                        STATUS_STYLE[node.status] ?? STATUS_STYLE.pending;
                      const isHumanGate =
                        node.gate_type.toLowerCase() === "human";
                      const isEscalated = node.status === "escalated";
                      const isSelected = selectedNodeId === node.id;

                      return (
                        <li
                          key={node.id}
                          className="rounded border p-2.5 transition-colors"
                          style={{
                            borderColor: isEscalated
                              ? "rgba(251, 154, 152, 0.7)"
                              : isSelected
                                ? "#78e4c1"
                                : isHumanGate
                                  ? "rgba(120, 228, 193, 0.4)"
                                  : "#293341",
                            background: isEscalated
                              ? "rgba(251, 154, 152, 0.08)"
                              : "#0b0f17",
                          }}
                        >
                          <div className="flex items-start justify-between gap-2">
                            <div className="min-w-0">
                              <div className="truncate text-sm font-medium text-[#e6edf5]">
                                {words(node.role)}
                              </div>
                              <div className="mono text-[11px] text-[#a2afbe]">
                                /{node.reasoning_mode} · gate:{node.gate_type}
                              </div>
                            </div>
                            <span
                              className="shrink-0 rounded-full border px-2 py-0.5 text-[11px] font-medium"
                              style={{
                                color: st.color,
                                background: st.bg,
                                borderColor: st.border,
                              }}
                            >
                              {words(node.status)}
                            </span>
                          </div>

                          <div className="mt-2 flex flex-wrap items-center justify-between gap-2">
                            <div className="flex flex-wrap items-center gap-1.5">
                              <span
                                className="inline-flex items-center gap-1 rounded border px-1.5 py-0.5 text-[11px]"
                                style={{
                                  borderColor:
                                    node.retries > 0
                                      ? "rgba(237, 189, 121, 0.5)"
                                      : "#293341",
                                  color:
                                    node.retries > 0 ? "#edbd79" : "#a2afbe",
                                  background:
                                    node.retries > 0
                                      ? "rgba(237, 189, 121, 0.1)"
                                      : "transparent",
                                }}
                                title={`${node.retries} retry ${node.retries === 1 ? "round" : "rounds"}`}
                              >
                                <span aria-hidden="true">
                                  {node.retries > 0
                                    ? "●".repeat(Math.min(node.retries, 4))
                                    : "○"}
                                </span>
                                <span>
                                  {node.retries}{" "}
                                  {node.retries === 1 ? "retry" : "retries"}
                                </span>
                              </span>

                              {isHumanGate && (
                                <span className="rounded border border-[#78e4c1]/50 bg-[#78e4c1]/15 px-1.5 py-0.5 text-[10px] font-semibold uppercase tracking-wide text-[#78e4c1]">
                                  Human Gate
                                </span>
                              )}

                              {isEscalated && (
                                <span className="rounded border border-[#fb9a98]/70 bg-[#fb9a98]/20 px-1.5 py-0.5 text-[10px] font-semibold uppercase tracking-wide text-[#fb9a98]">
                                  Escalated Stop
                                </span>
                              )}
                            </div>

                            <button
                              type="button"
                              onClick={() => onSelectNode(node.id)}
                              aria-pressed={isSelected}
                              aria-label={`Focus ${words(node.role)} node`}
                              className="rounded border px-2 py-1 text-xs font-medium transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-[#78e4c1]"
                              style={{
                                borderColor: isSelected ? "#78e4c1" : "#3a485c",
                                background: isSelected
                                  ? "rgba(120, 228, 193, 0.18)"
                                  : "#162030",
                                color: isSelected ? "#78e4c1" : "#e6edf5",
                              }}
                            >
                              {isSelected ? "Focused" : "Focus"}
                            </button>
                          </div>
                        </li>
                      );
                    })}
                  </ul>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
