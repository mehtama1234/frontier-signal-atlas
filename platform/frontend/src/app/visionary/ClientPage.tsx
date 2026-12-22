"use client";

import { useMemo, useState } from "react";
import { Compass, ExternalLink, ShieldAlert, Sparkles } from "lucide-react";
import rawConstellation from "../../data/course-constellation-visionary.json";

type ProductItem = {
  repo: string;
  visionTitle: string;
  code: string;
  name: string;
  subtitle: string;
  limits: string;
  githubUrl: string;
  pagesUrl: string;
  hasStudio: boolean;
};

type RawCourse = {
  repo: string;
  vision_title: string;
  github_url: string;
  pages_url: string;
  has_studio: boolean;
  products: Array<{ code: string; name: string; subtitle: string; limits: string }>;
};

const ALL_COURSES = (rawConstellation as { courses: RawCourse[] }).courses;

export default function VisionaryClientPage() {
  const [platformFilter, setPlatformFilter] = useState<string>("all");

  const visionaryCourses = useMemo(
    () => ALL_COURSES.filter((c) => c.products && c.products.length > 0),
    []
  );

  const products = useMemo<ProductItem[]>(() => {
    const out: ProductItem[] = [];
    for (const c of visionaryCourses) {
      if (platformFilter !== "all" && c.repo !== platformFilter) continue;
      for (const p of c.products) {
        out.push({
          repo: c.repo,
          visionTitle: c.vision_title || c.repo,
          code: p.code,
          name: p.name,
          subtitle: p.subtitle,
          limits: p.limits,
          githubUrl: c.github_url,
          pagesUrl: c.pages_url,
          hasStudio: c.has_studio,
        });
      }
    }
    return out;
  }, [visionaryCourses, platformFilter]);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "20px", color: "#e6edf3" }}>
      <div
        style={{
          background: "linear-gradient(135deg, #111827 0%, #1e1b4b 100%)",
          color: "#f8fafc",
          borderRadius: "12px",
          padding: "22px 26px",
          border: "1px solid #3730a3",
        }}
      >
        <div style={{ fontSize: "0.75rem", letterSpacing: "0.08em", textTransform: "uppercase", color: "#a5b4fc", marginBottom: "6px", fontWeight: 600 }}>
          Cross-Course Platform Visionary · AbPortfolio &amp; AbKillSwitch
        </div>
        <h1 style={{ margin: "0 0 8px", fontSize: "1.75rem", fontWeight: 600, color: "#f8fafc" }}>
          Unified Product North-Star Portfolio
        </h1>
        <p style={{ margin: 0, color: "#e0e7ff", maxWidth: "76ch", fontSize: "0.92rem", lineHeight: 1.5 }}>
          Every Product North Star below is derived directly from SHA-256 pinned course findings, colliding pairs of the
          6 fundamental limits, and deterministic Zero-GPU lab proofs—strictly gated at{" "}
          <code>draft_awaiting_meaning_review</code> until human sign-off.
        </p>
      </div>

      <div style={{ display: "flex", flexWrap: "wrap", gap: "8px", alignItems: "center" }}>
        <button
          type="button"
          onClick={() => setPlatformFilter("all")}
          style={{
            padding: "6px 12px",
            borderRadius: "999px",
            border: platformFilter === "all" ? "1px solid #5eead4" : "1px solid #334155",
            background: platformFilter === "all" ? "#134e4a" : "#1a2230",
            color: platformFilter === "all" ? "#ccfbf1" : "#cbd5e1",
            fontSize: "0.82rem",
            fontWeight: 600,
            cursor: "pointer",
          }}
        >
          All Platforms ({visionaryCourses.reduce((a, c) => a + c.products.length, 0)} Products)
        </button>
        {visionaryCourses.map((c) => {
          const active = platformFilter === c.repo;
          return (
            <button
              key={c.repo}
              type="button"
              onClick={() => setPlatformFilter(c.repo)}
              style={{
                padding: "6px 12px",
                borderRadius: "999px",
                border: active ? "1px solid #818cf8" : "1px solid #334155",
                background: active ? "#312e81" : "#1a2230",
                color: active ? "#e0e7ff" : "#cbd5e1",
                fontSize: "0.82rem",
                fontWeight: 600,
                cursor: "pointer",
              }}
            >
              {c.repo} ({c.products.length})
            </button>
          );
        })}
      </div>

      <section
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fill, minmax(320px, 1fr))",
          gap: "16px",
        }}
      >
        {products.map((p) => (
          <article
            key={`${p.repo}-${p.code}-${p.name}`}
            style={{
              background: "#121821",
              border: "1px solid #243042",
              borderRadius: "10px",
              padding: "18px",
              display: "flex",
              flexDirection: "column",
              gap: "10px",
              color: "#e6edf3",
            }}
          >
            <div style={{ display: "flex", flexWrap: "wrap", gap: "6px", alignItems: "center" }}>
              <span style={{ fontSize: "0.73rem", padding: "2px 8px", borderRadius: "999px", background: "#312e81", color: "#c7d2fe", fontWeight: 700 }}>
                {p.code}
              </span>
              <span style={{ fontSize: "0.73rem", padding: "2px 8px", borderRadius: "999px", background: "#1e293b", color: "#94a3b8", fontFamily: "monospace" }}>
                {p.repo}
              </span>
            </div>
            <h2 style={{ margin: 0, fontSize: "1.08rem", fontWeight: 700, color: "#f8fafc", display: "flex", alignItems: "center", gap: "6px" }}>
              <Sparkles size={15} color="#5eead4" /> {p.name}
            </h2>
            {p.subtitle && <div style={{ fontSize: "0.86rem", color: "#cbd5e1" }}>{p.subtitle}</div>}
            {p.limits && (
              <div style={{ fontSize: "0.82rem", padding: "9px 11px", borderRadius: "6px", background: "#172030", border: "1px solid #2b3a50", color: "#cbd5e1", lineHeight: 1.45 }}>
                <strong style={{ color: "#f8fafc" }}>Colliding Limits:</strong> {p.limits}
              </div>
            )}
            <div style={{ display: "flex", gap: "12px", marginTop: "auto", paddingTop: "10px", borderTop: "1px solid #243042", fontSize: "0.83rem" }}>
              <a href={`${p.githubUrl}/blob/main/vision/PRODUCTS-A-B-C-D-SPECS.md`} target="_blank" rel="noopener noreferrer" style={{ color: "#60a5fa", textDecoration: "none", fontWeight: 600, display: "inline-flex", alignItems: "center", gap: "4px" }}>
                <Compass size={13} /> Spec <ExternalLink size={12} />
              </a>
              {p.hasStudio && (
                <a href={`${p.pagesUrl}studio.html`} target="_blank" rel="noopener noreferrer" style={{ color: "#5eead4", textDecoration: "none", fontWeight: 600 }}>
                  Open 5-Tab Studio ↗
                </a>
              )}
            </div>
          </article>
        ))}
      </section>

      <div
        style={{
          background: "#2a1f0a",
          border: "1px solid #b45309",
          borderRadius: "10px",
          padding: "14px 18px",
          display: "flex",
          alignItems: "center",
          gap: "10px",
          fontSize: "0.86rem",
          color: "#fde68a",
        }}
      >
        <ShieldAlert size={18} color="#fbbf24" />
        <span>
          <strong>Meaning Review Contract:</strong> Every Product North Star stays at{" "}
          <code>draft_awaiting_meaning_review</code> (<code>claims_allowed: false</code>) until verified by{" "}
          <code>vision/verify_claims_gate.py</code> and human Meaning Review.
        </span>
      </div>
    </div>
  );
}
