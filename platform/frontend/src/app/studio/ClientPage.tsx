"use client";

import { useEffect, useMemo, useState } from "react";
import { Badge, BoundaryNote, OpeningBand } from "@mehtama1234/signal-desk-ui";
import { ArchitectureDiagram } from "@mehtama1234/signal-desk-ui/flow/Architecture";
import { XrLimitBoard } from "@mehtama1234/signal-desk-ui/boards/XrLimit";
import { CnBeforeAfterBoard } from "@mehtama1234/signal-desk-ui/boards/CnBeforeAfter";
import { StudioAnalyticsPanel } from "../../components/StudioAnalyticsPanel";
import { StudioBriefDetail } from "../../components/studio/StudioBriefDetail";
import {
  filterCoursePackets,
  getLimitLabel,
  LIMIT_LABELS,
  PLATFORM_ARCH_BLOCKS,
  PLATFORM_ARCH_FLOWS,
  PLATFORM_ARCH_ZONES,
  VALID_READER_TABS,
  type CourseConstellationData,
  type CoursePacket,
  type ReaderTab,
} from "../../components/studio/studioHelpers";

const EMPTY_DATA: CourseConstellationData = {
  summary: { total_repos: 0, repos_with_packets: 0, total_packets: 0, total_labs: 0, limit_counts: {} },
  repos: [],
  packets: [],
};

