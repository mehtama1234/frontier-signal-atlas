"use client";

import { useState } from "react";
import { TaskProgress, type TaskItem, type TaskStep, type ToolCall } from "@mehtama1234/signal-desk-ui/agent";

export function AgentGovernancePanel({
  runId,
  planId,
  runState,
}: {
  runId?: string;
  planId?: string;
  runState?: string;
}) {
  const [decisionNote, setDecisionNote] = useState<string>("");

  const isComplete = runState === "completed" || runState === "succeeded";
  const isRunning = runState === "running" || runState === "queued";
  const isBlocked = runState === "failed" || runState === "aborted" || runState === "cancelled";

  const steps: TaskStep[] = [
    { label: "Pin research sources (verified source fingerprint)", state: "done" },
    { label: "Compile MissionSpec contract", state: runId ? "done" : "waiting" },
    {
      label: "Execute governed agent workflow",
      state: isComplete ? "done" : isRunning ? "running" : isBlocked ? "failed" : "waiting",
      reason: isBlocked ? `Run ended in terminal state: ${runState}` : undefined,
    },
    { label: "Independent Blinded Human Review", state: "needs", reason: "Requires independent human reviewer sign-off" },
  ];

  const calls: ToolCall[] = [
    { tool: "atlas.plan_review", detail: `Plan: ${planId || "roofline-plan-review"}`, result: runId ? `run:${runId}` : "ready" },
    { tool: "roofline.handoff", detail: "Encode ?handoff_b64= MissionSpec", result: "Draft only (awaiting human sign-off)" },
  ];

  const items: TaskItem[] = [
    { label: "Verified source fingerprint pinned", verdict: "match" },
    { label: "MissionSpec schema valid", verdict: runId ? "match" : "check" },
    { label: "Hardware kill-gate verified", verdict: isComplete ? "match" : isBlocked ? "missing" : "check" },
    { label: "Human Review signed", verdict: "missing" },
  ];

  return (
    <section className="panel" style={{ marginTop: "1rem" }} data-testid="agent-signal-desk-progress">
      <TaskProgress
        title={`AgentOS Governed Run Lifecycle${runId ? ` · ${runId}` : ""}`}
        scope="Draft & rehearsal control plane. No external claim is promoted without independent Human Review."
        steps={steps}
        calls={calls}
        items={items}
        verdictWords={{
          match: "verified",
          check: "pending execution",
          missing: "awaiting human or hardware gate",
        }}
        needs={{
          text: decisionNote || "Human Review is required before promoting any run output.",
          actions: (
            <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
              <a href="/blind" className="journey-switch">
                Open Blinded Review →
              </a>
              <button
                type="button"
                className="btn-inline"
                onClick={() => setDecisionNote("Marked for independent reviewer handoff (Draft only — awaiting human sign-off).")}
              >
                Flag for Human Review
              </button>
            </div>
          ),
        }}
      />
    </section>
  );
}
