"use client";

import { useState } from "react";
import {
  buildPhaseHeatmapAriaLabel,
  isBullishCell,
  type PhaseSweep,
} from "./labsHelpers";

type PhaseHeatmapProps = {
  d: PhaseSweep;
  x: number[];
  y: number[];
};

export function PhaseHeatmap({ d, x, y }: PhaseHeatmapProps) {
  const [cell, setCell] = useState<[number, number]>([0, 0]);
  const n = x.length;
  const w = 370 / n;
  const h = 180 / n;

  return (
    <>
      <svg
        className="chart"
        viewBox="0 0 470 240"
        role="img"
        aria-label={buildPhaseHeatmapAriaLabel(d, x, y, cell)}
      >
        {d.matrix.map((row, j) =>
          row.map((v, i) => {
            const bull = isBullishCell(v, d.threshold);
            const px = 65 + i * w;
            const py = 12 + (n - 1 - j) * h;
            return (
              <g key={i + "-" + j} onMouseEnter={() => setCell([i, j])}>
                <rect
                  x={px}
                  y={py}
                  width={w}
                  height={h}
                  fill={bull ? "#347d71" : "#503e50"}
                  stroke="#17222c"
                />
                {i > 0 && isBullishCell(row[i - 1], d.threshold) !== bull && (
                  <path
                    d={`M ${px} ${py} v ${h}`}
                    stroke="#f4dc9b"
                    strokeWidth="3"
                  />
                )}
                {j > 0 && isBullishCell(d.matrix[j - 1][i], d.threshold) !== bull && (
                  <path
                    d={`M ${px} ${py + h} h ${w}`}
                    stroke="#f4dc9b"
                    strokeWidth="3"
                  />
                )}
              </g>
            );
          }),
        )}
        <g fill="#bbccda" fontSize="10">
          <text x="62" y="207">
            {x[0]}
          </text>
          <text x="432" y="207" textAnchor="end">
            {x[n - 1]}
          </text>
          <text x="245" y="227" textAnchor="middle">
            {d.x_label}
          </text>
          <text x="54" y="22" textAnchor="end">
            {y[n - 1]}
          </text>
          <text x="54" y="190" textAnchor="end">
            {y[0]}
          </text>
          <text transform="translate(18 109) rotate(-90)" textAnchor="middle">
            {d.y_label}
          </text>
        </g>
      </svg>
      <div className="row">
        <small>
          Bear ▪ <span style={{ color: "#74d4b0" }}>Bull ≥ {d.threshold}</span>
        </small>
        <small>
          {x[cell[0]]}, {y[cell[1]]} → {d.matrix[cell[1]][cell[0]].toFixed(3)}{" "}
          {d.z_label}
        </small>
      </div>
      <details className="scroll">
        <summary>Inspect all phase-sweep values</summary>
        <table>
          <caption>
            {d.z_label} values over {d.x_label} and {d.y_label}; bullish threshold {d.threshold}
          </caption>
          <thead>
            <tr>
              <th scope="col">
                {d.y_label} / {d.x_label}
              </th>
              {x.map((value) => (
                <th scope="col" key={value}>
                  {value}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {d.matrix.map((row, j) => (
              <tr key={y[j]}>
                <th scope="row">{y[j]}</th>
                {row.map((value, i) => (
                  <td key={`${j}-${i}`}>
                    {value.toFixed(3)} · {isBullishCell(value, d.threshold) ? "Bull" : "Bear"}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </details>
    </>
  );
}
