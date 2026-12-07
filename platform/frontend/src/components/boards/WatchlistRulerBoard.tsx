"use client";

import React, { useMemo, useState } from "react";

export type SignalDirection =
  | "watching"
  | "confirmed"
  | "falsified"
  | "inconclusive";

export interface WatchlistSignalItem {
  id: string;
  status: string;
  kpi?: string;
  title?: string;
  cadence?: string;
  baseline_dec_2026?: string;
  bull_confirmation_2027?: string;
  bear_disproof_2027?: string;
}

export interface WatchlistObservationItem {
  id: string;
  signal_id: string;
  proposed_status: string;
  observed_value: number;
  unit: string;
  evidence: string;
  review_status: string;
  created_at: string;
  meaning_review_link?: {
    review_id: string;
    decision: string;
    review_status: string;
    claims_allowed: boolean;
  } | null;
}

export interface WatchlistRulerBoardProps {
  signals: WatchlistSignalItem[];
  observations: WatchlistObservationItem[];
  selectedSignalId?: string;
  onSelectSignal: (id: string) => void;
}

const DIRECTIONS: Array<{
  key: SignalDirection;
  label: string;
  symbol: string;
  pillClass: string;
  activeClass: string;
  markColor: string;
}> = [
  {
    key: "watching",
    label: "Watching",
    symbol: "○",
    pillClass: "border-slate-500/40 text-slate-200 hover:border-slate-400",
    activeClass: "border-teal-400 bg-teal-500/15 text-teal-200",
    markColor: "#94a3b8",
  },
  {
    key: "confirmed",
    label: "Confirmed",
    symbol: "▲",
    pillClass: "border-emerald-500/40 text-emerald-200 hover:border-emerald-400",
    activeClass: "border-emerald-400 bg-emerald-500/15 text-emerald-100",
    markColor: "#34d399",
  },
  {
    key: "falsified",
    label: "Falsified",
    symbol: "▼",
    pillClass: "border-rose-500/40 text-rose-200 hover:border-rose-400",
    activeClass: "border-rose-400 bg-rose-500/15 text-rose-100",
    markColor: "#fb7185",
  },
  {
    key: "inconclusive",
    label: "Inconclusive",
    symbol: "◆",
    pillClass: "border-amber-500/40 text-amber-200 hover:border-amber-400",
    activeClass: "border-amber-400 bg-amber-500/15 text-amber-100",
    markColor: "#fbbf24",
  },
];

function normalizeDirection(rawStatus: string | undefined): SignalDirection {
  const value = (rawStatus || "").toLowerCase().trim();
  if (value === "confirmed" || value === "on_track") return "confirmed";
  if (value === "falsified") return "falsified";
  if (value === "inconclusive") return "inconclusive";
  return "watching";
}

function directionMeta(dir: SignalDirection) {
  return DIRECTIONS.find((d) => d.key === dir) ?? DIRECTIONS[0];
}

function renderMarkShape(
  dir: SignalDirection,
  cx: number,
  cy: number,
  color: string,
  filled: boolean
) {
  if (dir === "confirmed") {
    return (
      <polygon
        points={`${cx},${cy - 6} ${cx + 6},${cy + 5} ${cx - 6},${cy + 5}`}
        fill={filled ? color : "none"}
        stroke={color}
        strokeWidth={1.8}
      />
    );
  }
  if (dir === "falsified") {
    return (
      <polygon
        points={`${cx - 6},${cy - 5} ${cx + 6},${cy - 5} ${cx},${cy + 6}`}
        fill={filled ? color : "none"}
        stroke={color}
        strokeWidth={1.8}
      />
    );
  }
  if (dir === "inconclusive") {
    return (
      <polygon
        points={`${cx},${cy - 6} ${cx + 6},${cy} ${cx},${cy + 6} ${cx - 6},${cy}`}
        fill={filled ? color : "none"}
        stroke={color}
        strokeWidth={1.8}
      />
    );
  }
  return (
    <circle
      cx={cx}
      cy={cy}
      r={5}
      fill={filled ? color : "none"}
      stroke={color}
      strokeWidth={1.8}
    />
  );
}

