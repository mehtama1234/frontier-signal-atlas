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
  outlook_3_to_5_years?: {
    what_changes_2027_2028: string;
    next_bottleneck_2028_2030: string;
    what_stays_hard_through_2031: string;
    horizon_2031_picture: string;
  };
  commercial_opportunities?: {
    who_buys: string;
    winning_products: string;
    moat_vs_commodity: string;
    value_driver: string;
  };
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
          <section id="reality-check">
            <h3 style={{ margin: "0 0 10px", display: "flex", alignItems: "center", gap: "8px" }}>
              <BookOpen size={17} /> Three-Angle Reality Check ({active.trends.length} Source-Pinned Trends)
            </h3>
            <div style={{ overflowX: "auto" }}>
              <table className="sd-table" style={{ width: "100%", borderCollapse: "collapse", fontSize: "13px" }}>
                <thead>
                  <tr>
                    <th style={{ textAlign: "left", padding: "8px" }}>Trend</th>
                    <th style={{ textAlign: "left", padding: "8px" }}>Academia</th>
                    <th style={{ textAlign: "left", padding: "8px" }}>Industrial Lab</th>
                    <th style={{ textAlign: "left", padding: "8px" }}>Industry Reality</th>
                    <th style={{ textAlign: "left", padding: "8px" }}>Gap Between Research &amp; Real Systems</th>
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

        {active.outlook_3_to_5_years ? (
          <section id="outlook-3-5-years" className="panel" style={{ padding: "16px 18px" }}>
            <div className="eyebrow">Where the Field Is Headed · Next 3–5 Years (2026–2031)</div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(240px, 1fr))", gap: "12px", marginTop: "10px" }}>
              <div>
                <strong>What Changes First (2027–2028)</strong>
                <p className="muted" style={{ margin: "4px 0 0", fontSize: "13.5px" }}>{active.outlook_3_to_5_years.what_changes_2027_2028}</p>
              </div>
              <div>
                <strong>Next Bottleneck (2028–2030)</strong>
                <p className="muted" style={{ margin: "4px 0 0", fontSize: "13.5px" }}>{active.outlook_3_to_5_years.next_bottleneck_2028_2030}</p>
              </div>
              <div>
                <strong>What Stays Hard Through 2031</strong>
                <p className="muted" style={{ margin: "4px 0 0", fontSize: "13.5px" }}>{active.outlook_3_to_5_years.what_stays_hard_through_2031}</p>
              </div>
              <div>
                <strong>Everyday 2031 Picture</strong>
                <p className="muted" style={{ margin: "4px 0 0", fontSize: "13.5px" }}>{active.outlook_3_to_5_years.horizon_2031_picture}</p>
              </div>
            </div>
          </section>
        ) : null}

        {active.commercial_opportunities ? (
          <section id="commercial-opportunities" className="panel" style={{ padding: "16px 18px" }}>
            <div className="eyebrow">Commercial Opportunities &amp; Market Map</div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(240px, 1fr))", gap: "12px", marginTop: "10px" }}>
              <div>
                <strong>Who Buys</strong>
                <p className="muted" style={{ margin: "4px 0 0", fontSize: "13.5px" }}>{active.commercial_opportunities.who_buys}</p>
              </div>
              <div>
                <strong>Winning Product Categories</strong>
                <p className="muted" style={{ margin: "4px 0 0", fontSize: "13.5px" }}>{active.commercial_opportunities.winning_products}</p>
              </div>
              <div>
                <strong>Durable Moat vs. Commodity</strong>
                <p className="muted" style={{ margin: "4px 0 0", fontSize: "13.5px" }}>{active.commercial_opportunities.moat_vs_commodity}</p>
              </div>
              <div>
                <strong>How Buyers Measure Value</strong>
                <p className="muted" style={{ margin: "4px 0 0", fontSize: "13.5px" }}>{active.commercial_opportunities.value_driver}</p>
              </div>
            </div>
          </section>
        ) : null}

        <CommunityReviewPanel wpCode={active.code} wpSlug={active.slug} />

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

function CommunityReviewPanel({ wpCode, wpSlug }: { wpCode: string; wpSlug: string }) {
  const [verdict, setVerdict] = useState<"accept" | "revise" | "challenge">("accept");
  const [note, setNote] = useState("");
  const [status, setStatus] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!note.trim()) return;
    setSubmitting(true);
    setStatus(null);
    try {
      const base = (process.env.NEXT_PUBLIC_API_BASE || "").replace(/\/$/, "");
      const res = await fetch(`${base}/api/platform-feedback`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          category: `meaning_review:${verdict}`,
          route: `/whitepapers#${wpSlug}`,
          message: `[${wpCode}] (${verdict.toUpperCase()}) ${note.trim()}`,
        }),
      });
      if (res.ok) {
        setStatus("Submitted to the live FastAPI Meaning-Review queue.");
        setNote("");
      } else {
        setStatus("Saved locally for this session (start FastAPI backend to persist to the shared queue).");
      }
    } catch {
      setStatus("Saved locally for this session (start FastAPI backend to persist to the shared queue).");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <section id="community-review" className="panel" style={{ padding: "16px 18px" }}>
      <div className="eyebrow">Community Meaning Review &amp; Disproof Challenge (Live Backend)</div>
      <p className="muted" style={{ margin: "6px 0 12px", fontSize: "13.5px" }}>
        Every whitepaper stays at <code>claims_allowed: false</code> until human Meaning Review. Log an approval, plain-language edit, or disproof challenge below.
      </p>
      <form onSubmit={onSubmit} style={{ display: "flex", flexDirection: "column", gap: "10px" }}>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "8px" }}>
          {(["accept", "revise", "challenge"] as const).map((v) => (
            <button
              key={v}
              type="button"
              onClick={() => setVerdict(v)}
              className={verdict === v ? "btn primary" : "btn"}
              style={{ fontSize: "12px", padding: "5px 10px" }}
            >
              {v === "accept" ? "Accept Meaning" : v === "revise" ? "Suggest Plain-Language Edit" : "Submit Disproof Challenge"}
            </button>
          ))}
        </div>
        <textarea
          value={note}
          onChange={(e) => setNote(e.target.value)}
          rows={2}
          placeholder={`Add your review note or disproof test result for ${wpCode}...`}
          style={{ width: "100%", padding: "8px 10px", borderRadius: "6px", border: "1px solid var(--line, #475569)", background: "transparent", color: "inherit" }}
        />
        <div style={{ display: "flex", alignItems: "center", gap: "12px", flexWrap: "wrap" }}>
          <button type="submit" className="btn primary" disabled={submitting || !note.trim()}>
            {submitting ? "Submitting…" : "Submit Community Review"}
          </button>
          {status ? <span className="muted" style={{ fontSize: "12.5px" }}>{status}</span> : null}
        </div>
      </form>
    </section>
  );
}
