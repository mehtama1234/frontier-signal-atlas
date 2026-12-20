"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { BookOpen, ExternalLink, ArrowRight, ShieldAlert, Search } from "lucide-react";
import paperData from "../../data/paper-findings.json";

type NorthStarOwner = "AgentOS" | "FabricOS" | "AtlasOS";

interface PaperFinding {
  id: string;
  title: string;
  authors_year: string;
  source_ref: string;
  theme: string;
  subtheme: string;
  fundamental_limit: string;
  north_star_owner: NorthStarOwner;
  what_changed: string;
  key_mechanism: string;
  disproof_boundary: string;
  linked_repo: string;
  linked_lab: string;
  studio_route: string;
  review_status: string;
  claims_allowed: boolean;
}

const PAPERS = paperData.papers as PaperFinding[];

const LIMITS = [
  "all",
  "information",
  "waiting_or_movement",
  "feedback_or_delay",
  "sample_support",
  "boundary_constraint",
  "incentive_or_proxy_gap",
] as const;

const OWNERS: readonly ("all" | NorthStarOwner)[] = ["all", "AgentOS", "FabricOS", "AtlasOS"];

const LIMIT_PLAIN: Record<string, string> = {
  all: "All 6 Limits",
  information: "Missing Information",
  waiting_or_movement: "Waiting on Data Movement",
  feedback_or_delay: "Late Feedback & Delay",
  sample_support: "Too Few Examples",
  boundary_constraint: "Hard Physical Ceiling",
  incentive_or_proxy_gap: "Score vs. Real Goal",
};

const NORTH_STAR_META: Record<NorthStarOwner, { subtitle: string; route: string }> = {
  AgentOS: {
    subtitle: "Software teams that check every handoff, verify work before passing it on, and keep honest pricing and trust records.",
    route: "/agents",
  },
  FabricOS: {
    subtitle: "Computers that split reading from writing, keep memory traffic small, and train models using checkable answers.",
    route: "/fabric",
  },
  AtlasOS: {
    subtitle: "Decision tools that pin every claim to a real source, test what could go wrong first, and size bets so one loss cannot wipe you out.",
    route: "/atlas",
  },
};

