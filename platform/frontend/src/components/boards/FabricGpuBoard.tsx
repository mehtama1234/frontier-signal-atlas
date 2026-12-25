"use client";

import { words } from "../../lib/api";

export type FabricGpuRoof = {
  arithmetic_intensity: number;
  ridge_point: number;
  regime: string;
  kv_gb_per_step: number;
  tokens_per_sec: number;
  eagle3_active: boolean;
};

export interface FabricGpuBoardProps {
  roof?: FabricGpuRoof | null;
  precision: string;
  kv_compression: string;
}

const KV_MODES: ReadonlyArray<{
  id: "mha" | "gqa" | "mla";
  label: string;
  compressionLabel: string;
  ratio: number;
  relativePct: number;
  note: string;
}> = [
  {
    id: "mha",
    label: "MHA",
    compressionLabel: "1×",
    ratio: 1,
    relativePct: 100,
    note: "Full per-head K/V tensors",
  },
  {
    id: "gqa",
    label: "GQA",
    compressionLabel: "8×",
    ratio: 8,
    relativePct: 12.5,
    note: "Grouped-query shared K/V heads",
  },
  {
    id: "mla",
    label: "MLA",
    compressionLabel: "28×",
    ratio: 28,
    relativePct: 100 / 28,
    note: "Low-rank latent KV projection",
  },
];

