"use client";

import { useMemo } from "react";
import {
  HARDWARE_SPECS,
  buildMissionSpecHandoffUrl,
  computeHardwareBudget,
  type HardwareKey,
} from "./floorData";

export interface SimulatorState {
  simParamsB: number;
  simBits: number;
  simContextK: number;
  simBatch: number;
  simHw: HardwareKey;
}

interface HardwareBudgetSimulatorProps {
  state: SimulatorState;
  onChange: (next: SimulatorState) => void;
}

export function HardwareBudgetSimulator({ state, onChange }: HardwareBudgetSimulatorProps) {
  const { simParamsB, simBits, simContextK, simBatch, simHw } = state;
  const simSpec = HARDWARE_SPECS[simHw];

  const simCalc = useMemo(
    () => computeHardwareBudget(simParamsB, simBits, simContextK, simBatch, simHw),
    [simParamsB, simBits, simContextK, simBatch, simHw],
  );

  const simHandoffUrl = useMemo(
    () => buildMissionSpecHandoffUrl(simParamsB, simBits, simContextK, simHw, simCalc),
    [simParamsB, simBits, simContextK, simHw, simCalc],
  );

  return (
    <section className="guide-sheet panel" data-testid="guide-sheet-03" style={{ marginTop: "18px" }}>
      <div className="guide-sheet-head">
        <div>
          <div className="eyebrow" style={{ color: "var(--teal)" }}>
            Sheet 02 · Interactive Hardware Speed Ceiling &amp; Budget Simulator (Browser Physics Kernel)
          </div>
          <h2 style={{ margin: "4px 0 6px" }}>Test memory ceilings &amp; hand off directly to RooflineOS</h2>
          <p className="muted" style={{ margin: 0, fontSize: "13px" }}>
            Adjust model scale, quantization bits, context length, and target silicon to inspect HBM fit and arithmetic intensity before compiling a governed MissionSpec.
          </p>
        </div>
        <a
          href={simHandoffUrl}
          target="_blank"
          rel="noopener noreferrer"
          className="journey-switch"
          data-testid="btn-sim-handoff-rooflineos"
        >
          Send Budget to RooflineOS (?handoff_b64=) →
        </a>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))", gap: "12px", marginBottom: "14px" }}>
        <label style={{ display: "grid", gap: "4px", fontSize: "12px" }}>
          <span>Target Silicon</span>
          <select
            data-testid="sim-hw-select"
            className="palette-input"
            value={simHw}
            onChange={(e) => onChange({ ...state, simHw: e.target.value as HardwareKey })}
          >
            {(Object.keys(HARDWARE_SPECS) as HardwareKey[]).map((k) => (
              <option key={k} value={k}>
                {HARDWARE_SPECS[k].label}
              </option>
            ))}
          </select>
        </label>
        <label style={{ display: "grid", gap: "4px", fontSize: "12px" }}>
          <span>Model Parameters: <strong>{simParamsB}B</strong></span>
          <input
            type="range"
            data-testid="sim-params-slider"
            min={7}
            max={405}
            step={1}
            value={simParamsB}
            onChange={(e) => onChange({ ...state, simParamsB: Number(e.target.value) })}
          />
        </label>
        <label style={{ display: "grid", gap: "4px", fontSize: "12px" }}>
          <span>Weight Precision: <strong>INT{simBits}</strong></span>
          <select
            data-testid="sim-bits-select"
            className="palette-input"
            value={simBits}
            onChange={(e) => onChange({ ...state, simBits: Number(e.target.value) })}
          >
            <option value={16}>FP16 / BF16 (16-bit)</option>
            <option value={8}>INT8 / FP8 (8-bit)</option>
            <option value={4}>AWQ / GPTQ / FP4 (4-bit)</option>
          </select>
        </label>
        <label style={{ display: "grid", gap: "4px", fontSize: "12px" }}>
          <span>Context: <strong>{simContextK}K word pieces</strong> (Batch {simBatch})</span>
          <input
            type="range"
            min={4}
            max={128}
            step={4}
            value={simContextK}
            onChange={(e) => onChange({ ...state, simContextK: Number(e.target.value) })}
          />
        </label>
      </div>

      <div
        data-testid="guide-sim-readout"
        style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(170px, 1fr))", gap: "10px" }}
      >
        <div className="why-rung-card" style={{ cursor: "default" }}>
          <div className="eyebrow" style={{ color: "var(--teal)" }}>Weights + KV Cache</div>
          <div style={{ fontSize: "20px", fontWeight: 700, marginTop: "4px" }}>{simCalc.totalGb} GB</div>
          <div className="muted" style={{ fontSize: "11.5px" }}>{simCalc.weightGb} GB weights · {simCalc.kvGb} GB KV</div>
        </div>
        <div className="why-rung-card" style={{ cursor: "default" }}>
          <div className="eyebrow" style={{ color: "var(--teal)" }}>Hardware Speed Ceiling Ridge Point</div>
          <div style={{ fontSize: "20px", fontWeight: 700, marginTop: "4px" }}>{simCalc.ridgeFlopsPerByte} FLOP/B</div>
          <div className="muted" style={{ fontSize: "11.5px" }}>Word-by-word writing intensity ~{simCalc.decodeIntensity} FLOP/B</div>
        </div>
        <div className="why-rung-card" style={{ cursor: "default" }}>
          <div className="eyebrow" style={{ color: "var(--teal)" }}>Active Bottleneck</div>
          <div style={{ fontSize: "14px", fontWeight: 700, marginTop: "6px" }}>{simCalc.regime}</div>
          <div className="muted" style={{ fontSize: "11.5px" }}>Limit: waiting_or_movement</div>
        </div>
        <div className="why-rung-card" style={{ cursor: "default", borderColor: simCalc.fits ? "var(--teal)" : "#ef8a57" }}>
          <div className="eyebrow" style={{ color: simCalc.fits ? "var(--teal)" : "#f5b995" }}>Single-Device Fit</div>
          <div style={{ fontSize: "16px", fontWeight: 700, marginTop: "4px" }}>
            {simCalc.fits ? `FITS 1× (${simSpec.memGb} GB)` : `NEEDS ${simCalc.minDevices}× DEVICES`}
          </div>
          <div className="muted" style={{ fontSize: "11.5px" }}>Simulated physics · Draft only (awaiting human sign-off)</div>
        </div>
      </div>

      <div className="guide-title-block">
        <span>FIG. 3 — Interactive hardware speed ceiling budget calculator wired directly to RooflineOS Mission Control via ?handoff_b64=.</span>
        <span className="mono">FSA-002 HARDWARE SIMULATOR · DRAFT · REV A</span>
      </div>
    </section>
  );
}