export function WatchlistRulerBoard({
  signals,
  observations,
  selectedSignalId,
  onSelectSignal,
}: WatchlistRulerBoardProps) {
  const [directionFilter, setDirectionFilter] = useState<
    "all" | SignalDirection
  >("all");

  const observationCountsByDir = useMemo(() => {
    const counts: Record<SignalDirection, number> = {
      watching: 0,
      confirmed: 0,
      falsified: 0,
      inconclusive: 0,
    };
    for (const obs of observations) {
      counts[normalizeDirection(obs.proposed_status)] += 1;
    }
    return counts;
  }, [observations]);

  const observationCountBySignal = useMemo(() => {
    const map = new Map<string, number>();
    for (const obs of observations) {
      map.set(obs.signal_id, (map.get(obs.signal_id) ?? 0) + 1);
    }
    return map;
  }, [observations]);

  const filteredObservations = useMemo(() => {
    if (directionFilter === "all") return observations;
    return observations.filter(
      (obs) => normalizeDirection(obs.proposed_status) === directionFilter
    );
  }, [observations, directionFilter]);

  const filteredSignals = useMemo(() => {
    if (directionFilter === "all") return signals;
    return signals.filter(
      (sig) =>
        normalizeDirection(sig.status) === directionFilter ||
        observations.some(
          (obs) =>
            obs.signal_id === sig.id &&
            normalizeDirection(obs.proposed_status) === directionFilter
        )
    );
  }, [signals, observations, directionFilter]);

  const rulerWidth = 920;
  const padX = 110;
  const usableWidth = rulerWidth - padX - 24;

  const signalStep =
    signals.length > 1 ? usableWidth / Math.max(1, signals.length - 1) : 0;
  const obsStep =
    filteredObservations.length > 1
      ? usableWidth / Math.max(1, filteredObservations.length - 1)
      : 0;

  return (
    <section
      aria-label="Watchlist signal ruler board"
      className="my-4 rounded-xl border border-slate-700/70 bg-slate-900/60 p-4 text-slate-100"
    >
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <div className="text-[11px] font-mono uppercase tracking-widest text-teal-300">
            TrWatch · Signal Ledger &amp; Ruler
          </div>
          <h3 className="mt-0.5 text-base font-semibold text-slate-100">
            Published Signals vs. Candidate Observations
          </h3>
        </div>
        <span
          data-testid="published-candidate-boundary"
          className="inline-flex items-center gap-1.5 rounded-full border border-amber-500/40 bg-amber-500/10 px-2.5 py-1 text-xs font-medium text-amber-200"
        >
          <span>Published ≠ Candidate</span>
          <span className="text-amber-300/80">· unverified candidates stay separate</span>
        </span>
      </div>

      {/* Interactive directional signal strip */}
      <div
        role="group"
        aria-label="Directional signal filter strip"
        className="mt-3 flex flex-wrap items-center gap-2"
      >
        <button
          type="button"
          aria-pressed={directionFilter === "all"}
          onClick={() => setDirectionFilter("all")}
          className={`inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1 text-xs font-medium transition ${
            directionFilter === "all"
              ? "border-teal-400 bg-teal-500/15 text-teal-200"
              : "border-slate-700 bg-slate-800/70 text-slate-300 hover:border-slate-500"
          }`}
        >
          <span>All</span>
          <span className="rounded bg-slate-950/60 px-1.5 py-0.5 font-mono text-[11px]">
            {observations.length}
          </span>
        </button>

        {DIRECTIONS.map((dir) => {
          const isActive = directionFilter === dir.key;
          return (
            <button
              key={dir.key}
              type="button"
              aria-pressed={isActive}
              onClick={() =>
                setDirectionFilter(isActive ? "all" : dir.key)
              }
              className={`inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1 text-xs font-medium transition ${
                isActive ? dir.activeClass : `bg-slate-800/50 ${dir.pillClass}`
              }`}
            >
              <span aria-hidden="true">{dir.symbol}</span>
              <span>{dir.label}</span>
              <span className="rounded bg-slate-950/60 px-1.5 py-0.5 font-mono text-[11px]">
                {observationCountsByDir[dir.key]}
              </span>
            </button>
          );
        })}
      </div>

      {/* Scaled SVG signal mark ruler */}
      <div className="mt-3 rounded-lg border border-slate-800 bg-slate-950/70 p-2">
        <svg
          viewBox={`0 0 ${rulerWidth} 92`}
          className="h-24 w-full"
          role="img"
          aria-label={`Signal mark ruler: ${signals.length} published signals and ${filteredObservations.length} candidate observations`}
        >
          {/* Published track */}
          <text
            x={8}
            y={28}
            fill="#78e4c1"
            fontSize="10"
            fontFamily="ui-monospace, monospace"
          >
            PUBLISHED
          </text>
          <line
            x1={padX}
            y1={24}
            x2={rulerWidth - 16}
            y2={24}
            stroke="#334155"
            strokeWidth={1.5}
          />
          {signals.map((sig, idx) => {
            const cx =
              signals.length === 1 ? padX + usableWidth / 2 : padX + idx * signalStep;
            const dir = normalizeDirection(sig.status);
            const meta = directionMeta(dir);
            const isSelected = sig.id === selectedSignalId;
            return (
              <g
                key={`pub-${sig.id}`}
                onClick={() => onSelectSignal(sig.id)}
                style={{ cursor: "pointer" }}
              >
                <title>{`${sig.id}: published ${sig.status}`}</title>
                {isSelected && (
                  <circle
                    cx={cx}
                    cy={24}
                    r={10}
                    fill="none"
                    stroke="#78e4c1"
                    strokeWidth={1.5}
                    strokeDasharray="2 2"
                  />
                )}
                {renderMarkShape(dir, cx, 24, "#78e4c1", true)}
              </g>
            );
          })}

          {/* Boundary divider */}
          <line
            x1={8}
            y1={46}
            x2={rulerWidth - 8}
            y2={46}
            stroke="#475569"
            strokeWidth={1}
            strokeDasharray="4 4"
          />

          {/* Candidate track */}
          <text
            x={8}
            y={72}
            fill="#fbbf24"
            fontSize="10"
            fontFamily="ui-monospace, monospace"
          >
            CANDIDATE
          </text>
          <line
            x1={padX}
            y1={68}
            x2={rulerWidth - 16}
            y2={68}
            stroke="#334155"
            strokeWidth={1.5}
            strokeDasharray="3 3"
          />
          {filteredObservations.map((obs, idx) => {
            const cx =
              filteredObservations.length === 1
                ? padX + usableWidth / 2
                : padX + idx * obsStep;
            const dir = normalizeDirection(obs.proposed_status);
            const meta = directionMeta(dir);
            return (
              <g
                key={`cand-${obs.id}`}
                onClick={() => onSelectSignal(obs.signal_id)}
                style={{ cursor: "pointer" }}
              >
                <title>{`${obs.id} (${obs.signal_id}): candidate ${obs.proposed_status} · ${obs.review_status}`}</title>
                {renderMarkShape(dir, cx, 68, meta.markColor, false)}
              </g>
            );
          })}
        </svg>

        <div className="mt-1 flex flex-wrap items-center justify-between gap-2 border-t border-slate-800/80 pt-1.5 text-[11px] text-slate-400">
          <div className="flex flex-wrap items-center gap-3">
            <span>Filled teal = Published canonical status</span>
            <span>Hollow colored = Unverified candidate observation</span>
          </div>
          <div className="flex flex-wrap items-center gap-2 font-mono">
            <span>○ Watching</span>
            <span>▲ Confirmed</span>
            <span>▼ Falsified</span>
            <span>◆ Inconclusive</span>
          </div>
        </div>
      </div>

      {/* Empty observation lane note */}
      {filteredObservations.length === 0 && (
        <p className="mt-2.5 text-xs text-slate-400" role="status">
          No candidate observations match the{" "}
          <span className="font-semibold text-slate-200">{directionFilter}</span>{" "}
          direction filter. Published signal statuses remain unchanged.
        </p>
      )}

      {/* Clickable signal pills */}
      <div className="mt-3">
        <div className="mb-1.5 text-[11px] font-mono uppercase tracking-wider text-slate-400">
          Signals ({filteredSignals.length}/{signals.length})
        </div>
        {filteredSignals.length === 0 ? (
          <p className="text-xs text-slate-400">
            No signals match this directional filter.
          </p>
        ) : (
          <div
            role="group"
            aria-label="Watchlist signal pills"
            className="flex flex-wrap gap-2"
          >
            {filteredSignals.map((sig) => {
              const isSelected = sig.id === selectedSignalId;
              const candCount = observationCountBySignal.get(sig.id) ?? 0;
              return (
                <button
                  key={sig.id}
                  type="button"
                  aria-pressed={isSelected}
                  onClick={() => onSelectSignal(sig.id)}
                  className={`inline-flex items-center gap-2 rounded-full border px-3 py-1 text-xs transition ${
                    isSelected
                      ? "border-teal-400 bg-teal-500/15 text-teal-100"
                      : "border-slate-700 bg-slate-800/60 text-slate-200 hover:border-slate-500"
                  }`}
                >
                  <span className="font-mono font-semibold">{sig.id}</span>
                  <span className="max-w-[180px] truncate text-slate-300">
                    {sig.kpi || sig.title || sig.status}
                  </span>
                  <span className="rounded bg-slate-950/70 px-1.5 py-0.5 text-[10px] font-mono uppercase text-teal-300">
                    {sig.status.replaceAll("_", " ")}
                  </span>
                  {candCount > 0 && (
                    <span className="rounded bg-amber-500/15 px-1.5 py-0.5 text-[10px] font-mono text-amber-200">
                      {candCount} cand
                    </span>
                  )}
                </button>
              );
            })}
          </div>
        )}
      </div>
    </section>
  );
}