export function FabricGpuBoard({
  roof,
  precision,
  kv_compression,
}: FabricGpuBoardProps) {
  const activeKv = kv_compression.toLowerCase();
  const activePrecision = precision.toUpperCase();
  const isComputeBound = roof
    ? roof.arithmetic_intensity >= roof.ridge_point
    : false;

  const ridgeRatio = roof
    ? roof.arithmetic_intensity / Math.max(roof.ridge_point, 1e-6)
    : 0;
  const clampedLog = Math.max(-2, Math.min(2, Math.log10(Math.max(ridgeRatio, 1e-3))));
  const markerPct = roof ? 50 + (clampedLog / 2) * 46 : 50;

  return (
    <section
      className="panel"
      aria-label="Simulated physics kernel GPU board"
    >
      <div className="row">
        <div>
          <div className="mono text-[11px] uppercase tracking-wider text-[#78e4c1]">
            ScGpu · Simulated physics kernel
          </div>
          <h2 className="mt-0.5">HBM Memory Wire Speed vs Compute Ridge-Point &amp; KV Footprint</h2>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <span className="rounded border border-[#78e4c1]/40 bg-[#78e4c1]/10 px-2 py-0.5 text-xs font-medium text-[#78e4c1]">
            Simulated physics kernel
          </span>
          <span className="tag">
            {roof ? words(roof.regime) : "Calculating"}
          </span>
        </div>
      </div>

      {!roof ? (
        <p className="muted text-sm" role="status">
          Waiting for simulated physics kernel live readings…
        </p>
      ) : (
        <div className="mt-3 grid grid-cols-1 gap-4 lg:grid-cols-2">
          {/* HBM Bandwidth vs Compute Ridge-Point Meter */}
          <div className="rounded-md border border-[#293341] bg-[#0e141f] p-3.5">
            <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
              <span className="text-xs font-semibold uppercase tracking-wide text-[#e6edf5]">
                HBM Memory Wire Speed vs Compute Ridge-Point
              </span>
              <span
                className="rounded border px-2 py-0.5 text-[11px] font-medium"
                style={{
                  color: isComputeBound ? "#78e4c1" : "#efc98d",
                  borderColor: isComputeBound
                    ? "rgba(120, 228, 193, 0.45)"
                    : "rgba(239, 201, 141, 0.45)",
                  background: isComputeBound
                    ? "rgba(120, 228, 193, 0.12)"
                    : "rgba(239, 201, 141, 0.12)",
                }}
              >
                {isComputeBound ? "Compute-bound" : "HBM memory wire speed bound"}
              </span>
            </div>

            <div className="relative mt-4 mb-2 h-8 rounded border border-[#293341] bg-[#131a26]">
              {/* Left zone: HBM Bandwidth */}
              <div
                className="absolute inset-y-0 left-0 w-1/2 rounded-l bg-[#efc98d]/10"
                aria-hidden="true"
              />
              {/* Right zone: Compute */}
              <div
                className="absolute inset-y-0 right-0 w-1/2 rounded-r bg-[#78e4c1]/10"
                aria-hidden="true"
              />
              {/* Ridge center line */}
              <div
                className="absolute inset-y-0 left-1/2 w-0.5 -translate-x-1/2 border-l border-dashed border-[#a2afbe]"
                aria-hidden="true"
              />
              {/* Live Arithmetic Intensity Marker */}
              <div
                className="absolute top-1/2 h-5 w-3 -translate-x-1/2 -translate-y-1/2 rounded-sm border border-[#0b0f17] shadow"
                style={{
                  left: `${markerPct}%`,
                  background: isComputeBound ? "#78e4c1" : "#efc98d",
                }}
                role="meter"
                aria-label="Arithmetic intensity relative to ridge point"
                aria-valuemin={0}
                aria-valuemax={Math.round(roof.ridge_point * 2)}
                aria-valuenow={Number(roof.arithmetic_intensity.toFixed(2))}
              />
            </div>

            <div className="flex items-center justify-between text-[11px] text-[#a2afbe]">
              <span>HBM Memory Wire Speed Bound</span>
              <span className="mono text-[#e6edf5]">
                Ridge: {roof.ridge_point.toFixed(1)} FLOP/B
              </span>
              <span>Compute Bound</span>
            </div>

            <div className="mt-3 grid grid-cols-3 gap-2 text-xs">
              <div className="rounded border border-[#293341] bg-[#131a26] p-2">
                <div className="text-[11px] text-[#a2afbe]">Intensity</div>
                <div className="mono mt-0.5 font-semibold text-[#e6edf5]">
                  {roof.arithmetic_intensity.toFixed(2)} FLOP/B
                </div>
              </div>
              <div className="rounded border border-[#293341] bg-[#131a26] p-2">
                <div className="text-[11px] text-[#a2afbe]">Work Per Second</div>
                <div className="mono mt-0.5 font-semibold text-[#78e4c1]">
                  {roof.tokens_per_sec.toFixed(1)} tok/s
                </div>
              </div>
              <div className="rounded border border-[#293341] bg-[#131a26] p-2">
                <div className="text-[11px] text-[#a2afbe]">EAGLE-3</div>
                <div
                  className="mono mt-0.5 font-semibold"
                  style={{
                    color: roof.eagle3_active ? "#78e4c1" : "#a2afbe",
                  }}
                >
                  {roof.eagle3_active ? "Active" : "Off"}
                </div>
              </div>
            </div>
          </div>

          {/* KV-Cache Compression Comparison */}
          <div className="rounded-md border border-[#293341] bg-[#0e141f] p-3.5">
            <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
              <span className="text-xs font-semibold uppercase tracking-wide text-[#e6edf5]">
                KV-Cache Relative Footprint
              </span>
              <span className="mono text-[11px] text-[#a2afbe]">
                Active: {activeKv.toUpperCase()} · {activePrecision} ·{" "}
                {roof.kv_gb_per_step.toFixed(3)} GB/step
              </span>
            </div>

            <div className="mt-3 flex flex-col gap-2.5">
              {KV_MODES.map((mode) => {
                const isActive = activeKv === mode.id;
                const precisionScale = precision.toLowerCase() === "fp8" ? 0.5 : 1;
                const effectivePct = mode.relativePct * precisionScale;
                return (
                  <div
                    key={mode.id}
                    className="rounded border p-2"
                    style={{
                      borderColor: isActive ? "#78e4c1" : "#293341",
                      background: isActive
                        ? "rgba(120, 228, 193, 0.08)"
                        : "#131a26",
                    }}
                  >
                    <div className="mb-1 flex items-center justify-between text-xs">
                      <div className="flex items-center gap-2">
                        <span
                          className="mono font-semibold"
                          style={{
                            color: isActive ? "#78e4c1" : "#e6edf5",
                          }}
                        >
                          {mode.label} {mode.compressionLabel}
                        </span>
                        <span className="text-[11px] text-[#a2afbe]">
                          {mode.note}
                        </span>
                      </div>
                      <span className="mono text-[11px] text-[#e6edf5]">
                        {effectivePct.toFixed(1)}% ({activePrecision})
                      </span>
                    </div>
                    <div className="h-2 w-full overflow-hidden rounded bg-[#0b0f17]">
                      <div
                        className="h-full rounded transition-all"
                        style={{
                          width: `${Math.max(effectivePct, 2.5)}%`,
                          background: isActive ? "#78e4c1" : "#526176",
                        }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
