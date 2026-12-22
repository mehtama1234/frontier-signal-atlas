import { FUNDAMENTAL_LIMITS } from "../types";
import type { FundamentalLimit, RepoRecord } from "../types";

const LIMIT_COLORS: Record<FundamentalLimit, string> = {
  information: "#c25934",
  waiting_or_movement: "#3b82f6",
  feedback_or_delay: "#d97706",
  sample_support: "#10b981",
  boundary_constraint: "#8b5cf6",
  incentive_or_proxy_gap: "#ec4899",
};

type Props = {
  repos: RepoRecord[];
  limitTotals: Record<FundamentalLimit, number>;
  selectedLimit: FundamentalLimit | "all";
  onSelectCell: (repoSlug: string | "all", limit: FundamentalLimit) => void;
};

export function LimitHeatmap({
  repos,
  limitTotals,
  selectedLimit,
  onSelectCell,
}: Props) {
  const maxTotal = Math.max(1, ...Object.values(limitTotals));
  const maxCell = Math.max(
    1,
    ...repos.flatMap((r) => FUNDAMENTAL_LIMITS.map((l) => r.limits[l.id] || 0)),
  );
  const activeRepos = repos.filter((r) => r.concept_count > 0);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "18px" }}>
      <section className="sd-os-panel sd-os-panel--accent">
        <div className="sd-os-head">
          <div>
            <p className="sd-os-eyebrow">Six fundamental limits · Cross-course distribution</p>
            <h2 className="sd-os-h2">Where all 634 concepts bottom out</h2>
          </div>
          <span className="sd-os-muted">
            Click any bar or matrix cell to jump straight into matching MML &amp; Why-Ladder briefs
          </span>
        </div>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
            gap: "12px",
          }}
        >
          {FUNDAMENTAL_LIMITS.map((lim) => {
            const count = limitTotals[lim.id] || 0;
            const pct = Math.round((count / maxTotal) * 100);
            const active = selectedLimit === lim.id;
            return (
              <button
                key={lim.id}
                type="button"
                className="sd-os-course-card"
                aria-pressed={active}
                style={{
                  borderColor: active ? "var(--rust)" : undefined,
                  background: active ? "var(--selected-fill)" : undefined,
                }}
                onClick={() => onSelectCell("all", lim.id)}
              >
                <div className="sd-os-course-card__top">
                  <strong style={{ fontSize: "14px" }}>{lim.label}</strong>
                  <span className="sd-os-code">{count}</span>
                </div>
                <p className="sd-os-muted" style={{ margin: 0, fontSize: "13px" }}>
                  {lim.plain}
                </p>
                <div className="sd-os-minibar" aria-hidden="true">
                  <div
                    style={{
                      width: `${pct}%`,
                      background: LIMIT_COLORS[lim.id],
                      borderRadius: "999px",
                    }}
                  />
                </div>
              </button>
            );
          })}
        </div>
      </section>

      <section className="sd-os-panel">
        <div className="sd-os-head">
          <div>
            <p className="sd-os-eyebrow">Cross-repo limit matrix</p>
            <h2 className="sd-os-h2">
              {activeRepos.length} repositories × 6 fundamental limits
            </h2>
          </div>
          <span className="sd-os-muted">Cell intensity scales with verified packet count</span>
        </div>

        <div className="sd-os-heatmap-wrap">
          <table className="sd-os-heatmap" aria-label="Repositories by fundamental limit">
            <thead>
              <tr>
                <th scope="col">Repository</th>
                <th scope="col">Category</th>
                {FUNDAMENTAL_LIMITS.map((lim) => (
                  <th key={lim.id} scope="col">
                    {lim.short}
                  </th>
                ))}
                <th scope="col">Total</th>
              </tr>
            </thead>
            <tbody>
              {activeRepos.map((repo) => (
                <tr key={repo.slug}>
                  <td>{repo.title}</td>
                  <td className="sd-os-muted" style={{ textAlign: "left", whiteSpace: "nowrap" }}>
                    {repo.category}
                  </td>
                  {FUNDAMENTAL_LIMITS.map((lim) => {
                    const count = repo.limits[lim.id] || 0;
                    const alpha = count === 0 ? 0 : 0.18 + 0.72 * (count / maxCell);
                    return (
                      <td key={lim.id}>
                        <button
                          type="button"
                          disabled={count === 0}
                          className={`sd-os-heatcell ${count === 0 ? "sd-os-heatcell--0" : ""}`}
                          style={
                            count > 0
                              ? {
                                  background: `color-mix(in srgb, ${LIMIT_COLORS[lim.id]} ${Math.round(alpha * 100)}%, var(--paper))`,
                                }
                              : undefined
                          }
                          title={`${repo.title} · ${lim.label}: ${count} packets`}
                          onClick={() => onSelectCell(repo.slug, lim.id)}
                        >
                          {count || "·"}
                        </button>
                      </td>
                    );
                  })}
                  <td>
                    <span className="sd-os-code">{repo.concept_count}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
