"use client";

import { useEffect, useMemo, useState } from "react";
import { Badge, BoundaryNote, OpeningBand, StatusTag } from "@mehtama1234/signal-desk-ui";
import { StateBanner } from "@mehtama1234/signal-desk-ui/finance";
import { ArchitectureDiagram, type ArchBlock, type ArchFlow, type TrustZone } from "@mehtama1234/signal-desk-ui/flow/Architecture";
import { DoesNotShowSlide, ExportChecklist, TitleSlide } from "@mehtama1234/signal-desk-ui/exports";
import { XrLimitBoard } from "@mehtama1234/signal-desk-ui/boards/XrLimit";
import { CnBeforeAfterBoard } from "@mehtama1234/signal-desk-ui/boards/CnBeforeAfter";
import constellationData from "../../data/course-constellation.json";
import { ROOFLINEOS_ORIGIN } from "../../components/CommandPalette";

interface CoursePacket {
  id: string;
  repo: string;
  repo_label: string;
  slug: string;
  title: string;
  fundamental_limit: string;
  review_status: string;
  claims_allowed: boolean;
  provenance: {
    source: string;
    sha256: string;
    inspection_scope: string;
  };
  why_ladder: {
    what_changed: string;
    why_it_helps: string;
    why_that_matters: string;
    simple_picture: string;
    disproof_test: string;
  };
  mml: {
    question_and_purpose: string;
    everyday_words: string[];
    layer_1_plain_answer: string;
    answer_changing_condition: string;
    familiar_situation: string;
    what_analogy_does_not_preserve: string;
    transfer_scenario: string;
    transfer_question: string;
    rubric: {
      strong: string;
      partial: string;
      misconception: string;
    };
    precise_terms: { term: string; plain_meaning: string }[];
  };
}

interface RepoSummary {
  name: string;
  label: string;
  packet_count: number;
  labs_count: number;
  has_static_site: boolean;
  limits: string[];
  claims_allowed_count: number;
}

const DATA = constellationData as {
  summary: {
    total_repos: number;
    repos_with_packets: number;
    total_packets: number;
    total_labs: number;
    limit_counts: Record<string, number>;
  };
  repos: RepoSummary[];
  packets: CoursePacket[];
};

const LIMIT_LABELS: Record<string, string> = {
  information: "Information",
  waiting_or_movement: "Waiting or Movement",
  feedback_or_delay: "Feedback or Delay",
  sample_support: "Sample Support",
  boundary_constraint: "Boundary Constraint",
  incentive_or_proxy_gap: "Incentive or Proxy Gap",
};

const PLATFORM_ARCH_BLOCKS: ArchBlock[] = [
  { id: "courses", name: "41 Course Repos", kind: "outside", does: "Primary lecture notes, papers, and source-pinned Why-Ladder briefs.", x: 40, y: 60 },
  { id: "atlas", name: "Frontier Signal Atlas", kind: "service", does: "3-Lens triangulation, Decision Desk, and AgentOS planning.", x: 300, y: 60 },
  { id: "roofline", name: "RooflineOS Compiler", kind: "service", does: "Compiles MissionSpec into hardware-bounded serving, quant, and edge plans.", x: 580, y: 60 },
  { id: "router", name: "ElasticServe Fleet", kind: "service", does: "Executes governed canary rollouts with automatic latency rollback.", x: 580, y: 240 },
  { id: "ledger", name: "SQLite Audit Ledger", kind: "store", does: "Append-only run history, metric diffs, and SHA-256 drift proposals.", x: 300, y: 240 },
  { id: "reviewer", name: "Independent Reviewer", kind: "role", does: "Completes Blinded Meaning Review before any claim is promoted.", x: 40, y: 240 },
];

const PLATFORM_ARCH_FLOWS: ArchFlow[] = [
  { from: "courses", to: "atlas", what: "SHA-256 pinned MML briefs" },
  { from: "atlas", to: "roofline", what: "?handoff_b64= MissionSpec" },
  { from: "roofline", to: "router", what: "Governed canary policy" },
  { from: "router", to: "ledger", what: "Kill-gate & rollback receipts" },
  { from: "ledger", to: "reviewer", what: "?drift_b64= draft proposal" },
  { from: "reviewer", to: "atlas", what: "Signed Meaning Review verdict" },
];

