"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import {
  BookMarked,
  CheckCircle2,
  Copy,
  Eye,
  ExternalLink,
  FileText,
  FlaskConical,
  Headphones,
  Layers,
  Lock,
  Search,
  ShieldAlert,
  Unlock,
} from "lucide-react";
import ConceptMechanismDiagram from "../../components/ConceptMechanismDiagram";
import { ConceptIllustration } from "../../components/ConceptIllustration";
import EditorialMarkdown from "../../components/EditorialMarkdown";

type LayerTab = 1 | 2 | 3 | 4;
type MasteryGrade = "strong" | "partial" | "misconception";
type ReaderTheme = "studio" | "cream";

interface Packet {
  id: string;
  slug: string;
  repo: string;
  rel_path: string;
  title: string;
  fundamental_limit: string;
  review_status: string;
  claims_allowed: boolean;
  source: string;
  source_sha256: string;
  deep_survey_md?: string;
  layer_1: {
    question_and_purpose: string;
    everyday_words: string[];
    plain_answer: string;
    answer_changing_condition: string;
  };
  layer_2: {
    analogy: string;
    what_analogy_does_not_preserve: string;
    transfer_prompt: string;
    rubric: { strong: string; partial: string; misconception: string };
  };
  layer_3: {
    what_changed: string;
    why_it_helps: string;
    why_that_matters: string;
    simple_picture: string;
    disproof_test: string;
    precise_terms: { term: string; plain_anchor: string; role: string }[];
  };
}

interface VerifiedLab {
  lab_id: string;
  topic: string;
  fundamental_limit: string;
  passed: boolean;
  takeaway: string;
}

interface CourseEntry {
  repo: string;
  title: string;
  subtitle: string;
  repo_url: string;
  total_harvested_packets: number;
  featured_count: number;
  limit_counts: Record<string, number>;
  drive_folder_url: string;
  podcast_prompts: Record<string, string>;
  verified_labs: VerifiedLab[];
  packets: Packet[];
}

interface CorpusHit {
  id: string;
  repo: string;
  title: string;
  fundamental_limit: string;
  packet_url: string;
}

interface StudioKnowledgeData {
  total_course_repos: number;
  total_harvested_packets: number;
  courses: CourseEntry[];
  corpus_index?: CorpusHit[];
}

const EMPTY_KNOWLEDGE: StudioKnowledgeData = {
  total_course_repos: 0,
  total_harvested_packets: 0,
  courses: [],
  corpus_index: [],
};

const STORAGE_KEY = "signal_desk_course_mastery_v1";
const ALL_LIMITS = [
  "information",
  "incentive_or_proxy_gap",
  "feedback_or_delay",
  "boundary_constraint",
  "sample_support",
  "waiting_or_movement",
] as const;

const LIMIT_TO_PLAYGROUND: Record<string, string> = {
  incentive_or_proxy_gap: "auction",
  feedback_or_delay: "cartel",
  waiting_or_movement: "attention-io",
  boundary_constraint: "kuramoto",
  sample_support: "mpc",
  information: "search-proxy",
};

