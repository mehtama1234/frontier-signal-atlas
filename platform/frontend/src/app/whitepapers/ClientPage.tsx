"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { BookOpen, Printer, Presentation, Layers3, ShieldAlert } from "lucide-react";
import { Iso25DIllustration, LimitDistributionChart } from "../../components/Iso25DIllustration";
import {
  Badge,
  BoundaryNote,
  CnBeforeAfterBoard,
  ExportChecklist,
  OpeningBand,
  XrLimitBoard,
} from "../../components/signal-desk-ui/StudioPrimitives";
import { EvSealedBoard } from "../../components/signal-desk-ui/EvSealedBoard";

export interface WhitepaperRecord {
  id: string;
  code: string;
  slug: string;
  pillar_slug: string;
  title: string;
  subtitle: string;
  north_star_name: string;
  fundamental_limit: string;
  review_status: string;
  claims_allowed: boolean;
  everyday_words: string[];
  question_and_purpose: string;
  plain_language_brief: string;
  why_it_is_a_problem: string;
  why_it_is_challenging: string;
  why_sota_works: string;
  five_whys: { step: number; question: string; answer: string }[];
  why_ladder: {
    what_changed: string;
    why_it_helps: string;
    why_that_matters: string;
    fundamental_limit: string;
    simple_picture: string;
    disproof_test: string;
  };
  familiar_situation: string;
  what_analogy_does_not_preserve: string;
  answer_changing_condition?: string;
  limit_counts?: Record<string, number>;
  lab_verification?: {
    lab_id: string;
    metrics: Record<string, unknown>;
    takeaway: string;
  };
  trends?: {
    slug: string;
    title: string;
    maturity: string;
    fundamental_limit: string;
    academia_signal: string;
    industrial_lab_signal: string;
    industry_signal: string;
    gap_diagnosis: string;
  }[];
  future_3_to_5_years?: {
    year_1: string;
    year_3: string;
    year_5: string;
    what_could_stall_it: string;
  };
  commercial_opportunities?: {
    who_pays: string;
    budget_pain: string;
    defensible_wedge: string;
    build_vs_buy_trap: string;
    business_model: string;
  };
  sources: { path: string; sha256: string; inspection_scope: string }[];
}

