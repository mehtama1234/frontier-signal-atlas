import { useEffect, useMemo, useState } from "react";
import { ClaimMark } from "../sd-ui/finance";
import { LimitIllustration } from "./LimitIllustration";
import { FUNDAMENTAL_LIMITS } from "../types";
import type { ConceptRecord, FundamentalLimit, RepoRecord } from "../types";

type ReaderLayer = "l1" | "l2" | "l3" | "lenses";

type Props = {
  concepts: ConceptRecord[];
  repos: RepoRecord[];
  selectedRepo: string;
  selectedLimit: FundamentalLimit | "all";
  selectedUid: string | null;
  onSelectRepo: (repo: string) => void;
  onSelectLimit: (limit: FundamentalLimit | "all") => void;
  onSelectConcept: (uid: string) => void;
  onPracticeConcept: (uid: string) => void;
};

export function ConceptReader({
  concepts,
  repos,
  selectedRepo,
  selectedLimit,
  selectedUid,
  onSelectRepo,
  onSelectLimit,
  onSelectConcept,
  onPracticeConcept,
}: Props) {
  const [query, setQuery] = useState("");
  const [layer, setLayer] = useState<ReaderLayer>("l1");
  const [showRubric, setShowRubric] = useState(false);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return concepts.filter((c) => {
      if (selectedRepo !== "all" && c.repo !== selectedRepo) return false;
      if (selectedLimit !== "all" && c.fundamental_limit !== selectedLimit) return false;
      if (!q) return true;
      return (
        c.title.toLowerCase().includes(q) ||
        c.repo_title.toLowerCase().includes(q) ||
        c.layer_1.plain_answer.toLowerCase().includes(q) ||
        c.why_ladder.what_changed.toLowerCase().includes(q)
      );
    });
  }, [concepts, selectedRepo, selectedLimit, query]);

  const active = useMemo(() => {
    if (!filtered.length) return null;
    if (selectedUid) {
      const hit = filtered.find((c) => c.uid === selectedUid);
      if (hit) return hit;
    }
    return filtered[0];
  }, [filtered, selectedUid]);

  useEffect(() => {
    setShowRubric(false);
    if (layer === "lenses" && !active?.three_lenses) {
      setLayer("l1");
    }
  }, [active?.uid]);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
      <section className="sd-os-panel">
        <div className="sd-os-filters">
          <input
            type="search"
            className="sd-os-input"
            style={{ flex: "1 1 240px" }}
            placeholder="Filter concepts by title, plain answer, or mechanism..."
            aria-label="Filter concepts"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <select
            className="sd-os-select"
            aria-label="Filter by repository"
            value={selectedRepo}
            onChange={(e) => onSelectRepo(e.target.value)}
          >
            <option value="all">All repositories ({repos.length})</option>
            {repos
              .filter((r) => r.concept_count > 0)
              .map((r) => (
                <option key={r.slug} value={r.slug}>
                  {r.title} ({r.concept_count})
                </option>
              ))}
          </select>
          <select
            className="sd-os-select"
            aria-label="Filter by fundamental limit"
            value={selectedLimit}
            onChange={(e) => onSelectLimit(e.target.value as FundamentalLimit | "all")}
          >
            <option value="all">All 6 fundamental limits</option>
            {FUNDAMENTAL_LIMITS.map((l) => (
              <option key={l.id} value={l.id}>
                {l.label}
              </option>
            ))}
          </select>
          <span className="sd-os-code">{filtered.length} matching</span>
        </div>
      </section>

      <div className="sd-os-reader-layout">
        <aside className="sd-os-sidebar" aria-label="Matching concepts">
          {filtered.slice(0, 120).map((c) => (
            <button
              key={c.uid}
              type="button"
              className="sd-os-concept-item"
              aria-current={active?.uid === c.uid ? "true" : undefined}
              onClick={() => onSelectConcept(c.uid)}
            >
              <span className="sd-os-concept-item__title">{c.title}</span>
              <span className="sd-os-concept-item__meta">
                <span>{c.repo_title}</span>
                <span>·</span>
                <span>{c.fundamental_limit}</span>
              </span>
            </button>
          ))}
          {filtered.length > 120 && (
            <p className="sd-os-muted" style={{ margin: "6px 4px" }}>
              Showing first 120 of {filtered.length}. Narrow by search, course, or limit.
            </p>
          )}
          {filtered.length === 0 && (
            <div className="sd-os-panel">
              <p className="sd-os-muted" style={{ margin: 0 }}>
                No packets match the current filters.
              </p>
            </div>
          )}
        </aside>

        {active && (
          <article className="sd-os-panel sd-os-panel--accent" aria-live="polite">
            <div className="sd-os-head">
              <div>
                <p className="sd-os-eyebrow">
                  {active.repo_title} · {active.kind.replace("_", " ")} ·{" "}
                  {active.fundamental_limit}
                </p>
                <h2 className="sd-os-h1" style={{ fontSize: "1.55rem" }}>
                  {active.title}
                </h2>
              </div>
              <div style={{ display: "flex", gap: "8px", alignItems: "center", flexWrap: "wrap" }}>
                <ClaimMark claim={active.claims_allowed ? "VERIFIED" : "OBSERVED"}>
                  {active.claims_allowed ? "Meaning accepted" : "Draft awaiting review"}
                </ClaimMark>
                <button
                  type="button"
                  className="sd-os-pill"
                  onClick={() => onPracticeConcept(active.uid)}
                >
                  Practice transfer puzzle →
                </button>
              </div>
            </div>

            <div className="sd-os-layers" role="tablist" aria-label="MML explanation layers">
              <button
                type="button"
                role="tab"
                className="sd-os-layer-btn"
                aria-selected={layer === "l1"}
                onClick={() => setLayer("l1")}
              >
                Layer 1 · Everyday Words &amp; 5-Rung Why-Ladder
              </button>
              <button
                type="button"
                role="tab"
                className="sd-os-layer-btn"
                aria-selected={layer === "l2"}
                onClick={() => setLayer("l2")}
              >
                Layer 2 · Analogy &amp; Transfer Puzzle
              </button>
              <button
                type="button"
                role="tab"
                className="sd-os-layer-btn"
                aria-selected={layer === "l3"}
                onClick={() => setLayer("l3")}
              >
                Layer 3 · Formal Terms &amp; SHA-256 Provenance
              </button>
              {active.three_lenses && (
                <button
                  type="button"
                  role="tab"
                  className="sd-os-layer-btn"
                  aria-selected={layer === "lenses"}
                  onClick={() => setLayer("lenses")}
                >
                  3-Lens Triangulation
                </button>
              )}
            </div>

            {layer === "l1" && (
              <div style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
                <LimitIllustration limit={active.fundamental_limit} title={active.title} />

                {active.layer_1.puzzle && (
                  <div>
                    <p className="sd-os-eyebrow">Everyday puzzle</p>
                    <p style={{ margin: "6px 0 0", fontSize: "16px", fontWeight: 600 }}>
                      {active.layer_1.puzzle}
                    </p>
                  </div>
                )}

                {active.layer_1.everyday_words.length > 0 && (
                  <div className="sd-os-filters">
                    <span className="sd-os-muted">Declared everyday words:</span>
                    {active.layer_1.everyday_words.map((w) => (
                      <span key={w} className="sd-os-pill sd-os-pill--static">
                        {w}
                      </span>
                    ))}
                  </div>
                )}

                {active.layer_1.plain_answer && (
                  <div>
                    <p className="sd-os-eyebrow">Plain-language answer</p>
                    <p style={{ margin: "6px 0 0", fontSize: "16px" }}>
                      {active.layer_1.plain_answer}
                    </p>
                  </div>
                )}

                {active.layer_1.answer_changing_condition && (
                  <div
                    style={{
                      padding: "10px 14px",
                      borderRadius: "var(--radius)",
                      background: "var(--selected-fill)",
                      borderLeft: "3px solid var(--rust)",
                    }}
                  >
                    <strong>When the answer changes:</strong>{" "}
                    {active.layer_1.answer_changing_condition}
                  </div>
                )}

                <div>
                  <p className="sd-os-eyebrow" style={{ marginBottom: "10px" }}>
                    Deep Why-Ladder (5 questions down to {active.why_ladder.fundamental_limit.replace(/_/g, " ")})
                  </p>
                  <ol className="sd-os-ladder">
                    <li>
                      <span className="sd-os-ladder__rung">1 · What actually changed?</span>
                      <span>{active.why_ladder.what_changed || "—"}</span>
                    </li>
                    <li>
                      <span className="sd-os-ladder__rung">2 · Why does that help?</span>
                      <span>{active.why_ladder.why_it_helps || "—"}</span>
                    </li>
                    <li>
                      <span className="sd-os-ladder__rung">
                        3 · Why does that matter? ({active.why_ladder.fundamental_limit.replace(/_/g, " ")})
                      </span>
                      <span>{active.why_ladder.why_that_matters || "—"}</span>
                    </li>
                    <li>
                      <span className="sd-os-ladder__rung">4 · What simple picture shows it?</span>
                      <span>{active.why_ladder.simple_picture || "—"}</span>
                    </li>
                    <li>
                      <span className="sd-os-ladder__rung">5 · What test would prove this wrong?</span>
                      <span>{active.why_ladder.disproof_test || "—"}</span>
                    </li>
                  </ol>
                </div>
              </div>
            )}

            {layer === "l2" && (
              <div style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
                <div className="sd-os-lenses">
                  <div className="sd-os-lens-card">
                    <span className="sd-os-eyebrow">Familiar analogy</span>
                    <p style={{ margin: 0 }}>{active.layer_2.analogy || "—"}</p>
                  </div>
                  <div className="sd-os-lens-card sd-os-lens-card--gap">
                    <span className="sd-os-eyebrow">What the analogy does NOT preserve</span>
                    <p style={{ margin: 0 }}>{active.layer_2.analogy_breaks || "—"}</p>
                  </div>
                </div>

                <div className="sd-os-lens-card">
                  <span className="sd-os-eyebrow">Unfamiliar transfer puzzle</span>
                  <p style={{ margin: "4px 0" }}>
                    {active.layer_2.transfer_scenario || "No transfer scenario recorded."}
                  </p>
                  {active.layer_2.transfer_question && (
                    <p style={{ margin: "4px 0 0", fontStyle: "italic", fontWeight: 600 }}>
                      {active.layer_2.transfer_question}
                    </p>
                  )}
                  <div style={{ marginTop: "10px" }}>
                    <button
                      type="button"
                      className="sd-os-pill"
                      onClick={() => setShowRubric((v) => !v)}
                    >
                      {showRubric ? "Hide grading rubric" : "Reveal grading rubric"}
                    </button>
                  </div>
                  {showRubric && (
                    <div className="sd-os-rubric-grid" style={{ marginTop: "12px" }}>
                      <div className="sd-os-rubric-card sd-os-rubric-card--strong">
                        <strong>Strong</strong>
                        <p style={{ margin: "6px 0 0" }}>{active.layer_2.rubric.strong || "—"}</p>
                      </div>
                      <div className="sd-os-rubric-card sd-os-rubric-card--partial">
                        <strong>Partial</strong>
                        <p style={{ margin: "6px 0 0" }}>{active.layer_2.rubric.partial || "—"}</p>
                      </div>
                      <div className="sd-os-rubric-card sd-os-rubric-card--misconception">
                        <strong>Misconception</strong>
                        <p style={{ margin: "6px 0 0" }}>
                          {active.layer_2.rubric.misconception || "—"}
                        </p>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            )}

            {layer === "l3" && (
              <div style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
                <div>
                  <p className="sd-os-eyebrow">Anchored precise terms</p>
                  {active.layer_3.precise_terms.length > 0 ? (
                    <ul style={{ margin: "8px 0 0", paddingInlineStart: "20px" }}>
                      {active.layer_3.precise_terms.map((t) => (
                        <li key={t} style={{ marginBottom: "6px" }}>
                          {t}
                        </li>
                      ))}
                    </ul>
                  ) : (
                    <p className="sd-os-muted">No precise terms listed.</p>
                  )}
                </div>

                {active.layer_3.course_anchors.length > 0 && (
                  <div>
                    <p className="sd-os-eyebrow">Course anchors</p>
                    <div className="sd-os-filters" style={{ marginTop: "8px" }}>
                      {active.layer_3.course_anchors.map((a) => (
                        <span key={a} className="sd-os-code">
                          {a}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                <div className="sd-os-lens-card">
                  <span className="sd-os-eyebrow">Pinned source provenance &amp; review gate</span>
                  <div className="sd-os-metrics" style={{ marginTop: "6px" }}>
                    <div className="sd-os-metric">
                      <span className="sd-os-metric__k">Source path</span>
                      <span className="sd-os-metric__v" style={{ fontSize: "12px" }}>
                        {active.source_path || "—"}
                      </span>
                    </div>
                    <div className="sd-os-metric">
                      <span className="sd-os-metric__k">Source SHA-256</span>
                      <span className="sd-os-metric__v" style={{ fontSize: "12px" }}>
                        {active.source_sha256 ? `${active.source_sha256.slice(0, 16)}…` : "Unpinned"}
                      </span>
                    </div>
                    <div className="sd-os-metric">
                      <span className="sd-os-metric__k">Inspection scope</span>
                      <span className="sd-os-metric__v" style={{ fontSize: "12px" }}>
                        {active.inspection_scope}
                      </span>
                    </div>
                    <div className="sd-os-metric">
                      <span className="sd-os-metric__k">Review status</span>
                      <span className="sd-os-metric__v" style={{ fontSize: "12px" }}>
                        {active.review_status}
                      </span>
                    </div>
                  </div>
                  {active.layer_3.evidence_summary && (
                    <p className="sd-os-muted" style={{ margin: "8px 0 0", fontSize: "13px" }}>
                      {active.layer_3.evidence_summary}
                    </p>
                  )}
                </div>
              </div>
            )}

            {layer === "lenses" && active.three_lenses && (
              <div className="sd-os-lenses">
                <div className="sd-os-lens-card">
                  <span className="sd-os-eyebrow">1 · Academia signal</span>
                  <p style={{ margin: 0 }}>{active.three_lenses.academia_signal || "—"}</p>
                </div>
                <div className="sd-os-lens-card">
                  <span className="sd-os-eyebrow">2 · Industrial lab signal</span>
                  <p style={{ margin: 0 }}>{active.three_lenses.industrial_lab_signal || "—"}</p>
                </div>
                <div className="sd-os-lens-card">
                  <span className="sd-os-eyebrow">3 · Industry deployment signal</span>
                  <p style={{ margin: 0 }}>{active.three_lenses.industry_signal || "—"}</p>
                </div>
                <div className="sd-os-lens-card sd-os-lens-card--gap">
                  <span className="sd-os-eyebrow">4 · Gap diagnosis</span>
                  <p style={{ margin: 0 }}>{active.three_lenses.gap_diagnosis || "—"}</p>
                </div>
              </div>
            )}
          </article>
        )}
      </div>
    </div>
  );
}
