"use client";

import { useEffect, useMemo, useState } from "react";
import {
  GraduationCap,
  Search,
  ExternalLink,
  CheckCircle2,
  Circle,
  Headphones,
  Copy,
  Check,
  BookOpen,
} from "lucide-react";
import academyData from "../../data/course-academy.json";

interface RepoInfo {
  repo: string;
  repo_url: string;
  packets_harvested: number;
}

interface CoursePacket {
  repo: string;
  title: string;
  fundamental_limit: string;
  question: string;
  packet_url: string;
}

interface PodcastKit {
  slug: string;
  title: string;
  fundamental_limit: string;
  prompt: string;
  writeup_md: string;
}

const REPOS = academyData.repos as RepoInfo[];
const ENTRIES = academyData.entries as CoursePacket[];
const PODCASTS = (academyData.podcasts ?? []) as PodcastKit[];

const LIMIT_LABELS: Record<string, string> = {
  all: "All Limits",
  information: "Information",
  waiting_or_movement: "Waiting / Movement",
  feedback_or_delay: "Feedback / Delay",
  sample_support: "Sample Support",
  boundary_constraint: "Boundary Constraint",
  incentive_or_proxy_gap: "Incentive / Proxy Gap",
};

const MASTERY_KEY = "signal_desk_course_mastery_v1";