export default function WhitepapersClientPage({
  whitepapers,
  limitCounts,
}: {
  whitepapers: WhitepaperRecord[];
  limitCounts: Record<string, number>;
}) {
  const [selectedSlug, setSelectedSlug] = useState<string>(whitepapers[0]?.slug ?? "");
  const [exportAlt, setExportAlt] = useState("First-principles SOTA whitepaper with 2.5D plates and SHA-256 ledger");
  const [exportHand, setExportHand] = useState<[boolean, boolean, boolean]>([true, true, false]);
  const active = useMemo(
    () => whitepapers.find((w) => w.slug === selectedSlug) ?? whitepapers[0],
    [whitepapers, selectedSlug]
  );

  if (!active) return null;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "18px" }}>
      <OpeningBand
        kicker="First-Principles Publication Series · Zero Clichés · Zero Unanchored Jargon"
        title={`SOTA First-Principles Whitepapers (${whitepapers.length} Publications)`}
        dek="Every whitepaper explains why a problem is hard in everyday words, climbs 5 explicit Whys down to one of the 6 fundamental limits, pairs custom 2.5D isometric architectural plates with Zero-GPU lab proof, and triangulates Academia vs. Industrial Lab vs. Industry."
      />

      <BoundaryNote>
        <strong>New Here? Zero Background Needed:</strong> Every whitepaper starts with an everyday puzzle, a 2.5D
        visual diagram, and five plain <em>Why?</em> steps before any technical table. All {whitepapers.length}{" "}
        whitepapers stay at <code>review_status: draft_awaiting_meaning_review</code> (<code>claims_allowed: false</code>
        ) until Human Meaning Review in <Link href="/blind">/blind</Link>. Use <strong>Print / PDF</strong> for handouts.
      </BoundaryNote>

      <section className="panel" style={{ padding: "14px 16px" }}>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "8px", alignItems: "center", justifyContent: "space-between" }}>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
            {whitepapers.map((wp) => (
              <button
                key={wp.slug}
                type="button"
                onClick={() => setSelectedSlug(wp.slug)}
                className={wp.slug === active.slug ? "btn primary" : "btn"}
                style={{ fontSize: "12px", padding: "6px 11px" }}
              >
                <strong>{wp.code}</strong> · {wp.title.slice(0, 28)}
                {wp.title.length > 28 ? "…" : ""}
              </button>
            ))}
          </div>
          <div style={{ display: "flex", gap: "8px" }}>
            <button type="button" className="btn" onClick={() => window.print()}>
              <Printer size={14} style={{ marginRight: "5px", verticalAlign: "-2px" }} />
              Print / Save PDF
            </button>
            <Link href="/decks" className="btn">
              <Presentation size={14} style={{ marginRight: "5px", verticalAlign: "-2px" }} />
              Conference Decks
            </Link>
          </div>
        </div>
      </section>

      <article className="panel" style={{ padding: "22px 24px", display: "flex", flexDirection: "column", gap: "18px" }}>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "8px", alignItems: "center" }}>
          <Badge kind="count">{active.code}</Badge>
          <Badge kind="limit">{active.fundamental_limit.replace(/_/g, " ")}</Badge>
          <Badge kind="status">{active.north_star_name}</Badge>
        </div>

        <div>
          <h2 style={{ margin: "0 0 6px", fontSize: "24px" }}>{active.title}</h2>
          <p className="muted" style={{ margin: 0 }}>{active.subtitle}</p>
        </div>

        <section style={{ padding: "14px 16px", borderRadius: "10px", background: "rgba(255,255,255,0.03)", border: "1px solid var(--line, rgba(148,163,184,0.22))" }}>
          <div style={{ fontSize: "11px", textTransform: "uppercase", letterSpacing: "0.08em", color: "var(--teal, #78e4c1)", fontWeight: 700, marginBottom: "6px" }}>
            1. Plain-Language Executive Brief (Everyday Words First)
          </div>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "6px", marginBottom: "8px" }}>
            {active.everyday_words.map((w) => (
              <Badge key={w} kind="word">{w}</Badge>
            ))}
          </div>
          <p style={{ margin: "0 0 8px", fontWeight: 600 }}>{active.question_and_purpose}</p>
          <p style={{ margin: 0, lineHeight: 1.65 }}>{active.plain_language_brief}</p>
        </section>

        <section style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))", gap: "14px" }}>
          {active.code === "WP-00" ? (
            <>
              <LimitDistributionChart limitCounts={limitCounts} />
              <Iso25DIllustration mode="pillar" topicKey="verifiable-reasoning-and-data-flywheels" />
            </>
          ) : (
            <>
              <Iso25DIllustration mode="pillar" topicKey={active.pillar_slug} />
              <Iso25DIllustration mode="limit" topicKey={active.fundamental_limit} />
            </>
          )}
        </section>

        <section style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(240px, 1fr))", gap: "12px" }}>
          <div className="panel" style={{ padding: "14px" }}>
            <div className="eyebrow">Why It Is a Problem</div>
            <p style={{ margin: "6px 0 0", lineHeight: 1.55 }}>{active.why_it_is_a_problem}</p>
          </div>
          <div className="panel" style={{ padding: "14px" }}>
            <div className="eyebrow">Why It Is Challenging</div>
            <p style={{ margin: "6px 0 0", lineHeight: 1.55 }}>{active.why_it_is_challenging}</p>
          </div>
          <div className="panel" style={{ padding: "14px" }}>
            <div className="eyebrow">Why Modern SOTA Works</div>
            <p style={{ margin: "6px 0 0", lineHeight: 1.55 }}>{active.why_sota_works}</p>
          </div>
        </section>

        <section>
          <h3 style={{ margin: "0 0 10px", display: "flex", alignItems: "center", gap: "8px" }}>
            <Layers3 size={17} /> Deep 5-Whys Chain (Down to the Binding Wall)
          </h3>
          <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
            {active.five_whys.map((item) => (
              <div
                key={item.step}
                style={{
                  padding: "11px 14px",
                  borderRadius: "8px",
                  borderLeft: "3px solid var(--teal, #78e4c1)",
                  background: "rgba(255,255,255,0.025)",
                }}
              >
                <div style={{ fontWeight: 700, fontSize: "13.5px" }}>{item.question}</div>
                <div className="muted" style={{ marginTop: "4px", fontSize: "13.5px", lineHeight: 1.5 }}>{item.answer}</div>
              </div>
            ))}
          </div>
        </section>

        <section style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))", gap: "12px" }}>
          <div className="panel" style={{ padding: "14px" }}>
            <div className="eyebrow">Exact Scope &amp; Where This Rule Stops (No Analogies)</div>
            <p style={{ margin: "6px 0" }}><strong>Direct Physical Reality:</strong> {active.why_ladder.simple_picture}</p>
            <p style={{ margin: 0 }}><strong>Where This Rule Stops:</strong> {active.answer_changing_condition || active.why_ladder.disproof_test}</p>
          </div>
          <div className="panel" style={{ padding: "14px" }}>
            <div className="eyebrow" style={{ display: "flex", alignItems: "center", gap: "6px" }}>
              <ShieldAlert size={13} /> What Would Prove This Wrong (Disproof Test)
            </div>
            <p style={{ margin: "6px 0" }}><strong>Direct Cause:</strong> {active.why_ladder.why_it_helps}</p>
            <p style={{ margin: 0 }}><strong>Disproof Test:</strong> {active.why_ladder.disproof_test}</p>
          </div>
        </section>

        {active.future_3_to_5_years ? (
          <section className="panel" style={{ padding: "16px 18px" }}>
            <div className="eyebrow">Where the Field Is Headed (Next 3 to 5 Years)</div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: "10px", marginTop: "10px" }}>
              <div style={{ padding: "10px 12px", borderRadius: "8px", background: "rgba(255,255,255,0.03)", border: "1px solid var(--border)" }}>
                <strong>Next 12 Months (Year 1)</strong>
                <p className="muted" style={{ margin: "6px 0 0", fontSize: "13px", lineHeight: 1.5 }}>{active.future_3_to_5_years.year_1}</p>
              </div>
              <div style={{ padding: "10px 12px", borderRadius: "8px", background: "rgba(255,255,255,0.03)", border: "1px solid var(--border)" }}>
                <strong>By Year 3</strong>
                <p className="muted" style={{ margin: "6px 0 0", fontSize: "13px", lineHeight: 1.5 }}>{active.future_3_to_5_years.year_3}</p>
              </div>
              <div style={{ padding: "10px 12px", borderRadius: "8px", background: "rgba(255,255,255,0.03)", border: "1px solid var(--border)" }}>
                <strong>By Year 5</strong>
                <p className="muted" style={{ margin: "6px 0 0", fontSize: "13px", lineHeight: 1.5 }}>{active.future_3_to_5_years.year_5}</p>
              </div>
              <div style={{ padding: "10px 12px", borderRadius: "8px", background: "rgba(255,255,255,0.03)", border: "1px solid var(--border)", borderLeft: "3px solid var(--accent, #a64b2a)" }}>
                <strong>What Could Stall Progress</strong>
                <p className="muted" style={{ margin: "6px 0 0", fontSize: "13px", lineHeight: 1.5 }}>{active.future_3_to_5_years.what_could_stall_it}</p>
              </div>
            </div>
          </section>
        ) : null}

        {active.commercial_opportunities ? (
          <section className="panel" style={{ padding: "16px 18px" }}>
            <div className="eyebrow">Commercial Opportunities &amp; Who Pays</div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: "10px", marginTop: "10px" }}>
              <div style={{ padding: "10px 12px", borderRadius: "8px", background: "rgba(255,255,255,0.03)", border: "1px solid var(--border)" }}>
                <strong>Who Pays</strong>
                <p className="muted" style={{ margin: "6px 0 0", fontSize: "13px", lineHeight: 1.5 }}>{active.commercial_opportunities.who_pays}</p>
              </div>
              <div style={{ padding: "10px 12px", borderRadius: "8px", background: "rgba(255,255,255,0.03)", border: "1px solid var(--border)" }}>
                <strong>Real Budget Pain</strong>
                <p className="muted" style={{ margin: "6px 0 0", fontSize: "13px", lineHeight: 1.5 }}>{active.commercial_opportunities.budget_pain}</p>
              </div>
              <div style={{ padding: "10px 12px", borderRadius: "8px", background: "rgba(255,255,255,0.03)", border: "1px solid var(--border)", borderLeft: "3px solid var(--teal, #1f5f5b)" }}>
                <strong>Defensible Product Wedge</strong>
                <p className="muted" style={{ margin: "6px 0 0", fontSize: "13px", lineHeight: 1.5 }}>{active.commercial_opportunities.defensible_wedge}</p>
              </div>
              <div style={{ padding: "10px 12px", borderRadius: "8px", background: "rgba(255,255,255,0.03)", border: "1px solid var(--border)" }}>
                <strong>Trap &amp; Business Model</strong>
                <p className="muted" style={{ margin: "6px 0 4px", fontSize: "13px", lineHeight: 1.45 }}><strong>Trap:</strong> {active.commercial_opportunities.build_vs_buy_trap}</p>
                <p className="muted" style={{ margin: 0, fontSize: "13px", lineHeight: 1.45 }}><strong>Model:</strong> {active.commercial_opportunities.business_model}</p>
              </div>
            </div>
          </section>
        ) : null}

        {active.lab_verification ? (
          <section className="panel" style={{ padding: "14px 16px" }}>
            <div className="eyebrow">Deterministic Zero-GPU Verification Lab · {active.lab_verification.lab_id}</div>
            <p style={{ margin: "6px 0 10px" }}>{active.lab_verification.takeaway}</p>
            <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
              {Object.entries(active.lab_verification.metrics).map(([k, v]) => (
                <Badge key={k} kind="metric">
                  {k.replace(/_/g, " ")}: {String(v)}
                </Badge>
              ))}
            </div>
          </section>
        ) : null}

        {active.trends && active.trends.length > 0 ? (
          <section>
            <h3 style={{ margin: "0 0 10px", display: "flex", alignItems: "center", gap: "8px" }}>
              <BookOpen size={17} /> 3-Lens SOTA Matrix ({active.trends.length} Pinned Trends)
            </h3>
            <div style={{ overflowX: "auto" }}>
              <table className="sd-table" style={{ width: "100%", borderCollapse: "collapse", fontSize: "13px" }}>
                <thead>
                  <tr>
                    <th style={{ textAlign: "left", padding: "8px" }}>Trend</th>
                    <th style={{ textAlign: "left", padding: "8px" }}>Academia</th>
                    <th style={{ textAlign: "left", padding: "8px" }}>Industrial Lab</th>
                    <th style={{ textAlign: "left", padding: "8px" }}>Industry Reality</th>
                    <th style={{ textAlign: "left", padding: "8px" }}>Gap Diagnosis</th>
                  </tr>
                </thead>
                <tbody>
                  {active.trends.map((t) => (
                    <tr key={t.slug} style={{ borderTop: "1px solid var(--line, rgba(148,163,184,0.18))" }}>
                      <td style={{ padding: "8px", verticalAlign: "top", minWidth: "160px" }}>
                        <strong>{t.title}</strong>
                        <div className="muted" style={{ fontSize: "11px" }}>{t.maturity} · {t.fundamental_limit}</div>
                      </td>
                      <td style={{ padding: "8px", verticalAlign: "top" }}>{t.academia_signal}</td>
                      <td style={{ padding: "8px", verticalAlign: "top" }}>{t.industrial_lab_signal}</td>
                      <td style={{ padding: "8px", verticalAlign: "top" }}>{t.industry_signal}</td>
                      <td style={{ padding: "8px", verticalAlign: "top" }}>{t.gap_diagnosis}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        ) : null}

        <section style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(290px, 1fr))", gap: "12px" }}>
          <XrLimitBoard />
          <CnBeforeAfterBoard />
        </section>

        <EvSealedBoard />
        <ExportChecklist
          alt={exportAlt}
          onAltChange={setExportAlt}
          hand={exportHand}
          onHandChange={setExportHand}
          onExport={() => window.print()}
        />
      </article>
    </div>
  );
}