export default function CoursesClientPage() {
  const [data, setData] = useState<CourseConstellationData>(EMPTY_DATA);
  const [loadingData, setLoadingData] = useState<boolean>(true);
  const [selectedLimit, setSelectedLimit] = useState<string>("all");
  const [selectedRepo, setSelectedRepo] = useState<string>("all");
  const [search, setSearch] = useState<string>("");
  const [activeId, setActiveId] = useState<string>("");
  const [compareId, setCompareId] = useState<string>("");
  const [readerTab, setReaderTab] = useState<ReaderTab>("layer1");
  const [showAnalytics, setShowAnalytics] = useState<boolean>(false);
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
    let cancelled = false;
    import("../../data/course-constellation.json")
      .then((mod) => {
        if (cancelled) return;
        const loaded = (mod.default ?? mod) as CourseConstellationData;
        setData(loaded);
        setLoadingData(false);
        try {
          const savedPins = JSON.parse(localStorage.getItem("sd-study-queue") || "[]") as string[];
          if (Array.isArray(savedPins)) setPinnedIds(savedPins);
          const savedNotes = JSON.parse(localStorage.getItem("sd-study-notes") || "{}") as Record<string, string>;
          if (savedNotes && typeof savedNotes === "object") setNotesById(savedNotes);

          const params = new URLSearchParams(window.location.search);
          const urlRepo = params.get("repo");
          const urlSlug = params.get("slug");
          const urlTab = params.get("tab");
          const urlCompare = params.get("compare");
          if (urlRepo) setSelectedRepo(urlRepo);
          if (urlSlug) {
            const match = loaded.packets.find((p) => p.slug === urlSlug && (!urlRepo || p.repo === urlRepo));
            if (match) setActiveId(match.id);
          } else if (loaded.packets[0]) {
            setActiveId((prev) => prev || loaded.packets[0].id);
          }
          if (urlCompare) {
            const cmpMatch = loaded.packets.find((p) => p.slug === urlCompare || p.id === urlCompare);
            if (cmpMatch) setCompareId(cmpMatch.id);
          }
          if (urlTab && VALID_READER_TABS.has(urlTab)) {
            setReaderTab(urlTab as ReaderTab);
          }
        } catch {
          // ignore storage/url errors
        }
      })
      .catch(() => {
        if (!cancelled) setLoadingData(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const filteredPackets = useMemo(
    () => filterCoursePackets(data.packets, { selectedLimit, selectedRepo, search }),
    [data.packets, selectedLimit, selectedRepo, search],
  );

  const activePacket = useMemo(
    () => data.packets.find((p) => p.id === activeId) || filteredPackets[0] || data.packets[0] || null,
    [data.packets, activeId, filteredPackets],
  );

  const comparePacket = useMemo(
    () => (compareId ? data.packets.find((p) => p.id === compareId) || null : null),
    [data.packets, compareId],
  );

  useEffect(() => {
    if (!activePacket) return;
    try {
      const url = new URL(window.location.href);
      url.searchParams.set("repo", activePacket.repo);
      url.searchParams.set("slug", activePacket.slug);
      url.searchParams.set("tab", readerTab);
      if (comparePacket) url.searchParams.set("compare", comparePacket.slug);
      else url.searchParams.delete("compare");
      window.history.replaceState({}, "", url.toString());
    } catch {
      // ignore
    }
  }, [activePacket, readerTab, comparePacket]);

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

  const handleExportDeck = (format: string, openChecks: number) => {
    setExportReceipt(`Prepared ${format.toUpperCase()} study brief (${openChecks} open manual checks). Opening print dialog.`);
    if (typeof window !== "undefined") window.print();
  };

  return (
    <div className="courses-studio" data-testid="courses-constellation-page">
      <OpeningBand
        kicker="Signal-Desk Course & Project Constellation"
        title={
          loadingData ? (
            <>Loading repository constellation, Why-Ladder briefs, and <em>six fundamental limits</em>…</>
          ) : (
            <>
              {data.summary.total_repos} repositories, {data.summary.total_packets} Why-Ladder briefs,{" "}
              <em>six fundamental limits</em>
            </>
          )
        }
        dek={`Explore every first-principles course writeup, Zero-GPU verification lab (${data.summary.total_labs} scripts), and cross-repo system architecture in one interactive reader powered by @mehtama1234/signal-desk-ui.`}
      />

      <div style={{ margin: "14px 0" }}>
        <BoundaryNote>
          Every brief below is indexed directly from its repository&apos;s source-pinned JSON packet. Draft items remain{" "}
          <code>claims_allowed: false</code> until independent human Meaning Review is recorded.
        </BoundaryNote>
      </div>

      {/* 6-Fundamental-Limits Filter Bar & Repo Selector */}
      <section className="panel" aria-label="Filter course constellation" style={{ marginBottom: "16px" }}>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "8px", alignItems: "center", justifyContent: "space-between", marginBottom: "12px" }}>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "6px" }} role="group" aria-label="Filter by fundamental limit">
            <button
              type="button"
              className={`journey-step ${selectedLimit === "all" ? "active" : ""}`}
              data-testid="limit-filter-all"
              onClick={() => setSelectedLimit("all")}
            >
              All Limits ({data.summary.total_packets})
            </button>
            {Object.entries(LIMIT_LABELS).map(([key, label]) => (
              <button
                key={key}
                type="button"
                className={`journey-step ${selectedLimit === key ? "active" : ""}`}
                data-testid={`limit-filter-${key}`}
                onClick={() => setSelectedLimit(key)}
              >
                {label} ({data.summary.limit_counts[key] ?? 0})
              </button>
            ))}
          </div>
          <div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
            <button
              type="button"
              className="btn-inline"
              data-testid="btn-toggle-studio-analytics"
              onClick={() => setShowAnalytics((v) => !v)}
            >
              {showAnalytics ? "Hide Evidence & Collision Analytics" : "Evidence Matrix, Graph & Gauges"}
            </button>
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
            <option value="all">All {data.summary.repos_with_packets} repositories with MML briefs</option>
            {data.repos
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

      {showAnalytics && (
        <StudioAnalyticsPanel
          repos={data.repos}
          packets={data.packets}
          onSelectLimit={(lim) => setSelectedLimit(lim)}
        />
      )}

      {/* Interactive System Architecture Canvas & Reference Boards */}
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

      {/* Master-Detail Course List + Interactive 3-Layer MML / Why-Ladder / Deck Reader */}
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
                    <span>{getLimitLabel(pkt.fundamental_limit)}</span>
                  </div>
                </button>
              );
            })}
            {!loadingData && filteredPackets.length === 0 && (
              <p className="muted">No briefs match your current filter. Clear search or choose All Limits.</p>
            )}
            {loadingData && (
              <p className="muted">Loading briefs…</p>
            )}
          </div>
        </aside>

        <StudioBriefDetail
          activePacket={activePacket}
          allPackets={data.packets}
          compareId={compareId}
          comparePacket={comparePacket}
          onChangeCompareId={setCompareId}
          readerTab={readerTab}
          onSelectTab={setReaderTab}
          isPinned={activePacket ? pinnedIds.includes(activePacket.id) : false}
          onTogglePin={togglePin}
          onExportJson={exportBriefJson}
          puzzleDraft={puzzleDraft}
          onChangePuzzleDraft={setPuzzleDraft}
          showRubric={showRubric}
          onToggleRubric={() => setShowRubric((v) => !v)}
          exportAlt={exportAlt}
          onChangeExportAlt={setExportAlt}
          exportHand={exportHand}
          onChangeExportHand={setExportHand}
          exportReceipt={exportReceipt}
          onExportDeck={handleExportDeck}
          personalNote={activePacket ? notesById[activePacket.id] || "" : ""}
          onChangePersonalNote={updateNote}
        />
      </div>
    </div>
  );
}
