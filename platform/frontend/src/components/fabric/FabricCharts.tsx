"use client";

import { words } from "../../lib/api";
import {
  ROOFLINE_GRID_TFLOPS,
  ROOFLINE_X_TICKS,
  computeKlPlotBounds,
  computeRooflineAchievedTflops,
  rooflineX,
  rooflineY,
  type Curve,
  type Roof,
} from "./fabricHelpers";

export function Range({
  label,
  v,
  set,
  min,
  max,
  step = 1,
}: {
  label: string;
  v: number;
  set: (v: number) => void;
  min: number;
  max: number;
  step?: number;
}) {
  return (
    <label>
      {label} <b>{v}</b>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={v}
        onChange={(e) => set(+e.target.value)}
      />
    </label>
  );
}

export function RooflinePlot({ r }: { r: Roof }) {
  const v = r.arithmetic_intensity;
  const achieved = computeRooflineAchievedTflops(r);
  return (
    <svg
      className="chart"
      viewBox="0 0 530 220"
      role="img"
      aria-label={`Word-by-word writing hardware speed ceiling, idealized model. Arithmetic intensity ${v.toFixed(3)} FLOP per byte, ridge point ${r.ridge_point.toFixed(2)}, regime ${r.regime}, TTFT ${r.ttft_ms.toFixed(2)} ms, TPOT ${r.tpot_ms.toFixed(2)} ms, work per second ${r.tokens_per_sec.toFixed(2)} word pieces per second.`}
    >
      <g stroke="#334252">
        {ROOFLINE_GRID_TFLOPS.map((tick) => (
          <path key={tick} d={`M47 ${rooflineY(tick)} H505`} />
        ))}
      </g>
      <path
        d={`M47 ${rooflineY(0.001 * r.bandwidth_tb_s)} L${rooflineX(r.ridge_point)} ${rooflineY(r.peak_tflops)} H502`}
        fill="none"
        stroke="#78e4c1"
        strokeWidth="3"
      />
      <path
        d={`M${rooflineX(r.ridge_point)} 20 V183`}
        stroke="#8998a8"
        strokeDasharray="4 4"
      />
      <circle
        cx={rooflineX(v)}
        cy={rooflineY(achieved)}
        r="6"
        fill="#efc98d"
      />
      <g fill="#aebfcb" fontSize="10">
        <text x="6" y="14">
          TFLOP/s
        </text>
        {ROOFLINE_X_TICKS.map((tick) => (
          <text key={tick} x={rooflineX(tick)} y="197">
            {tick}
          </text>
        ))}
        <text x="130" y="216">
          Arithmetic intensity · FLOP/byte (log)
        </text>
        <text x={rooflineX(r.ridge_point) - 46} y="16">
          Ridge {r.ridge_point.toFixed(1)}
        </text>
      </g>
    </svg>
  );
}

export function KLPlot({ d }: { d: Curve }) {
  const { first, last, max, lo, hi, x, y } = computeKlPlotBounds(d.points);
  return (
    <>
      <svg
        className="chart"
        viewBox="0 0 490 194"
        role="img"
        aria-label={`KL guard across ${d.points.length} points, status ${words(d.status)}. Gold utility changes from ${first.gold.toFixed(3)} to ${last.gold.toFixed(3)}; proxy reward changes from ${first.proxy.toFixed(3)} to ${last.proxy.toFixed(3)}. Peak distance ${d.peak_d.toFixed(2)}; stop threshold ${d.trigger_stop_d?.toFixed(2) ?? "not set"}.`}
      >
        <path d={`M40 ${y(0)}H464`} stroke="#526176" />
        {(["gold", "proxy"] as const).map((k) => (
          <polyline
            key={k}
            fill="none"
            stroke={k === "gold" ? "#78e4c1" : "#b19ae2"}
            strokeWidth="3"
            points={d.points.map((p) => x(p.d) + "," + y(p[k])).join(" ")}
          />
        ))}
        {d.trigger_stop_d !== null && (
          <path
            d={`M${x(d.trigger_stop_d)} 12V165`}
            stroke="#edbd79"
            strokeDasharray="4 3"
          />
        )}
        <g fontSize="10" fill="#b1c1d1">
          <text x="37" y="180">
            0
          </text>
          <text x="165" y="180">
            KL distance (√KL)
          </text>
          <text x="455" y="180">
            {max}
          </text>
          <text x="2" y="24">
            {hi.toFixed(1)}
          </text>
          <text x="2" y="160">
            {lo.toFixed(1)}
          </text>
        </g>
      </svg>
      <details className="scroll">
        <summary>Inspect all KL guard values</summary>
        <table>
          <caption>
            KL guard curve values ({words(d.status)}); peak distance{" "}
            {d.peak_d.toFixed(2)}; stop threshold{" "}
            {d.trigger_stop_d?.toFixed(2) ?? "not set"}
          </caption>
          <thead>
            <tr>
              <th scope="col">KL distance (√KL)</th>
              <th scope="col">Gold utility</th>
              <th scope="col">Proxy reward</th>
            </tr>
          </thead>
          <tbody>
            {d.points.map((point) => (
              <tr key={point.d}>
                <th scope="row">{point.d.toFixed(3)}</th>
                <td>{point.gold.toFixed(4)}</td>
                <td>{point.proxy.toFixed(4)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </details>
    </>
  );
}