export default function CourseLibraryPage() {
  const [knowledgeData, setKnowledgeData] = useState<StudioKnowledgeData>(EMPTY_KNOWLEDGE);
  const [loadingData, setLoadingData] = useState<boolean>(true);
  const [selectedRepo, setSelectedRepo] = useState<string>("");
  const courses = useMemo(() => knowledgeData.courses, [knowledgeData]);
  const corpus = useMemo(() => knowledgeData.corpus_index ?? [], [knowledgeData]);
  const course = useMemo(
    () => courses.find((c) => c.repo === selectedRepo) ?? courses[0],
    [courses, selectedRepo],
  );
  const [selectedSlug, setSelectedSlug] = useState<string>("");
  const [layer, setLayer] = useState<LayerTab>(1);
  const [readerTheme, setReaderTheme] = useState<ReaderTheme>("studio");
  const [focusMode, setFocusMode] = useState(false);
  const [rubricUnlocked, setRubricUnlocked] = useState(false);
  const [attempt, setAttempt] = useState("");
  const [copiedPrompt, setCopiedPrompt] = useState(false);
  const [corpusQuery, setCorpusQuery] = useState("");
  const [mastery, setMastery] = useState<Record<string, MasteryGrade>>({});

  useEffect(() => {
    let cancelled = false;
    import("../../data/studio-knowledge.json")
      .then((mod) => {
        if (cancelled) return;
        const loaded = (mod.default ?? mod) as unknown as StudioKnowledgeData;
        setKnowledgeData(loaded);
        setSelectedRepo((prev) => prev || loaded.courses[0]?.repo || "");
        setSelectedSlug((prev) => prev || loaded.courses[0]?.packets[0]?.slug || "");
        setLoadingData(false);
      })
      .catch(() => {
        if (!cancelled) setLoadingData(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved) setMastery(JSON.parse(saved));
    } catch {
      // ignore
    }
  }, []);

  const packet = useMemo(
    () => course?.packets.find((p) => p.slug === selectedSlug) ?? course?.packets[0],
    [course, selectedSlug],
  );

  // Keyboard shortcuts: 1/2/3/4 switch layers, Space reveals rubric, J/K navigates pillars
  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      const tag = (e.target as HTMLElement | null)?.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || e.metaKey || e.ctrlKey) return;
      if (e.key === "1") setLayer(1);
      else if (e.key === "2") setLayer(2);
      else if (e.key === "3") setLayer(3);
      else if (e.key === "4" && packet?.deep_survey_md) setLayer(4);
      else if (e.key === " " && layer === 2) {
        e.preventDefault();
        setRubricUnlocked(true);
      } else if ((e.key === "j" || e.key === "k") && course?.packets.length) {
        const idx = course.packets.findIndex((p) => p.slug === packet?.slug);
        if (idx >= 0) {
          const next = e.key === "j" ? (idx + 1) % course.packets.length : (idx - 1 + course.packets.length) % course.packets.length;
          setSelectedSlug(course.packets[next].slug);
          setLayer(1);
          setRubricUnlocked(false);
          setAttempt("");
        }
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [course, packet, layer]);

  function selectCourse(repo: string) {
    setSelectedRepo(repo);
    const nextCourse = courses.find((c) => c.repo === repo);
    setSelectedSlug(nextCourse?.packets[0]?.slug ?? "");
    setLayer(1);
    setRubricUnlocked(false);
    setAttempt("");
    setCopiedPrompt(false);
  }

  function selectPacket(slug: string) {
    setSelectedSlug(slug);
    setLayer(1);
    setRubricUnlocked(false);
    setAttempt("");
    setCopiedPrompt(false);
  }

  function recordGrade(grade: MasteryGrade) {
    if (!packet) return;
    const updated = { ...mastery, [packet.id]: grade };
    setMastery(updated);
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(updated));
    } catch {
      // ignore
    }
  }

  const heatmap = useMemo(() => {
    const counts: Record<string, { total: number; strong: number; partial: number; misconception: number }> = {};
    for (const lim of ALL_LIMITS) counts[lim] = { total: 0, strong: 0, partial: 0, misconception: 0 };
    for (const c of courses) {
      for (const p of c.packets) {
        const bucket = counts[p.fundamental_limit];
        if (!bucket) continue;
        bucket.total += 1;
        const g = mastery[p.id];
        if (g) bucket[g] += 1;
      }
    }
    return counts;
  }, [courses, mastery]);

  const corpusMatches = useMemo(() => {
    const q = corpusQuery.trim().toLowerCase();
    if (!q) return [];
    return corpus.filter(
      (item) =>
        item.title.toLowerCase().includes(q) ||
        item.repo.toLowerCase().includes(q) ||
        item.fundamental_limit.toLowerCase().includes(q),
    ).slice(0, 12);
  }, [corpus, corpusQuery]);

  const currentPrompt = packet ? course?.podcast_prompts?.[packet.slug] : "";
  const matchingLab = packet
    ? course?.verified_labs?.find(
        (lb) => lb.lab_id.includes(packet.slug.replaceAll("-", "_")) || lb.fundamental_limit === packet.fundamental_limit,
      )
    : undefined;
  const playgroundLab = packet ? LIMIT_TO_PLAYGROUND[packet.fundamental_limit] || "search-proxy" : "search-proxy";

  const readerCardStyle =
    readerTheme === "cream"
      ? { background: "#faf6f0", color: "#261e1a", border: "1px solid #ddd2c3" }
      : {};

  return (
    <div style={{ display: "grid", gap: "1.25rem" }}>
      <header className="panel" style={{ padding: "1.25rem 1.5rem" }}>
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: "0.5rem" }}>
          <div style={{ display: "flex", alignItems: "center", gap: "0.5rem", opacity: 0.75, fontSize: "0.78rem", textTransform: "uppercase", letterSpacing: "0.08em" }}>
            <BookMarked size={15} />
            <span>Plain-Language First-Principles Course Reader · Zero Background Needed</span>
          </div>
          <div style={{ display: "flex", gap: "0.4rem", flexWrap: "wrap", fontSize: "0.76rem" }}>
            <button
              type="button"
              data-testid="toggle-editorial-theme"
              onClick={() => setReaderTheme((t) => (t === "studio" ? "cream" : "studio"))}
              style={{ padding: "0.3rem 0.65rem", borderRadius: "6px", cursor: "pointer" }}
            >
              Reader: {readerTheme === "cream" ? "Editorial Cream" : "Studio Default"}
            </button>
            <button
              type="button"
              data-testid="toggle-focus-mode"
              onClick={() => setFocusMode((f) => !f)}
              style={{ padding: "0.3rem 0.65rem", borderRadius: "6px", cursor: "pointer" }}
            >
              {focusMode ? "Exit Focus Mode" : "Focus Mode"}
            </button>
          </div>
        </div>
        <h1 style={{ margin: "0.35rem 0 0.45rem", fontSize: "1.6rem" }}>
          {loadingData
            ? "Loading First-Principles Course Library…"
            : `First-Principles Course Library (${knowledgeData.total_course_repos} Courses · ${corpus.length || knowledgeData.total_harvested_packets} Lessons)`}
        </h1>
        <p style={{ margin: 0, opacity: 0.85, maxWidth: "78ch", lineHeight: 1.5 }}>
          Direct cause-and-effect explanations in everyday words — no clichés, no jargon, no analogies. Keys: <code>1/2/3/4</code> switch views · <code>Space</code> reveals grading guide · <code>J/K</code> next/prev lesson.
        </p>
        <div style={{ marginTop: "0.65rem", display: "flex", flexWrap: "wrap", gap: "0.5rem", fontSize: "0.78rem" }}>
          <Link href="/landscape" style={{ padding: "0.22rem 0.6rem", borderRadius: "999px", border: "1px solid var(--border, #333)", textDecoration: "none" }}>
            Full Topic Map (Core Topics · 95 Subtopics) ↗
          </Link>
          <Link href="/studio" style={{ padding: "0.22rem 0.6rem", borderRadius: "999px", border: "1px solid var(--border, #333)", textDecoration: "none" }}>
            Fleet Studio (/studio) ↗
          </Link>
          <Link href="/visionary" style={{ padding: "0.22rem 0.6rem", borderRadius: "999px", border: "1px solid var(--border, #333)", textDecoration: "none" }}>
            Platform Visionary ↗
          </Link>
          <Link href="/constellation" style={{ padding: "0.22rem 0.6rem", borderRadius: "999px", border: "1px solid var(--border, #333)", textDecoration: "none" }}>
            Bézier Constellation ↗
          </Link>
          <Link href="/playground" style={{ padding: "0.22rem 0.6rem", borderRadius: "999px", border: "1px solid var(--border, #333)", textDecoration: "none" }}>
            6 SVG Simulators ↗
          </Link>
          <Link href="/blind" style={{ padding: "0.22rem 0.6rem", borderRadius: "999px", border: "1px solid var(--border, #333)", textDecoration: "none" }}>
            Human Meaning Review (/blind) ↗
          </Link>
        </div>

        <div style={{ marginTop: "0.9rem", display: "grid", gap: "0.45rem" }}>
          <div style={{ display: "flex", alignItems: "center", gap: "0.45rem" }}>
            <Search size={15} />
            <input
              type="search"
              data-testid="corpus-search-input"
              value={corpusQuery}
              onChange={(e) => setCorpusQuery(e.target.value)}
              placeholder={
                loadingData
                  ? "Loading course corpus index…"
                  : `Search all ${corpus.length} harvested packets across ${knowledgeData.total_course_repos} course repos (e.g. minimax, bellman, kuramoto, mpc)...`
              }
              style={{ width: "100%", padding: "0.45rem 0.7rem", borderRadius: "6px" }}
            />
          </div>
          {corpusMatches.length > 0 && (
            <div data-testid="corpus-search-results" style={{ padding: "0.65rem 0.85rem", borderRadius: "6px", border: "1px solid var(--border, #333)", display: "grid", gap: "0.35rem", fontSize: "0.82rem" }}>
              <div style={{ opacity: 0.72 }}>Top {corpusMatches.length} matches across full {corpus.length}-packet corpus:</div>
              {corpusMatches.map((m) => (
                <a key={m.id} href={m.packet_url} target="_blank" rel="noopener noreferrer" style={{ display: "flex", flexWrap: "wrap", gap: "0.45rem", alignItems: "center" }}>
                  <strong>{m.title}</strong>
                  <code>{m.repo}</code>
                  <code>{m.fundamental_limit}</code>
                  <ExternalLink size={12} />
                </a>
              ))}
            </div>
          )}
        </div>

        <div style={{ marginTop: "0.9rem", display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(145px, 1fr))", gap: "0.5rem" }}>
          {ALL_LIMITS.map((lim) => {
            const b = heatmap[lim];
            const pct = b.total ? Math.round(((b.strong + b.partial * 0.5) / b.total) * 100) : 0;
            return (
              <div key={lim} style={{ padding: "0.5rem 0.65rem", borderRadius: "6px", border: "1px solid var(--border, #333)", fontSize: "0.75rem" }}>
                <div style={{ fontWeight: 600, textTransform: "capitalize" }}>{lim.replaceAll("_", " ")}</div>
                <div style={{ opacity: 0.75, marginTop: "2px" }}>
                  Mastery: <strong>{pct}%</strong> ({b.strong}S/{b.partial}P/{b.misconception}M of {b.total})
                </div>
              </div>
            );
          })}
        </div>
      </header>

      {loadingData && (
        <section className="panel" data-testid="courses-loading" style={{ padding: "1.25rem 1.5rem", opacity: 0.8 }}>
          Loading course repositories and 3-layer MML packets…
        </section>
      )}

      {!focusMode && !loadingData && (
        <section aria-label="Course selector" style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(210px, 1fr))", gap: "0.65rem" }}>
          {courses.map((c) => {
            const active = c.repo === course?.repo;
            return (
              <button
                key={c.repo}
                type="button"
                onClick={() => selectCourse(c.repo)}
                className="panel"
                style={{ textAlign: "left", padding: "0.8rem 0.95rem", cursor: "pointer", borderWidth: active ? "2px" : "1px" }}
              >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", gap: "0.4rem" }}>
                  <strong style={{ fontSize: "0.92rem" }}>{c.title}</strong>
                  <span style={{ fontSize: "0.74rem", opacity: 0.7 }}>{c.featured_count} pillars</span>
                </div>
                <div style={{ fontSize: "0.78rem", opacity: 0.78, marginTop: "0.2rem" }}>{c.subtitle}</div>
              </button>
            );
          })}
        </section>
      )}

      {course && packet && (
        <section style={{ display: "grid", gridTemplateColumns: focusMode ? "1fr" : "repeat(auto-fit, minmax(250px, 1fr))", gap: "1rem", alignItems: "start" }}>
          {!focusMode && (
            <aside className="panel" style={{ padding: "1rem", display: "grid", gap: "0.55rem", maxWidth: "320px", width: "100%" }}>
              <div style={{ fontSize: "0.74rem", textTransform: "uppercase", letterSpacing: "0.08em", opacity: 0.7 }}>
                {course.title} · Pillars
              </div>
              {course.packets.map((p) => {
                const active = p.slug === packet.slug;
                const grade = mastery[p.id];
                return (
                  <button
                    key={p.slug}
                    type="button"
                    onClick={() => selectPacket(p.slug)}
                    style={{
                      textAlign: "left",
                      padding: "0.6rem 0.7rem",
                      borderRadius: "6px",
                      border: active ? "2px solid var(--accent, #a64b2a)" : "1px solid var(--border, #333)",
                      background: "transparent",
                      color: "inherit",
                      cursor: "pointer",
                      fontSize: "0.84rem",
                    }}
                  >
                    <div style={{ fontWeight: active ? 700 : 500 }}>{p.title}</div>
                    <div style={{ fontSize: "0.72rem", opacity: 0.72, marginTop: "2px", display: "flex", justifyContent: "space-between" }}>
                      <span>{p.fundamental_limit.replaceAll("_", " ")}</span>
                      {grade && <code>{grade}</code>}
                    </div>
                  </button>
                );
              })}
              <div style={{ borderTop: "1px solid var(--border, #333)", paddingTop: "0.65rem", marginTop: "0.25rem", display: "grid", gap: "0.4rem", fontSize: "0.8rem" }}>
                <a href={course.repo_url} target="_blank" rel="noopener noreferrer" style={{ display: "inline-flex", alignItems: "center", gap: "0.35rem" }}>
                  Open GitHub Repo <ExternalLink size={13} />
                </a>
                {course.drive_folder_url && (
                  <a href={course.drive_folder_url} target="_blank" rel="noopener noreferrer" style={{ display: "inline-flex", alignItems: "center", gap: "0.35rem" }}>
                    <Headphones size={13} /> NotebookLM Drive Folder <ExternalLink size={13} />
                  </a>
                )}
              </div>
            </aside>
          )}

          <article className="panel" data-testid="course-reader-article" style={{ padding: "1.35rem 1.5rem", display: "grid", gap: "1rem", gridColumn: focusMode ? "span 1" : "span 2", minWidth: 0, ...readerCardStyle }}>
            <div style={{ display: "flex", flexWrap: "wrap", gap: "0.5rem", alignItems: "center", fontSize: "0.76rem" }}>
              <code>{packet.fundamental_limit}</code>
              <code>{packet.review_status}</code>
              <code>claims_allowed: {String(packet.claims_allowed)}</code>
              {packet.source_sha256 && <code style={{ marginLeft: "auto" }}>sha256:{packet.source_sha256.slice(0, 10)}</code>}
            </div>

            <h2 style={{ margin: 0, fontSize: "1.42rem", fontFamily: "Georgia, serif" }}>{packet.title}</h2>

            <div style={{ display: "flex", flexWrap: "wrap", gap: "0.55rem", fontSize: "0.8rem" }}>
              <Link href={`/playground?lab=${playgroundLab}&preset=break`} style={{ display: "inline-flex", alignItems: "center", gap: "0.3rem", fontWeight: 600 }}>
                <FlaskConical size={13} /> Test in Playground (Break Theorem) →
              </Link>
              <Link href="/blind" style={{ display: "inline-flex", alignItems: "center", gap: "0.3rem" }}>
                <Eye size={13} /> Send to Blinded Review →
              </Link>
            </div>

            <ConceptIllustration
              title={packet.title}
              limit={packet.fundamental_limit}
              simplePicture={packet.layer_3.simple_picture}
              whatChanged={packet.layer_3.what_changed}
            />

            <div role="tablist" aria-label="Progressive First-Principles Views" style={{ display: "flex", flexWrap: "wrap", gap: "0.45rem" }}>
              {([
                [1, "1 · Plain Principle"],
                [2, "2 · Limits & Real-World Test"],
                [3, "3 · Deep Why-Ladder"],
                ...(packet.deep_survey_md ? ([[4, "4 · Full Writeup"]] as const) : []),
              ] as const).map(([tabId, label]) => (
                <button
                  key={tabId}
                  type="button"
                  role="tab"
                  aria-selected={layer === tabId}
                  data-testid={`layer-tab-${tabId}`}
                  onClick={() => setLayer(tabId as LayerTab)}
                  style={{
                    padding: "0.45rem 0.85rem",
                    borderRadius: "6px",
                    border: layer === tabId ? "2px solid var(--accent, #a64b2a)" : "1px solid var(--border, #333)",
                    fontWeight: layer === tabId ? 700 : 400,
                    cursor: "pointer",
                    fontSize: "0.83rem",
                    display: "inline-flex",
                    alignItems: "center",
                    gap: "0.35rem",
                  }}
                >
                  {tabId === 4 ? <FileText size={14} /> : <Layers size={14} />} {label}
                </button>
              ))}
            </div>

            {layer === 1 && (
              <div data-testid="layer-1-panel" style={{ display: "grid", gap: "0.95rem", fontFamily: "Georgia, serif", lineHeight: 1.7 }}>
                <div style={{ display: "flex", flexWrap: "wrap", gap: "0.4rem", fontFamily: "sans-serif" }}>
                  <span style={{ fontSize: "0.76rem", opacity: 0.7 }}>Everyday words used here:</span>
                  {packet.layer_1.everyday_words.map((w) => <code key={w}>{w}</code>)}
                </div>
                <ConceptMechanismDiagram
                  limit={packet.fundamental_limit}
                  title={packet.title}
                  everydayWords={packet.layer_1.everyday_words}
                  flipCondition={packet.layer_1.answer_changing_condition || packet.layer_3.disproof_test}
                  editorialCream={readerTheme === "cream"}
                />
                <p style={{ margin: 0, fontSize: "1.02rem" }}><strong>The question:</strong> {packet.layer_1.question_and_purpose}</p>
                <p style={{ margin: 0, fontSize: "1.02rem" }}><strong>Direct answer (plain words):</strong> {packet.layer_1.plain_answer}</p>
                {packet.layer_1.answer_changing_condition && (
                  <p style={{ margin: 0, padding: "0.75rem 0.95rem", borderRadius: "6px", borderLeft: "3px solid var(--accent, #a64b2a)", background: "rgba(166,75,42,0.08)" }}>
                    <strong>What flips the answer:</strong> {packet.layer_1.answer_changing_condition}
                  </p>
                )}
              </div>
            )}

            {layer === 2 && (
              <div data-testid="layer-2-panel" style={{ display: "grid", gap: "0.9rem", lineHeight: 1.65 }}>
                <p style={{ margin: 0, padding: "0.75rem 0.95rem", borderRadius: "6px", border: "1px solid rgba(180,120,20,0.4)", background: "rgba(180,120,20,0.08)" }}>
                  <ShieldAlert size={14} style={{ display: "inline", marginRight: "6px" }} />
                  <strong>Where simple shortcuts fail (no analogies — exact boundary):</strong> {packet.layer_2.what_analogy_does_not_preserve}
                </p>
                <div style={{ padding: "0.95rem 1.05rem", borderRadius: "8px", border: "1px solid var(--border, #333)", display: "grid", gap: "0.65rem" }}>
                  <strong>Test Your Understanding on a New Situation:</strong>
                  <p style={{ margin: 0 }}>{packet.layer_2.transfer_prompt}</p>
                  <textarea value={attempt} onChange={(e) => setAttempt(e.target.value)} placeholder="Write your prediction in plain everyday words before revealing the grading guide..." style={{ width: "100%", minHeight: "72px", padding: "0.55rem", borderRadius: "6px" }} />
                  <div>
                    <button type="button" data-testid="btn-unlock-rubric" onClick={() => setRubricUnlocked(true)} style={{ padding: "0.45rem 0.85rem", borderRadius: "6px", cursor: "pointer", display: "inline-flex", alignItems: "center", gap: "0.4rem", fontWeight: 600 }}>
                      {rubricUnlocked ? <Unlock size={14} /> : <Lock size={14} />}
                      {rubricUnlocked ? "Grading Guide Revealed" : "Reveal Grading Guide (Space)"}
                    </button>
                  </div>
                  {rubricUnlocked && (
                    <div data-testid="transfer-rubric" style={{ display: "grid", gap: "0.55rem", paddingTop: "0.4rem", borderTop: "1px solid var(--border, #333)" }}>
                      <p style={{ margin: 0 }}><strong>Strong:</strong> {packet.layer_2.rubric.strong}</p>
                      <p style={{ margin: 0 }}><strong>Partial:</strong> {packet.layer_2.rubric.partial}</p>
                      <p style={{ margin: 0 }}><strong>Misconception:</strong> {packet.layer_2.rubric.misconception}</p>
                      <div style={{ display: "flex", flexWrap: "wrap", gap: "0.45rem", marginTop: "0.35rem" }}>
                        <span style={{ fontSize: "0.8rem", opacity: 0.75, alignSelf: "center" }}>Self-grade recall:</span>
                        {(["strong", "partial", "misconception"] as MasteryGrade[]).map((g) => (
                          <button key={g} type="button" data-testid={`grade-${g}`} onClick={() => recordGrade(g)} style={{ padding: "0.32rem 0.7rem", borderRadius: "999px", cursor: "pointer", fontWeight: mastery[packet.id] === g ? 700 : 400 }}>
                            {g} ({g === "strong" ? "+45d" : g === "partial" ? "+14d" : "+3d"})
                          </button>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            )}

            {layer === 3 && (
              <div data-testid="layer-3-panel" style={{ display: "grid", gap: "1rem", lineHeight: 1.65 }}>
                <div className="sd-why-ladder" data-testid="deep-why-ladder">
                  {[
                    { n: 1, q: "What actually changed?", body: packet.layer_3.what_changed },
                    { n: 2, q: "Why does that cause a real difference? (No vague words)", body: packet.layer_3.why_it_helps },
                    { n: 3, q: `Why does that matter at the ${packet.fundamental_limit.replaceAll("_", " ")} limit?`, body: packet.layer_3.why_that_matters },
                    { n: 4, q: "What everyday picture makes it obvious?", body: packet.layer_3.simple_picture },
                    { n: 5, q: "What concrete test would prove this explanation wrong?", body: packet.layer_3.disproof_test },
                  ].map((r) => (
                    <div key={r.n} className="sd-why-rung">
                      <div className="sd-why-num">{r.n}</div>
                      <div>
                        <div className="sd-why-q">{r.q}</div>
                        <p className="sd-why-body">{r.body}</p>
                      </div>
                    </div>
                  ))}
                </div>
                {packet.layer_3.precise_terms.length > 0 && (
                  <div>
                    <h3 style={{ margin: "0 0 0.4rem", fontSize: "0.95rem" }}>Anchored Technical Terms (Plain Meaning First)</h3>
                    <ul style={{ margin: 0, paddingLeft: "1.2rem", display: "grid", gap: "0.35rem", fontSize: "0.9rem" }}>
                      {packet.layer_3.precise_terms.map((t) => (
                        <li key={t.term}><code>{t.term}</code> — <em>{t.plain_anchor}</em>: {t.role}</li>
                      ))}
                    </ul>
                  </div>
                )}
                {matchingLab && (
                  <div style={{ padding: "0.75rem 0.9rem", borderRadius: "6px", border: "1px solid var(--border, #333)", fontSize: "0.86rem" }}>
                    <CheckCircle2 size={15} style={{ display: "inline", marginRight: "6px" }} />
                    <strong>Verified Zero-GPU Lab (<code>{matchingLab.lab_id}</code> · {matchingLab.passed ? "PASS" : "FAIL"}):</strong>{" "}
                    {matchingLab.takeaway}
                  </div>
                )}
                <div style={{ fontSize: "0.8rem", opacity: 0.78 }}>
                  Pinned source: <code>{packet.repo}/{packet.source || packet.rel_path}</code>
                </div>
              </div>
            )}

            {layer === 4 && packet.deep_survey_md && (
              <div data-testid="layer-4-panel" style={{ display: "grid", gap: "0.75rem" }}>
                <div style={{ fontSize: "0.78rem", opacity: 0.75 }}>Evidence-pinned Deep Survey ({packet.repo}/research/deep-surveys/{packet.slug}.md)</div>
                <div className="sd-editorial-box">
                  <EditorialMarkdown markdown={packet.deep_survey_md} />
                </div>
              </div>
            )}

            {currentPrompt && (
              <div style={{ borderTop: "1px solid var(--border, #333)", paddingTop: "0.85rem", display: "grid", gap: "0.45rem" }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <span style={{ fontSize: "0.8rem", fontWeight: 600, display: "inline-flex", alignItems: "center", gap: "0.35rem" }}>
                    <Headphones size={14} /> NotebookLM Custom Podcast Host Prompt
                  </span>
                  <button type="button" onClick={() => { navigator.clipboard?.writeText(currentPrompt); setCopiedPrompt(true); }} style={{ fontSize: "0.76rem", padding: "0.25rem 0.6rem", borderRadius: "4px", cursor: "pointer", display: "inline-flex", alignItems: "center", gap: "0.3rem" }}>
                    <Copy size={12} /> {copiedPrompt ? "Copied" : "Copy prompt"}
                  </button>
                </div>
                <pre style={{ margin: 0, whiteSpace: "pre-wrap", fontSize: "0.78rem", padding: "0.65rem", borderRadius: "6px", opacity: 0.88 }}>
                  {currentPrompt}
                </pre>
              </div>
            )}
          </article>
        </section>
      )}
    </div>
  );
}