const PLATFORM_ARCH_ZONES: TrustZone[] = [
  { id: "z-ext", name: "External Sources", trust: "untrusted", blocks: ["courses"] },
  { id: "z-staff", name: "Draft & Rehearsal Control Plane", trust: "staff", blocks: ["atlas", "roofline", "router", "ledger"] },
  { id: "z-pub", name: "Human Meaning Review Gate", trust: "published", blocks: ["reviewer"] },
];

export default function CoursesClientPage() {
  const [selectedLimit, setSelectedLimit] = useState<string>("all");
  const [selectedRepo, setSelectedRepo] = useState<string>("all");
  const [search, setSearch] = useState<string>("");
  const [activeId, setActiveId] = useState<string>(DATA.packets[0]?.id ?? "");
  const [readerTab, setReaderTab] = useState<"layer1" | "layer2" | "layer3" | "ladder" | "deck">("layer1");
  const [showArch, setShowArch] = useState<boolean>(false);
  const [showReference, setShowReference] = useState<"none" | "limit" | "beforeAfter">("none");

  const [puzzleDraft, setPuzzleDraft] = useState<string>("");
  const [showRubric, setShowRubric] = useState<boolean>(false);

  const [pinnedIds, setPinnedIds] = useState<string[]>([]);
  const [notesById, setNotesById] = useState<Record<string, string>>({});
  const [exportAlt, setExportAlt] = useState<string>("Course concept summary figure with 6-limit provenance.");
  const [exportHand, setExportHand] = useState<[boolean, boolean, boolean]>([false, false, false]);
  const [exportReceipt, setExportReceipt] = useState<string>("");

  useEffect(() => {
    try {
      const savedPins = JSON.parse(localStorage.getItem("sd-study-queue") || "[]") as string[];
      if (Array.isArray(savedPins)) setPinnedIds(savedPins);
      const savedNotes = JSON.parse(localStorage.getItem("sd-study-notes") || "{}") as Record<string, string>;
      if (savedNotes && typeof savedNotes === "object") setNotesById(savedNotes);
    } catch {
      // ignore storage errors
    }
  }, []);

  const filteredPackets = useMemo(() => {
    const q = search.trim().toLowerCase();
    return DATA.packets.filter((p) => {
      if (selectedLimit !== "all" && p.fundamental_limit !== selectedLimit) return false;
      if (selectedRepo !== "all" && p.repo !== selectedRepo) return false;
      if (!q) return true;
      return (
        p.title.toLowerCase().includes(q) ||
        p.repo_label.toLowerCase().includes(q) ||
        p.mml.layer_1_plain_answer.toLowerCase().includes(q) ||
        p.why_ladder.what_changed.toLowerCase().includes(q)
      );
    });
  }, [selectedLimit, selectedRepo, search]);

  const activePacket = useMemo(
    () => DATA.packets.find((p) => p.id === activeId) || filteredPackets[0] || DATA.packets[0] || null,
    [activeId, filteredPackets],
  );

  const togglePin = (id: string) => {
    setPinnedIds((prev) => {
      const next = prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id];
      try {
        localStorage.setItem("sd-study-queue", JSON.stringify(next));
      } catch {
        // ignore
      }
      return next;
    });
  };

  const updateNote = (id: string, value: string) => {
    setNotesById((prev) => {
      const next = { ...prev, [id]: value };
      try {
        localStorage.setItem("sd-study-notes", JSON.stringify(next));
      } catch {
        // ignore
      }
      return next;
    });
  };

  const exportBriefJson = (pkt: CoursePacket) => {
    const blob = new Blob([JSON.stringify(pkt, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${pkt.repo}-${pkt.slug}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="courses-studio" data-testid="courses-constellation-page">
      <OpeningBand
        kicker="Signal-Desk Course & Project Constellation"
        title={
          <>
            {DATA.summary.total_repos} repositories, {DATA.summary.total_packets} Why-Ladder briefs,{" "}
            <em>six fundamental limits</em>
          </>
        }
        dek={`Explore every first-principles course writeup, Zero-GPU verification lab (${DATA.summary.total_labs} scripts), and cross-repo system architecture in one interactive reader powered by @mehtama1234/signal-desk-ui.`}
      />

      <div style={{ margin: "14px 0" }}>
        <BoundaryNote>
          Every brief below is indexed directly from its repository&apos;s source-pinned JSON packet. Draft items remain{" "}
          <code>claims_allowed: false</code> until independent human Meaning Review is recorded.
        </BoundaryNote>
      </div>

      {/* Goal A: 6-Fundamental-Limits Filter Bar & Repo Selector */}
      <section className="panel" aria-label="Filter course constellation" style={{ marginBottom: "16px" }}>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "8px", alignItems: "center", justifyContent: "space-between", marginBottom: "12px" }}>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "6px" }} role="group" aria-label="Filter by fundamental limit">
            <button
              type="button"
              className={`journey-step ${selectedLimit === "all" ? "active" : ""}`}
              data-testid="limit-filter-all"
              onClick={() => setSelectedLimit("all")}
            >
              All Limits ({DATA.summary.total_packets})
            </button>
            {Object.entries(LIMIT_LABELS).map(([key, label]) => (
              <button
                key={key}
                type="button"
                className={`journey-step ${selectedLimit === key ? "active" : ""}`}
                data-testid={`limit-filter-${key}`}
                onClick={() => setSelectedLimit(key)}
              >
                {label} ({DATA.summary.limit_counts[key] ?? 0})
              </button>
            ))}
          </div>
          <div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
            <button
              type="button"
              className="btn-inline"
              data-testid="btn-toggle-arch-canvas"
              onClick={() => setShowArch((v) => !v)}
            >
              {showArch ? "Hide System Architecture Canvas" : "Open System Architecture Canvas"}
            </button>
            <button
              type="button"
              className="btn-inline"
              data-testid="btn-toggle-xrlimit-board"
              onClick={() => setShowReference((prev) => (prev === "limit" ? "none" : "limit"))}
            >
              {showReference === "limit" ? "Hide Limit Map (XrLimit)" : "Cross-Repo Limit Map (XrLimit)"}
            </button>
            <button
              type="button"
              className="btn-inline"
              data-testid="btn-toggle-beforeafter-board"
              onClick={() => setShowReference((prev) => (prev === "beforeAfter" ? "none" : "beforeAfter"))}
            >
              {showReference === "beforeAfter" ? "Hide Before/After Board" : "Before/After Mechanism Board"}
            </button>
          </div>
        </div>

        <div style={{ display: "flex", flexWrap: "wrap", gap: "10px", alignItems: "center" }}>
          <input
            type="search"
            className="palette-input"
            data-testid="courses-search-input"
            style={{ maxWidth: "360px" }}
            placeholder="Search 277 briefs by concept, mechanism, or course…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <select
            aria-label="Filter by repository"
            data-testid="courses-repo-select"
            value={selectedRepo}
            onChange={(e) => setSelectedRepo(e.target.value)}
            className="palette-input"
            style={{ maxWidth: "320px" }}
          >
            <option value="all">All {DATA.summary.repos_with_packets} repositories with MML briefs</option>
            {DATA.repos
              .filter((r) => r.packet_count > 0)
              .map((r) => (
                <option key={r.name} value={r.name}>
                  {r.label} ({r.packet_count} briefs · {r.labs_count} labs)
                </option>
              ))}
          </select>
          <Badge kind="count" label={`${filteredPackets.length} matching briefs`}>
            {filteredPackets.length}
          </Badge>
          {pinnedIds.length > 0 && (
            <span className="palette-group" data-testid="study-queue-count">
              Study Queue: {pinnedIds.length} pinned
            </span>
          )}
        </div>
      </section>

      {/* Goal C: Interactive System Architecture Canvas & Reference Boards */}
      {showArch && (
        <section className="panel" data-testid="platform-architecture-canvas" style={{ marginBottom: "16px", overflowX: "auto" }}>
          <ArchitectureDiagram
            title="Research-to-Execution Constellation Architecture (41 Course Repos → Atlas → RooflineOS → Blinded Review)"
            system="Signal-Desk & RooflineOS Platform"
            blocks={PLATFORM_ARCH_BLOCKS}
            flows={PLATFORM_ARCH_FLOWS}
            zones={PLATFORM_ARCH_ZONES}
            example={false}
            height={420}
          />
        </section>
      )}

      {showReference === "limit" && (
        <section className="panel" data-testid="xrlimit-reference-board" style={{ marginBottom: "16px", overflowX: "auto" }}>
          <XrLimitBoard />
        </section>
      )}

      {showReference === "beforeAfter" && (
        <section className="panel" data-testid="beforeafter-reference-board" style={{ marginBottom: "16px", overflowX: "auto" }}>
          <CnBeforeAfterBoard />
        </section>
      )}

      {/* Goal B & D: Master-Detail Course List + Interactive 3-Layer MML / Why-Ladder / Deck Reader */}
      <div className="courses-split">
        <aside className="courses-list panel" aria-label="Matching course concepts">
          <div style={{ fontWeight: 700, marginBottom: "8px", fontSize: "13px" }}>
            Concepts ({filteredPackets.length})
          </div>
          <div className="courses-list-scroll">
            {filteredPackets.slice(0, 80).map((pkt) => {
              const isSelected = activePacket?.id === pkt.id;
              const isPinned = pinnedIds.includes(pkt.id);
              return (
                <button
                  key={pkt.id}
                  type="button"
                  data-testid={`course-packet-${pkt.slug}`}
                  className={`course-row ${isSelected ? "active" : ""}`}
                  onClick={() => {
                    setActiveId(pkt.id);
                    setShowRubric(false);
                    setPuzzleDraft("");
                    setExportReceipt("");
                  }}
                >
                  <div className="course-row-title">
                    {isPinned ? "★ " : ""}
                    {pkt.title}
                  </div>
                  <div className="course-row-meta">
                    <span>{pkt.repo_label}</span>
                    <span>·</span>
                    <span>{LIMIT_LABELS[pkt.fundamental_limit] || pkt.fundamental_limit}</span>
                  </div>
                </button>
              );
            })}
            {filteredPackets.length === 0 && (
              <p className="muted">No briefs match your current filter. Clear search or choose All Limits.</p>
            )}
          </div>
        </aside>

        <section className="courses-reader panel" data-testid="course-mml-reader" aria-label="Interactive course concept reader">
          {activePacket ? (
            <>
              <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "flex-start", gap: "10px", marginBottom: "12px" }}>
                <div>
                  <div className="eyebrow" style={{ color: "var(--teal)" }}>
                    {activePacket.repo_label} · {LIMIT_LABELS[activePacket.fundamental_limit] || activePacket.fundamental_limit}
                  </div>
                  <h2 style={{ margin: "4px 0 6px" }}>{activePacket.title}</h2>
                  <div style={{ display: "flex", flexWrap: "wrap", gap: "6px", alignItems: "center" }}>
                    <StatusTag kind={activePacket.claims_allowed ? "company" : "reading"}>
                      {activePacket.claims_allowed ? "claims_allowed: true" : "claims_allowed: false"}
                    </StatusTag>
                    <span className="palette-group">{activePacket.review_status}</span>
                    <span className="palette-group">{activePacket.provenance.inspection_scope}</span>
                  </div>
                </div>
                <div style={{ display: "flex", flexWrap: "wrap", gap: "6px" }}>
                  <button
                    type="button"
                    className="btn-inline"
                    data-testid="btn-pin-study-queue"
                    onClick={() => togglePin(activePacket.id)}
                  >
                    {pinnedIds.includes(activePacket.id) ? "★ Pinned in Study Queue" : "☆ Pin to Study Queue"}
                  </button>
                  <button
                    type="button"
                    className="btn-inline"
                    onClick={() => exportBriefJson(activePacket)}
                  >
                    Export JSON
                  </button>
                  <a
                    href={`${ROOFLINEOS_ORIGIN}/?tab=knowledge`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="journey-switch"
                  >
                    Open in RooflineOS ↗
                  </a>
                </div>
              </div>

              {/* Reader Layer Tabs */}
              <div style={{ display: "flex", flexWrap: "wrap", gap: "6px", marginBottom: "14px" }} role="tablist" aria-label="Reading layers">
                {(
                  [
                    ["layer1", "Layer 1 · Everyday Words"],
                    ["layer2", "Layer 2 · Analogy & Transfer Puzzle"],
                    ["layer3", "Layer 3 · Precise Terms & Provenance"],
                    ["ladder", "5-Rung Why-Ladder"],
                    ["deck", "Slide Deck & Export"],
                  ] as const
                ).map(([id, label]) => (
                  <button
                    key={id}
                    type="button"
                    role="tab"
                    aria-selected={readerTab === id}
                    data-testid={`reader-tab-${id}`}
                    className={`journey-step ${readerTab === id ? "active" : ""}`}
                    onClick={() => setReaderTab(id)}
                  >
                    {label}
                  </button>
                ))}
              </div>

              {readerTab === "layer1" && (
                <div data-testid="reader-panel-layer1">
                  <h3>Everyday Question</h3>
                  <p>{activePacket.mml.question_and_purpose || "Not recorded in source packet."}</p>
                  <div style={{ display: "flex", flexWrap: "wrap", gap: "6px", margin: "10px 0 14px" }}>
                    {activePacket.mml.everyday_words.map((w) => (
                      <span key={w} className="palette-group">
                        {w}
                      </span>
                    ))}
                  </div>
                  <h3>Plain-Language Answer</h3>
                  <p>{activePacket.mml.layer_1_plain_answer || "Not recorded in source packet."}</p>
                  {activePacket.mml.answer_changing_condition && (
                    <div style={{ marginTop: "12px" }}>
                      <BoundaryNote>
                        <strong>Answer-changing condition:</strong> {activePacket.mml.answer_changing_condition}
                      </BoundaryNote>
                    </div>
                  )}
                </div>
              )}

              {readerTab === "layer2" && (
                <div data-testid="reader-panel-layer2">
                  <h3>Familiar Everyday Picture</h3>
                  <p>{activePacket.mml.familiar_situation || activePacket.why_ladder.simple_picture || "Not recorded."}</p>
                  {activePacket.mml.what_analogy_does_not_preserve && (
                    <div style={{ margin: "12px 0" }}>
                      <BoundaryNote>
                        <strong>What the analogy does NOT preserve:</strong> {activePacket.mml.what_analogy_does_not_preserve}
                      </BoundaryNote>
                    </div>
                  )}
                  <h3>Transfer Puzzle (Self-Check)</h3>
                  <p>{activePacket.mml.transfer_scenario}</p>
                  {activePacket.mml.transfer_question && (
                    <p>
                      <strong>Question:</strong> {activePacket.mml.transfer_question}
                    </p>
                  )}
                  <textarea
                    rows={3}
                    className="palette-input"
                    style={{ width: "100%", marginTop: "6px" }}
                    placeholder="Write your own answer before checking the rubric…"
                    value={puzzleDraft}
                    onChange={(e) => setPuzzleDraft(e.target.value)}
                  />
                  <div style={{ marginTop: "8px" }}>
                    <button
                      type="button"
                      className="btn-inline"
                      data-testid="btn-reveal-rubric"
                      onClick={() => setShowRubric((v) => !v)}
                    >
                      {showRubric ? "Hide Grading Rubric" : "Reveal Strong / Partial / Misconception Rubric"}
                    </button>
                  </div>
                  {showRubric && (
                    <div className="drift-banner" data-testid="transfer-rubric-box" style={{ marginTop: "10px" }}>
                      <p><strong>Strong:</strong> {activePacket.mml.rubric.strong || "—"}</p>
                      <p><strong>Partial:</strong> {activePacket.mml.rubric.partial || "—"}</p>
                      <p><strong>Misconception:</strong> {activePacket.mml.rubric.misconception || "—"}</p>
                    </div>
                  )}
                </div>
              )}

              {readerTab === "layer3" && (
                <div data-testid="reader-panel-layer3">
                  <h3>Precise Terms Anchored to Plain Meanings</h3>
                  {activePacket.mml.precise_terms.length > 0 ? (
                    <dl className="terms-list">
                      {activePacket.mml.precise_terms.map((t) => (
                        <div key={t.term} style={{ marginBottom: "8px" }}>
                          <dt><code>{t.term}</code></dt>
                          <dd style={{ margin: "2px 0 0 0", color: "var(--muted)" }}>{t.plain_meaning}</dd>
                        </div>
                      ))}
                    </dl>
                  ) : (
                    <p className="muted">No formal terms listed in this packet.</p>
                  )}
                  <StateBanner
                    tone={activePacket.claims_allowed ? "calm" : "hold"}
                    label={activePacket.review_status}
                    meaning={activePacket.claims_allowed ? "claims_allowed: true" : "claims_allowed: false"}
                    head={`Pinned Source: ${activePacket.provenance.source}`}
                    line={`SHA-256: ${activePacket.provenance.sha256 || "not recorded"} · Scope: ${activePacket.provenance.inspection_scope}`}
                  />
                </div>
              )}

              {readerTab === "ladder" && (
                <div data-testid="reader-panel-ladder">
                  <ol className="ladder-list">
                    <li><strong>1. What Changed:</strong> {activePacket.why_ladder.what_changed}</li>
                    <li><strong>2. Why It Helps (Causal Mechanism):</strong> {activePacket.why_ladder.why_it_helps}</li>
                    <li>
                      <strong>3. Why That Matters ({LIMIT_LABELS[activePacket.fundamental_limit] || activePacket.fundamental_limit}):</strong>{" "}
                      {activePacket.why_ladder.why_that_matters}
                    </li>
                    <li><strong>4. Simple Physical Picture:</strong> {activePacket.why_ladder.simple_picture}</li>
                    <li><strong>5. Disproof Test:</strong> {activePacket.why_ladder.disproof_test}</li>
                  </ol>
                </div>
              )}

              {readerTab === "deck" && (
                <div data-testid="reader-panel-deck">
                  <div style={{ display: "grid", gap: "14px", marginBottom: "14px" }}>
                    <TitleSlide
                      alt={`Title slide for ${activePacket.title} from ${activePacket.repo_label}`}
                      area={`${activePacket.repo_label} · ${LIMIT_LABELS[activePacket.fundamental_limit] || activePacket.fundamental_limit}`}
                      title={activePacket.title}
                      subtitle={activePacket.mml.layer_1_plain_answer.slice(0, 180)}
                      footer={`Source SHA-256: ${(activePacket.provenance.sha256 || "unhashed").slice(0, 16)} · ${activePacket.review_status}`}
                    />
                    <DoesNotShowSlide
                      alt={`Limits and disproof test for ${activePacket.title}`}
                      heading="What this brief does not prove yet"
                      points={[
                        activePacket.mml.what_analogy_does_not_preserve || "Analogy boundaries must be verified against formal derivations.",
                        activePacket.why_ladder.disproof_test || "Requires running the explicit disproof test on target hardware.",
                      ]}
                      status={activePacket.claims_allowed ? "company" : "reading"}
                      note={`claims_allowed: ${String(activePacket.claims_allowed)} · ${activePacket.provenance.inspection_scope}`}
                    />
                  </div>
                  <ExportChecklist
                    alt={exportAlt}
                    onAltChange={setExportAlt}
                    hand={exportHand}
                    onHandChange={setExportHand}
                    onExport={(format, openChecks) => {
                      setExportReceipt(`Prepared ${format.toUpperCase()} study brief (${openChecks} open manual checks). Opening print dialog.`);
                      if (typeof window !== "undefined") window.print();
                    }}
                  />
                  {exportReceipt && (
                    <p role="status" style={{ marginTop: "8px", color: "var(--teal)" }}>
                      {exportReceipt}
                    </p>
                  )}
                </div>
              )}

              {/* Goal D: Personal Local Study Notes */}
              <div style={{ marginTop: "18px", paddingTop: "14px", borderTop: "1px solid var(--line)" }}>
                <label htmlFor="course-personal-note" style={{ display: "block", fontSize: "12px", fontWeight: 600, marginBottom: "6px" }}>
                  Personal Study Note (stored locally in your browser)
                </label>
                <textarea
                  id="course-personal-note"
                  rows={2}
                  className="palette-input"
                  style={{ width: "100%" }}
                  placeholder="Jot down questions, counterexamples, or links to follow up…"
                  value={notesById[activePacket.id] || ""}
                  onChange={(e) => updateNote(activePacket.id, e.target.value)}
                />
              </div>
            </>
          ) : (
            <p className="muted">Select a concept from the left column to open the interactive reader.</p>
          )}
        </section>
      </div>
    </div>
  );
}
