"use client";
import Link from "next/link";
import { useData, Overview, limits, colors, words } from "../../lib/api";
export default function Home() {
  const { data: d, error } = useData<Overview>("/atlas/overview");
  return (
    <>
      <div className="eyebrow">Signal-Desk Studio</div>
      <h1>Workspace overview</h1>
      <p className="intro">
        Trace research evidence into serving decisions and verified department
        runs.
      </p>
      <div className="kpis">
        {(
          ["repos", "themes", "papers", "claims", "labs", "watchlist"] as const
        ).map((k) => (
          <div className="card" key={k}>
            <div className="muted">
              {k === "repos" ? "Repositories" : k[0].toUpperCase() + k.slice(1)}
            </div>
            <div className="big">
              {d?.[
                (k + "_count") as keyof Omit<Overview, "limit_distribution">
              ] ?? "—"}
            </div>
          </div>
        ))}
      </div>
      {error && <p className="error">{error}</p>}
      <div className="columns">
        <section className="panel hero" style={{ flex: 1.7 }}>
          <h2>North Star flywheel</h2>
          <svg
            className="chart"
            viewBox="0 0 560 270"
            aria-label="Explore the three connected workspaces"
          >
            <defs>
              <pattern
                id="dots"
                width="15"
                height="15"
                patternUnits="userSpaceOnUse"
              >
                <circle cx="2" cy="2" r="1" fill="#3a5158" />
              </pattern>
            </defs>
            <rect width="560" height="270" fill="url(#dots)" />
            <g fill="none" stroke="#517a7f">
              <ellipse
                cx="280"
                cy="148"
                rx="169"
                ry="90"
                strokeDasharray="5 5"
              />
              <path d="M258 62L134 182M166 203H398M429 182L305 65" />
            </g>
            {[
              [280, 53, "AtlasOS", "Evidence radar", "atlas", "#82d8c0"],
              [422, 203, "FabricOS", "Inference fabric", "fabric", "#b3a5ef"],
              [135, 203, "AgentOS", "Verified workflows", "agents", "#83baf0"],
            ].map(([x, y, name, sub, url, col]) => (
              <Link href={"/" + url} key={name}>
                <g transform={`translate(${x},${y})`}>
                  <rect
                    x="-76"
                    y="-29"
                    width="152"
                    height="60"
                    rx="12"
                    fill="#172632"
                    stroke={String(col)}
                  />
                  <text textAnchor="middle" fill={String(col)} fontSize="18">
                    {name}
                  </text>
                  <text y="19" textAnchor="middle" fill="#b5c5cf" fontSize="10">
                    {sub}
                  </text>
                </g>
              </Link>
            ))}
          </svg>
        </section>
        <section className="panel">
          <h2>Fundamental limits</h2>
          {limits.map((l, i) => (
            <div key={l}>
              <div className="row">
                <span>{words(l)}</span>
                <b>{d?.limit_distribution[l] ?? (d ? 0 : "—")}</b>
              </div>
              <div className="bar">
                <i
                  style={{
                    background: colors[i],
                    width:
                      (100 * (d?.limit_distribution[l] || 0)) /
                        Math.max(
                          1,
                          ...Object.values(d?.limit_distribution || {}),
                        ) +
                      "%",
                  }}
                />
              </div>
            </div>
          ))}
        </section>
      </div>
      <Link className="action" href="/labs">
        Explore phase-transition labs →
      </Link>
    </>
  );
}