export default function PaperFindingsPage() {
  const [ownerFilter, setOwnerFilter] = useState<"all" | NorthStarOwner>("all");
  const [limitFilter, setLimitFilter] = useState<string>("all");
  const [query, setQuery] = useState("");

  const countsByOwner = useMemo(() => {
    const out: Record<NorthStarOwner, number> = { AgentOS: 0, FabricOS: 0, AtlasOS: 0 };
    for (const p of PAPERS) out[p.north_star_owner] += 1;
    return out;
  }, []);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return PAPERS.filter((p) => {
      if (ownerFilter !== "all" && p.north_star_owner !== ownerFilter) return false;
      if (limitFilter !== "all" && p.fundamental_limit !== limitFilter) return false;
      if (!q) return true;
      return [
        p.title,
        p.authors_year,
        p.source_ref,
        p.theme,
        p.subtheme,
        p.what_changed,
        p.key_mechanism,
        p.linked_repo,
      ]
        .join(" ")
        .toLowerCase()
        .includes(q);
    });
  }, [ownerFilter, limitFilter, query]);

  return (
    <div style={{ display: "grid", gap: "1.25rem" }}>
      <header className="panel" style={{ padding: "1.25rem 1.5rem" }}>
        <div style={{ display: "flex", alignItems: "center", gap: "0.5rem", opacity: 0.75, fontSize: "0.78rem", textTransform: "uppercase", letterSpacing: "0.08em" }}>
          <BookOpen size={15} />
          <span>Research Papers in Plain Everyday Language</span>
        </div>
        <h1 style={{ margin: "0.35rem 0 0.5rem", fontSize: "1.6rem" }}>
          Research Papers → 6 Real-World Limits → Working Software Tools
        </h1>
        <p style={{ margin: 0, opacity: 0.85, maxWidth: "74ch", lineHeight: 1.55 }}>
          Every paper below is broken down into three plain facts: what changed, why that change works, and what test
          breaks it — with zero assumed background and direct links to the tools that use it (<strong>AgentOS</strong>,{" "}
          <strong>FabricOS</strong>, and <strong>AtlasOS</strong>).
        </p>
        <div
          style={{
            marginTop: "0.85rem",
            padding: "0.65rem 0.85rem",
            borderRadius: "6px",
            border: "1px solid rgba(180, 120, 20, 0.35)",
            background: "rgba(180, 120, 20, 0.08)",
            display: "flex",
            alignItems: "center",
            gap: "0.55rem",
            fontSize: "0.84rem",
          }}
        >
          <ShieldAlert size={16} />
          <span>
            <strong>Review Gate:</strong> All {PAPERS.length} paper finding records remain{" "}
            <code>draft_awaiting_meaning_review</code> (<code>claims_allowed: false</code>) until authorized human Meaning Review.
          </span>
        </div>
      </header>

      <section style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(240px, 1fr))", gap: "0.85rem" }}>
        {(["AgentOS", "FabricOS", "AtlasOS"] as NorthStarOwner[]).map((owner) => {
          const active = ownerFilter === owner;
          return (
            <button
              key={owner}
              type="button"
              onClick={() => setOwnerFilter(active ? "all" : owner)}
              className="panel"
              style={{
                textAlign: "left",
                padding: "1rem 1.1rem",
                cursor: "pointer",
                borderWidth: active ? "2px" : "1px",
              }}
            >
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
                <strong style={{ fontSize: "1.05rem" }}>{owner}</strong>
                <span style={{ fontSize: "0.8rem", opacity: 0.75 }}>{countsByOwner[owner]} papers</span>
              </div>
              <p style={{ margin: "0.4rem 0 0.6rem", fontSize: "0.84rem", opacity: 0.8, lineHeight: 1.4 }}>
                {NORTH_STAR_META[owner].subtitle}
              </p>
              <span style={{ fontSize: "0.78rem", opacity: 0.75 }}>
                {active ? "Filtered (click to show all)" : "Click to filter by North Star"}
              </span>
            </button>
          );
        })}
      </section>

      <section className="panel" style={{ padding: "1rem 1.25rem", display: "grid", gap: "0.75rem" }}>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "0.6rem", alignItems: "center" }}>
          <div style={{ display: "flex", alignItems: "center", gap: "0.4rem", flex: "1 1 260px" }}>
            <Search size={15} />
            <input
              type="search"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search papers, authors, themes, mechanisms, or repos..."
              aria-label="Search paper findings"
              style={{ width: "100%", padding: "0.45rem 0.65rem", borderRadius: "6px" }}
            />
          </div>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "0.35rem" }}>
            {OWNERS.map((owner) => (
              <button
                key={owner}
                type="button"
                onClick={() => setOwnerFilter(owner)}
                style={{
                  padding: "0.32rem 0.68rem",
                  borderRadius: "999px",
                  fontSize: "0.78rem",
                  cursor: "pointer",
                  fontWeight: ownerFilter === owner ? 700 : 400,
                }}
              >
                {owner === "all" ? "All North Stars" : owner}
              </button>
            ))}
          </div>
        </div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "0.35rem", alignItems: "center" }}>
          <span style={{ fontSize: "0.76rem", opacity: 0.7, marginRight: "0.25rem" }}>Fundamental limit:</span>
          {LIMITS.map((lim) => (
            <button
              key={lim}
              type="button"
              onClick={() => setLimitFilter(lim)}
              style={{
                padding: "0.26rem 0.6rem",
                borderRadius: "999px",
                fontSize: "0.75rem",
                cursor: "pointer",
                fontWeight: limitFilter === lim ? 700 : 400,
              }}
            >
              {lim === "all" ? "All limits" : lim.replaceAll("_", " ")}
            </button>
          ))}
        </div>
        <div style={{ fontSize: "0.8rem", opacity: 0.75 }}>
          Showing <strong>{filtered.length}</strong> of {PAPERS.length} paper findings
        </div>
      </section>

      <section style={{ display: "grid", gap: "0.9rem" }}>
        {filtered.map((paper) => (
          <article key={paper.id} className="panel" style={{ padding: "1.1rem 1.25rem", display: "grid", gap: "0.55rem" }}>
            <div style={{ display: "flex", flexWrap: "wrap", gap: "0.45rem", alignItems: "center", fontSize: "0.75rem" }}>
              <code>{paper.north_star_owner}</code>
              <code>{paper.fundamental_limit}</code>
              <span style={{ opacity: 0.75 }}>
                {paper.theme} · {paper.subtheme}
              </span>
              <span style={{ marginLeft: "auto", opacity: 0.7 }}>{paper.source_ref}</span>
            </div>
            <h2 style={{ margin: 0, fontSize: "1.12rem" }}>
              {paper.title} <span style={{ fontWeight: 400, opacity: 0.75 }}>({paper.authors_year})</span>
            </h2>
            <p style={{ margin: 0, fontSize: "0.9rem" }}>
              <strong>What changed:</strong> {paper.what_changed}
            </p>
            <p style={{ margin: 0, fontSize: "0.9rem" }}>
              <strong>Mechanism:</strong> {paper.key_mechanism}
            </p>
            <p style={{ margin: 0, fontSize: "0.88rem", opacity: 0.88 }}>
              <strong>Disproof / failure boundary:</strong> {paper.disproof_boundary}
            </p>
            <div style={{ display: "flex", flexWrap: "wrap", gap: "0.8rem", alignItems: "center", marginTop: "0.25rem", fontSize: "0.82rem" }}>
              <Link href={paper.studio_route} style={{ display: "inline-flex", alignItems: "center", gap: "0.3rem", fontWeight: 600 }}>
                Open in {paper.north_star_owner} <ArrowRight size={14} />
              </Link>
              <Link href="/labs" style={{ display: "inline-flex", alignItems: "center", gap: "0.3rem" }}>
                Phase Labs <ArrowRight size={14} />
              </Link>
              <a
                href={`https://github.com/mehtama1234/${paper.linked_repo}/blob/HEAD/${paper.linked_lab}`}
                target="_blank"
                rel="noopener noreferrer"
                style={{ display: "inline-flex", alignItems: "center", gap: "0.3rem", opacity: 0.85 }}
              >
                <code>{paper.linked_repo}/{paper.linked_lab}</code> <ExternalLink size={13} />
              </a>
            </div>
          </article>
        ))}
      </section>
    </div>
  );
}