export default function CourseAcademyPage() {
  const [tab, setTab] = useState<"packets" | "podcasts">("packets");
  const [limitFilter, setLimitFilter] = useState<string>("all");
  const [repoFilter, setRepoFilter] = useState<string>("all");
  const [query, setQuery] = useState<string>("");
  const [selectedUrl, setSelectedUrl] = useState<string>(ENTRIES[0]?.packet_url ?? "");
  const [mastered, setMastered] = useState<Record<string, boolean>>({});
  const [copiedSlug, setCopiedSlug] = useState<string>("");

  useEffect(() => {
    try {
      const saved = localStorage.getItem(MASTERY_KEY);
      if (saved) setMastered(JSON.parse(saved));
    } catch {
      /* ignore storage errors */
    }
  }, []);

  const toggleMastered = (url: string) => {
    setMastered((prev) => {
      const next = { ...prev, [url]: !prev[url] };
      try {
        localStorage.setItem(MASTERY_KEY, JSON.stringify(next));
      } catch {
        /* ignore */
      }
      return next;
    });
  };

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return ENTRIES.filter((e) => {
      if (limitFilter !== "all" && e.fundamental_limit !== limitFilter) return false;
      if (repoFilter !== "all" && e.repo !== repoFilter) return false;
      if (!q) return true;
      return (
        e.title.toLowerCase().includes(q) ||
        e.repo.toLowerCase().includes(q) ||
        e.question.toLowerCase().includes(q)
      );
    });
  }, [limitFilter, repoFilter, query]);

  const activePacket = useMemo(
    () => filtered.find((e) => e.packet_url === selectedUrl) ?? filtered[0] ?? null,
    [filtered, selectedUrl],
  );

  const masteredCount = useMemo(
    () => Object.values(mastered).filter(Boolean).length,
    [mastered],
  );

  const copyPrompt = async (slug: string, text: string) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopiedSlug(slug);
      setTimeout(() => setCopiedSlug(""), 1800);
    } catch {
      /* ignore clipboard error */
    }
  };

  return (
    <div className="sd-page-stack" data-testid="courses-page">
      <header className="sd-hero-card">
        <div className="eyebrow">
          FIRST-PRINCIPLES COURSE ACADEMY · {academyData.repo_count} REPOSITORIES · {academyData.total_packets} VALIDATED
          PACKETS
        </div>
        <h1 className="sd-h1">Course Writeups, Why-Ladders &amp; NotebookLM Podcast Companion</h1>
        <p className="sd-lede">
          Every course repository unified by the 6 Fundamental Limits. Search across all {academyData.total_packets}{" "}
          Why-Ladder + MML packets, track active-recall mastery locally, or open the {PODCASTS.length} NotebookLM
          podcast companion writeups &amp; host prompts.
        </p>
        <div className="sd-kpi-row">
          <div className="sd-kpi">
            <strong>{academyData.repo_count}</strong>
            <span>Connected Course Repos</span>
          </div>
          <div className="sd-kpi">
            <strong>{academyData.total_packets}</strong>
            <span>Validated MML Packets</span>
          </div>
          <div className="sd-kpi">
            <strong>
              {masteredCount} / {academyData.total_packets}
            </strong>
            <span>Locally Mastered</span>
          </div>
          <div className="sd-kpi">
            <strong>{PODCASTS.length}</strong>
            <span>NotebookLM Podcast Kits</span>
          </div>
        </div>
      </header>

      <div className="sd-pill-row" role="tablist" aria-label="Academy views">
        <button
          type="button"
          role="tab"
          aria-selected={tab === "packets"}
          className={`sd-pill ${tab === "packets" ? "active" : ""}`}
          onClick={() => setTab("packets")}
          data-testid="courses-tab-packets"
        >
          <GraduationCap size={14} /> All {academyData.total_packets} Course Packets
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={tab === "podcasts"}
          className={`sd-pill ${tab === "podcasts" ? "active" : ""}`}
          onClick={() => setTab("podcasts")}
          data-testid="courses-tab-podcasts"
        >
          <Headphones size={14} /> NotebookLM Podcast Companion ({PODCASTS.length})
        </button>
      </div>

      {tab === "packets" ? (
        <>
          <section className="sd-card">
            <div className="sd-filter-bar">
              <label className="sd-search-box">
                <Search size={15} />
                <input
                  type="search"
                  placeholder="Search 709 packets by concept, theorem, or course repo..."
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  data-testid="courses-search-input"
                />
              </label>
              <select
                value={repoFilter}
                onChange={(e) => setRepoFilter(e.target.value)}
                aria-label="Filter by course repository"
                className="sd-select"
                data-testid="courses-repo-select"
              >
                <option value="all">All {REPOS.length} Course Repositories</option>
                {REPOS.map((r) => (
                  <option key={r.repo} value={r.repo}>
                    {r.repo} ({r.packets_harvested})
                  </option>
                ))}
              </select>
              <span className="sd-badge" data-testid="courses-match-count">
                {filtered.length} / {ENTRIES.length} packets
              </span>
            </div>

            <div className="sd-pill-row" style={{ marginTop: 10 }}>
              {Object.entries(LIMIT_LABELS).map(([k, label]) => (
                <button
                  key={k}
                  type="button"
                  className={`sd-pill ${limitFilter === k ? "active" : ""}`}
                  onClick={() => setLimitFilter(k)}
                >
                  {label}
                </button>
              ))}
            </div>
          </section>

          <div className="sd-split-pane">
            <div className="sd-packet-list" role="listbox" aria-label="Filtered course packets">
              {filtered.slice(0, 80).map((pkt) => {
                const isSel = activePacket?.packet_url === pkt.packet_url;
                const isDone = !!mastered[pkt.packet_url];
                return (
                  <button
                    key={pkt.packet_url}
                    type="button"
                    role="option"
                    aria-selected={isSel}
                    className={`sd-packet-row ${isSel ? "active" : ""}`}
                    onClick={() => setSelectedUrl(pkt.packet_url)}
                  >
                    <div className="sd-card-head" style={{ marginBottom: 4 }}>
                      <span className="eyebrow">{pkt.repo}</span>
                      {isDone ? <CheckCircle2 size={14} color="var(--teal)" /> : <Circle size={14} opacity={0.35} />}
                    </div>
                    <strong style={{ display: "block", fontSize: 14, textAlign: "left" }}>{pkt.title}</strong>
                    <span className="sd-badge" style={{ marginTop: 6 }}>
                      {LIMIT_LABELS[pkt.fundamental_limit] ?? pkt.fundamental_limit}
                    </span>
                  </button>
                );
              })}
              {filtered.length > 80 && (
                <div style={{ padding: 12, fontSize: 12, opacity: 0.7 }}>
                  Showing first 80 of {filtered.length} matches — narrow by repo or keyword to inspect more.
                </div>
              )}
              {filtered.length === 0 && (
                <div style={{ padding: 18, fontSize: 13, opacity: 0.75 }}>
                  No packets match the current filter. Reset search or limit filter.
                </div>
              )}
            </div>

            <div className="sd-card sd-reader-pane" data-testid="courses-reader-pane">
              {activePacket ? (
                <>
                  <div className="sd-card-head">
                    <span className="sd-badge">
                      {LIMIT_LABELS[activePacket.fundamental_limit] ?? activePacket.fundamental_limit}
                    </span>
                    <button
                      type="button"
                      className={`sd-pill ${mastered[activePacket.packet_url] ? "active" : ""}`}
                      onClick={() => toggleMastered(activePacket.packet_url)}
                      data-testid="courses-mastery-toggle"
                    >
                      {mastered[activePacket.packet_url] ? (
                        <>
                          <CheckCircle2 size={14} /> Mastered
                        </>
                      ) : (
                        <>
                          <Circle size={14} /> Mark Mastered
                        </>
                      )}
                    </button>
                  </div>
                  <div className="eyebrow" style={{ marginTop: 12 }}>
                    REPOSITORY · {activePacket.repo}
                  </div>
                  <h2 className="sd-h2" style={{ marginTop: 4 }}>
                    {activePacket.title}
                  </h2>
                  <div className="sd-subcard" style={{ margin: "14px 0" }}>
                    <div className="eyebrow">PLAIN-LANGUAGE PUZZLE (LAYER 1)</div>
                    <p style={{ fontSize: 15, margin: "6px 0 0", lineHeight: 1.6 }}>{activePacket.question}</p>
                  </div>
                  <div className="sd-pill-row">
                    <a
                      href={activePacket.packet_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="sd-action-link"
                    >
                      <BookOpen size={14} /> Open Full Packet on GitHub <ExternalLink size={12} />
                    </a>
                    <a
                      href={`https://mehtama1234.github.io/${activePacket.repo}/`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="sd-action-link"
                    >
                      Open Live Course Signal Desk <ExternalLink size={12} />
                    </a>
                  </div>
                </>
              ) : (
                <p>Select a packet from the left deck to inspect it.</p>
              )}
            </div>
          </div>
        </>
      ) : (
        <section className="sd-grid-2" data-testid="courses-podcasts-grid">
          {PODCASTS.map((pod) => (
            <article key={pod.slug} className="sd-card">
              <div className="sd-card-head">
                <span className="sd-badge">
                  {LIMIT_LABELS[pod.fundamental_limit] ?? pod.fundamental_limit}
                </span>
                <button
                  type="button"
                  className="sd-pill"
                  onClick={() => copyPrompt(pod.slug, pod.prompt)}
                >
                  {copiedSlug === pod.slug ? (
                    <>
                      <Check size={13} /> Copied Prompt
                    </>
                  ) : (
                    <>
                      <Copy size={13} /> Copy Host Prompt
                    </>
                  )}
                </button>
              </div>
              <h3 className="sd-h3" style={{ marginTop: 10 }}>
                {pod.title}
              </h3>
              <p style={{ fontSize: 13, opacity: 0.85, lineHeight: 1.55 }}>{pod.prompt}</p>
              {pod.writeup_md && (
                <details className="sd-details">
                  <summary>Read 3-Minute Companion Writeup</summary>
                  <pre className="sd-pre-wrap">{pod.writeup_md}</pre>
                </details>
              )}
            </article>
          ))}
        </section>
      )}
    </div>
  );
}
