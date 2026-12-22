import { useMemo, useState } from "react";
import { ClaimMark } from "../sd-ui/finance";
import { FUNDAMENTAL_LIMITS } from "../types";
import type { FundamentalLimit, LabRecord } from "../types";

type Props = {
  labs: LabRecord[];
  selectedRepo: string;
  onClearRepo: () => void;
};

function formatVal(v: string | number | boolean): string {
  if (typeof v === "boolean") return v ? "true" : "false";
  if (typeof v === "number") {
    if (!Number.isFinite(v)) return String(v);
    if (Number.isInteger(v)) return v.toLocaleString("en-US");
    return Math.abs(v) < 0.01 ? v.toExponential(2) : v.toFixed(4).replace(/0+$/, "").replace(/\.$/, "");
  }
  return v;
}

export function LabExplorer({ labs, selectedRepo, onClearRepo }: Props) {
  const [query, setQuery] = useState("");
  const [limit, setLimit] = useState<FundamentalLimit | "all">("all");

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return labs.filter((lab) => {
      if (selectedRepo !== "all" && lab.repo !== selectedRepo) return false;
      if (limit !== "all" && lab.fundamental_limit !== limit) return false;
      if (!q) return true;
      return (
        lab.topic.toLowerCase().includes(q) ||
        lab.lab_id.toLowerCase().includes(q) ||
        lab.repo_title.toLowerCase().includes(q)
      );
    });
  }, [labs, selectedRepo, limit, query]);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
      <section className="sd-os-panel sd-os-panel--accent">
        <div className="sd-os-head">
          <div>
            <p className="sd-os-eyebrow">Deterministic Zero-GPU verification labs</p>
            <h2 className="sd-os-h2">
              {filtered.length} verified simulations across {new Set(filtered.map((l) => l.repo)).size} repositories
            </h2>
          </div>
          {selectedRepo !== "all" && (
            <button type="button" className="sd-os-pill" onClick={onClearRepo}>
              Show all repos ✕
            </button>
          )}
        </div>

        <div className="sd-os-filters">
          <input
            type="search"
            className="sd-os-input"
            style={{ flex: "1 1 240px" }}
            placeholder="Search labs by topic, lab ID, or course..."
            aria-label="Search Zero-GPU labs"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <button
            type="button"
            className="sd-os-pill"
            aria-pressed={limit === "all"}
            onClick={() => setLimit("all")}
          >
            All limits
          </button>
          {FUNDAMENTAL_LIMITS.map((l) => (
            <button
              key={l.id}
              type="button"
              className="sd-os-pill"
              aria-pressed={limit === l.id}
              onClick={() => setLimit(l.id)}
            >
              {l.short}
            </button>
          ))}
        </div>
      </section>

      <div className="sd-os-grid" style={{ gridTemplateColumns: "repeat(auto-fill, minmax(360px, 1fr))" }}>
        {filtered.slice(0, 60).map((lab) => {
          const entries = Object.entries(lab.metrics);
          return (
            <article key={lab.uid} className="sd-os-panel">
              <div className="sd-os-head">
                <div>
                  <p className="sd-os-eyebrow">
                    {lab.repo_title} · {lab.fundamental_limit}
                  </p>
                  <h3 className="sd-os-h2" style={{ fontSize: "16px", marginTop: "3px" }}>
                    {lab.topic}
                  </h3>
                </div>
                <ClaimMark claim="VERIFIED">Deterministic</ClaimMark>
              </div>
              <span className="sd-os-code">{lab.lab_id}.py</span>
              {entries.length > 0 ? (
                (() => {
                  const slice = entries.slice(0, 6);
                  const maxVal = Math.max(
                    ...slice.map(([, v]) => (typeof v === "number" && Number.isFinite(v) ? Math.abs(v) : 0)),
                    1,
                  );
                  return (
                    <div className="sd-os-metrics">
                      {slice.map(([k, v]) => {
                        const pct =
                          typeof v === "number" && Number.isFinite(v)
                            ? Math.max(6, Math.round((Math.abs(v) / maxVal) * 100))
                            : 0;
                        return (
                          <div key={k} className="sd-os-metric">
                            <span className="sd-os-metric__k">{k.replace(/_/g, " ")}</span>
                            <span className="sd-os-metric__v">{formatVal(v)}</span>
                            {pct > 0 && (
                              <div className="sd-os-metric__bar" aria-hidden="true">
                                <span style={{ width: `${pct}%` }} />
                              </div>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  );
                })()
              ) : (
                <p className="sd-os-muted" style={{ margin: 0 }}>
                  Lab executed; no scalar metrics exported.
                </p>
              )}
            </article>
          );
        })}
      </div>

      {filtered.length > 60 && (
        <p className="sd-os-muted">
          Showing first 60 of {filtered.length} labs. Narrow by search or fundamental limit.
        </p>
      )}
    </div>
  );
}
