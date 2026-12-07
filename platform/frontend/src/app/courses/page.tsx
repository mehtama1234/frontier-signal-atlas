"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import {
  BookMarked,
  CheckCircle2,
  Copy,
  ExternalLink,
  FlaskConical,
  Headphones,
  Layers,
  Lock,
  ShieldAlert,
  Unlock,
} from "lucide-react";
import knowledgeData from "../../data/studio-knowledge.json";

type LayerTab = 1 | 2 | 3;
type MasteryGrade = "strong" | "partial" | "misconception";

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

const COURSES = knowledgeData.courses as unknown as CourseEntry[];
const STORAGE_KEY = "signal_desk_course_mastery_v1";
const ALL_LIMITS = [
  "information",
  "incentive_or_proxy_gap",
  "feedback_or_delay",
  "boundary_constraint",
  "sample_support",
  "waiting_or_movement",
] as const;

export default function CourseLibraryPage() {
  const [selectedRepo, setSelectedRepo] = useState<string>(COURSES[0]?.repo ?? "");
  const course = useMemo(
    () => COURSES.find((c) => c.repo === selectedRepo) ?? COURSES[0],
    [selectedRepo],
  );
  const [selectedSlug, setSelectedSlug] = useState<string>(COURSES[0]?.packets[0]?.slug ?? "");
  const [layer, setLayer] = useState<LayerTab>(1);
  const [rubricUnlocked, setRubricUnlocked] = useState(false);
  const [attempt, setAttempt] = useState("");
  const [copiedPrompt, setCopiedPrompt] = useState(false);
  const [mastery, setMastery] = useState<Record<string, MasteryGrade>>({});

  useEffect(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved) setMastery(JSON.parse(saved));
    } catch {
      // ignore storage errors
    }
  }, []);

  const packet = useMemo(
    () => course?.packets.find((p) => p.slug === selectedSlug) ?? course?.packets[0],
    [course, selectedSlug],
  );

  function selectCourse(repo: string) {
    setSelectedRepo(repo);
    const nextCourse = COURSES.find((c) => c.repo === repo);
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
    for (const c of COURSES) {
      for (const p of c.packets) {
        const bucket = counts[p.fundamental_limit];
        if (!bucket) continue;
        bucket.total += 1;
        const g = mastery[p.id];
        if (g) bucket[g] += 1;
      }
    }
    return counts;
  }, [mastery]);

  const currentPrompt = packet ? course?.podcast_prompts?.[packet.slug] : "";
  const matchingLab = packet
    ? course?.verified_labs?.find(
        (lb) => lb.lab_id.includes(packet.slug.replaceAll("-", "_")) || lb.fundamental_limit === packet.fundamental_limit,
      )
    : undefined;

  return (
    <div style={{ display: "grid", gap: "1.25rem" }}>
      <header className="panel" style={{ padding: "1.25rem 1.5rem" }}>
        <div style={{ display: "flex", alignItems: "center", gap: "0.5rem", opacity: 0.75, fontSize: "0.78rem", textTransform: "uppercase", letterSpacing: "0.08em" }}>
          <BookMarked size={15} />
          <span>Unified Editorial Course &amp; 3-Layer MML Reader</span>
        </div>
        <h1 style={{ margin: "0.35rem 0 0.45rem", fontSize: "1.6rem" }}>
          First-Principles Course Library ({knowledgeData.total_course_repos} Repos · {knowledgeData.total_harvested_packets} Packets)
        </h1>
        <p style={{ margin: 0, opacity: 0.85, maxWidth: "76ch", lineHeight: 1.5 }}>
          Read any course pillar through <strong>3-Layer Progressive Disclosure</strong> — Everyday Words first,
          Recall-First Analogy &amp; Transfer second, and 5-Rung Why-Ladder + Formal Math &amp; SHA-256 Evidence third.
        </p>

        <div style={{ marginTop: "1rem", display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))", gap: "0.5rem" }}>
          {ALL_LIMITS.map((lim) => {
            const b = heatmap[lim];
            const pct = b.total ? Math.round(((b.strong + b.partial * 0.5) / b.total) * 100) : 0;
            return (
              <div key={lim} style={{ padding: "0.55rem 0.7rem", borderRadius: "6px", border: "1px solid var(--border, #333)", fontSize: "0.76rem" }}>
                <div style={{ fontWeight: 600, textTransform: "capitalize" }}>{lim.replaceAll("_", " ")}</div>
                <div style={{ opacity: 0.75, marginTop: "2px" }}>
                  Mastery: <strong>{pct}%</strong> ({b.strong}S / {b.partial}P / {b.misconception}M of {b.total})
                </div>
              </div>
            );
          })}
        </div>
      </header>

      <section aria-label="Course selector" style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(210px, 1fr))", gap: "0.65rem" }}>
        {COURSES.map((c) => {
          const active = c.repo === course?.repo;
          return (
            <button
              key={c.repo}
              type="button"
              onClick={() => selectCourse(c.repo)}
              className="panel"
              style={{
                textAlign: "left",
                padding: "0.8rem 0.95rem",
                cursor: "pointer",
                borderWidth: active ? "2px" : "1px",
              }}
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

      {course && packet && (
        <section style={{ display: "grid", gridTemplateColumns: "minmax(230px, 280px) 1fr", gap: "1rem", alignItems: "start" }}>
          <aside className="panel" style={{ padding: "1rem", display: "grid", gap: "0.55rem" }}>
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
              <Link href="/playground" style={{ display: "inline-flex", alignItems: "center", gap: "0.35rem" }}>
                <FlaskConical size={13} /> Interactive Lab Playground →
              </Link>
            </div>
          </aside>

          <article className="panel" style={{ padding: "1.35rem 1.5rem", display: "grid", gap: "1rem" }}>
            <div style={{ display: "flex", flexWrap: "wrap", gap: "0.5rem", alignItems: "center", fontSize: "0.76rem" }}>
              <code>{packet.fundamental_limit}</code>
              <code>{packet.review_status}</code>
              <code>claims_allowed: {String(packet.claims_allowed)}</code>
              {packet.source_sha256 && <code style={{ marginLeft: "auto" }}>sha256:{packet.source_sha256.slice(0, 10)}</code>}
            </div>

            <h2 style={{ margin: 0, fontSize: "1.4rem", fontFamily: "Georgia, serif" }}>{packet.title}</h2>

            <div role="tablist" aria-label="3-Layer Progressive Disclosure" style={{ display: "flex", flexWrap: "wrap", gap: "0.45rem" }}>
              {([
                [1, "Layer 1 · Everyday Words"],
                [2, "Layer 2 · Analogy & Recall Transfer"],
                [3, "Layer 3 · Why-Ladder, Math & Evidence"],
              ] as const).map(([tabId, label]) => (
                <button
                  key={tabId}
                  type="button"
                  role="tab"
                  aria-selected={layer === tabId}
                  data-testid={`layer-tab-${tabId}`}
                  onClick={() => setLayer(tabId)}
                  style={{
                    padding: "0.45rem 0.85rem",
                    borderRadius: "6px",
                    border: layer === tabId ? "2px solid var(--accent, #a64b2a)" : "1px solid var(--border, #333)",
                    fontWeight: layer === tabId ? 700 : 400,
                    cursor: "pointer",
                    fontSize: "0.84rem",
                    display: "inline-flex",
                    alignItems: "center",
                    gap: "0.35rem",
                  }}
                >
                  <Layers size={14} /> {label}
                </button>
              ))}
            </div>

            {layer === 1 && (
              <div data-testid="layer-1-panel" style={{ display: "grid", gap: "0.85rem", fontFamily: "Georgia, serif", lineHeight: 1.65 }}>
                <div style={{ display: "flex", flexWrap: "wrap", gap: "0.4rem", fontFamily: "sans-serif" }}>
                  <span style={{ fontSize: "0.76rem", opacity: 0.7 }}>Declared everyday words:</span>
                  {packet.layer_1.everyday_words.map((w) => (
                    <code key={w}>{w}</code>
                  ))}
                </div>
                <p style={{ margin: 0 }}>
                  <strong>Everyday puzzle:</strong> {packet.layer_1.question_and_purpose}
                </p>
                <p style={{ margin: 0 }}>
                  <strong>Plain-language answer:</strong> {packet.layer_1.plain_answer}
                </p>
                {packet.layer_1.answer_changing_condition && (
                  <p style={{ margin: 0, padding: "0.7rem 0.9rem", borderRadius: "6px", borderLeft: "3px solid var(--accent, #a64b2a)", background: "rgba(166,75,42,0.08)" }}>
                    <strong>What flips the answer:</strong> {packet.layer_1.answer_changing_condition}
                  </p>
                )}
              </div>
            )}

            {layer === 2 && (
              <div data-testid="layer-2-panel" style={{ display: "grid", gap: "0.9rem", lineHeight: 1.6 }}>
                <p style={{ margin: 0 }}>
                  <strong>Familiar analogy:</strong> {packet.layer_2.analogy}
                </p>
                <p style={{ margin: 0, padding: "0.7rem 0.9rem", borderRadius: "6px", border: "1px solid rgba(180,120,20,0.4)", background: "rgba(180,120,20,0.08)" }}>
                  <ShieldAlert size={14} style={{ display: "inline", marginRight: "6px" }} />
                  <strong>What the analogy does not preserve:</strong> {packet.layer_2.what_analogy_does_not_preserve}
                </p>
                <div style={{ padding: "0.95rem 1.05rem", borderRadius: "8px", border: "1px solid var(--border, #333)", display: "grid", gap: "0.65rem" }}>
                  <strong>Recall-First Transfer Puzzle:</strong>
                  <p style={{ margin: 0 }}>{packet.layer_2.transfer_prompt}</p>
                  <textarea
                    value={attempt}
                    onChange={(e) => setAttempt(e.target.value)}
                    placeholder="Write your prediction in plain words before unlocking the grading rubric..."
                    style={{ width: "100%", minHeight: "72px", padding: "0.55rem", borderRadius: "6px" }}
                  />
                  <div>
                    <button
                      type="button"
                      data-testid="btn-unlock-rubric"
                      onClick={() => setRubricUnlocked(true)}
                      style={{ padding: "0.45rem 0.85rem", borderRadius: "6px", cursor: "pointer", display: "inline-flex", alignItems: "center", gap: "0.4rem", fontWeight: 600 }}
                    >
                      {rubricUnlocked ? <Unlock size={14} /> : <Lock size={14} />}
                      {rubricUnlocked ? "Rubric Unlocked" : "Reveal Grading Rubric"}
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
                          <button
                            key={g}
                            type="button"
                            data-testid={`grade-${g}`}
                            onClick={() => recordGrade(g)}
                            style={{
                              padding: "0.32rem 0.7rem",
                              borderRadius: "999px",
                              cursor: "pointer",
                              fontWeight: mastery[packet.id] === g ? 700 : 400,
                            }}
                          >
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
              <div data-testid="layer-3-panel" style={{ display: "grid", gap: "0.9rem", lineHeight: 1.6 }}>
                <ol style={{ margin: 0, paddingLeft: "1.25rem", display: "grid", gap: "0.45rem" }}>
                  <li><strong>What changed:</strong> {packet.layer_3.what_changed}</li>
                  <li><strong>Why it helps:</strong> {packet.layer_3.why_it_helps}</li>
                  <li><strong>Why that matters ({packet.fundamental_limit}):</strong> {packet.layer_3.why_that_matters}</li>
                  <li><strong>Simple picture:</strong> {packet.layer_3.simple_picture}</li>
                  <li><strong>Disproof test:</strong> {packet.layer_3.disproof_test}</li>
                </ol>
                {packet.layer_3.precise_terms.length > 0 && (
                  <div>
                    <h3 style={{ margin: "0 0 0.4rem", fontSize: "0.95rem" }}>Anchored Technical Terms</h3>
                    <ul style={{ margin: 0, paddingLeft: "1.2rem", display: "grid", gap: "0.3rem", fontSize: "0.88rem" }}>
                      {packet.layer_3.precise_terms.map((t) => (
                        <li key={t.term}>
                          <code>{t.term}</code> — <em>{t.plain_anchor}</em>: {t.role}
                        </li>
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

            {currentPrompt && (
              <div style={{ borderTop: "1px solid var(--border, #333)", paddingTop: "0.85rem", display: "grid", gap: "0.45rem" }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <span style={{ fontSize: "0.8rem", fontWeight: 600, display: "inline-flex", alignItems: "center", gap: "0.35rem" }}>
                    <Headphones size={14} /> NotebookLM Custom Podcast Host Prompt
                  </span>
                  <button
                    type="button"
                    onClick={() => {
                      navigator.clipboard?.writeText(currentPrompt);
                      setCopiedPrompt(true);
                    }}
                    style={{ fontSize: "0.76rem", padding: "0.25rem 0.6rem", borderRadius: "4px", cursor: "pointer", display: "inline-flex", alignItems: "center", gap: "0.3rem" }}
                  >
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
