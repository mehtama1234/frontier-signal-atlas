"use client";

import { useRouter } from "next/navigation";
import { useEffect, useMemo, useRef, useState } from "react";

import visionData from "../data/vision-map.json";
import academyData from "../data/course-academy.json";

export const ROOFLINEOS_ORIGIN = (
  process.env.NEXT_PUBLIC_ROOFLINEOS_ORIGIN || "http://127.0.0.1:8090"
).replace(/\/+$/, "");

interface CommandItem {
  id: string;
  group: string;
  label: string;
  hint: string;
  action: () => void;
}

export function CommandPalette({
  open,
  onClose,
}: {
  open: boolean;
  onClose: () => void;
}) {
  const router = useRouter();
  const [query, setQuery] = useState("");
  const [cursor, setCursor] = useState(0);
  const inputRef = useRef<HTMLInputElement | null>(null);

  const items = useMemo<CommandItem[]>(
    () => [
      { id: "route-overview", group: "Signal-Desk Studio", label: "Overview", hint: "Platform status & research starting point", action: () => router.push("/overview") },
      { id: "route-vision", group: "Signal-Desk Studio", label: "Visionary OS (5 Product North Stars)", hint: "Interactive dependency canvas, 20/20 bet benchmarks & signal-desk-ui architecture", action: () => router.push("/vision") },
      { id: "route-courses", group: "Signal-Desk Studio", label: "Course Academy (31 Repos / 709 Packets)", hint: "First-principles Why-Ladder reader, mastery tracker & NotebookLM podcast kits", action: () => router.push("/courses") },
      { id: "route-decision", group: "Signal-Desk Studio", label: "Decision Desk", hint: "Questions, criteria & outcomes", action: () => router.push("/") },
      { id: "route-atlas", group: "Signal-Desk Studio", label: "AtlasOS", hint: "Frontier trends, signals & Why-Ladder briefs", action: () => router.push("/atlas") },
      { id: "route-papers", group: "Signal-Desk Studio", label: "Paper Findings & North Stars", hint: "Papers mapped to 6 limits, Zero-GPU labs & AgentOS/FabricOS/AtlasOS", action: () => router.push("/papers") },
      { id: "route-evidence", group: "Signal-Desk Studio", label: "Hardware Evidence", hint: "SHA-256 pinned archives & provenance", action: () => router.push("/evidence") },
      { id: "route-blind", group: "Signal-Desk Studio", label: "Blinded Review", hint: "Independent human Meaning Review & drift adjudication", action: () => router.push("/blind") },
      { id: "route-fabric", group: "Signal-Desk Studio", label: "FabricOS", hint: "Compute fabric & routing plans", action: () => router.push("/fabric") },
      { id: "route-agents", group: "Signal-Desk Studio", label: "AgentOS", hint: "Run planning & RooflineOS MissionSpec handoff", action: () => router.push("/agents") },
      { id: "route-labs", group: "Signal-Desk Studio", label: "Phase Labs", hint: "Deterministic verification labs", action: () => router.push("/labs") },
      { id: "route-operations", group: "Signal-Desk Studio", label: "Operations", hint: "Runtime telemetry & governance posture", action: () => router.push("/operations") },
      ...(visionData.north_stars ?? []).map((ns) => ({
        id: `ns-${ns.id}`,
        group: "Product North Stars",
        label: ns.name,
        hint: `${ns.counts.papers} papers · ${ns.counts.proceed_bets} PROCEED / ${ns.counts.watch_bets} WATCH bets`,
        action: () => router.push("/vision"),
      })),
      ...(academyData.repos ?? []).map((r) => ({
        id: `repo-${r.repo}`,
        group: "Course Repositories",
        label: r.repo,
        hint: `${r.packets_harvested} validated Why-Ladder & MML packets`,
        action: () => router.push("/courses"),
      })),
      {
        id: "roofline-mission",
        group: "RooflineOS",
        label: "RooflineOS Mission Control",
        hint: "Compile MissionSpec, Preflight Gate & Audit Ledger",
        action: () => window.open(`${ROOFLINEOS_ORIGIN}/`, "_blank", "noopener,noreferrer"),
      },
      {
        id: "roofline-serving",
        group: "RooflineOS",
        label: "RooflineOS ElasticServe",
        hint: "Roofline model, router fleet & governed rollout",
        action: () => window.open(`${ROOFLINEOS_ORIGIN}/?tab=serving`, "_blank", "noopener,noreferrer"),
      },
      {
        id: "roofline-quant",
        group: "RooflineOS",
        label: "RooflineOS BitSmith",
        hint: "Quantization & outlier tensor profiler",
        action: () => window.open(`${ROOFLINEOS_ORIGIN}/?tab=quant`, "_blank", "noopener,noreferrer"),
      },
    ],
    [router],
  );

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return items;
    return items.filter(
      (item) =>
        item.label.toLowerCase().includes(q) ||
        item.hint.toLowerCase().includes(q) ||
        item.group.toLowerCase().includes(q),
    );
  }, [items, query]);

  useEffect(() => {
    if (open) {
      setQuery("");
      setCursor(0);
      window.setTimeout(() => inputRef.current?.focus(), 10);
    }
  }, [open]);

  useEffect(() => {
    if (cursor >= filtered.length) setCursor(0);
  }, [filtered.length, cursor]);

  if (!open) return null;

  const execute = (item: CommandItem | undefined) => {
    if (!item) return;
    item.action();
    onClose();
  };

  return (
    <div
      className="palette-backdrop"
      data-testid="atlas-command-palette"
      role="dialog"
      aria-modal="true"
      aria-label="Command palette"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className="palette-modal">
        <div className="palette-header">
          <input
            ref={inputRef}
            type="search"
            className="palette-input"
            data-testid="atlas-command-palette-input"
            placeholder="Jump to Signal-Desk workspace or RooflineOS…"
            value={query}
            onChange={(e) => {
              setQuery(e.target.value);
              setCursor(0);
            }}
            onKeyDown={(e) => {
              if (e.key === "Escape") {
                e.preventDefault();
                onClose();
              } else if (e.key === "ArrowDown") {
                e.preventDefault();
                setCursor((c) => (filtered.length ? (c + 1) % filtered.length : 0));
              } else if (e.key === "ArrowUp") {
                e.preventDefault();
                setCursor((c) => (filtered.length ? (c - 1 + filtered.length) % filtered.length : 0));
              } else if (e.key === "Enter") {
                e.preventDefault();
                execute(filtered[cursor]);
              }
            }}
          />
          <button type="button" className="btn-inline" onClick={onClose} aria-label="Close command palette">
            Esc
          </button>
        </div>
        <div className="palette-list" role="listbox" aria-label="Available commands">
          {filtered.length === 0 ? (
            <div className="palette-empty">No matching commands.</div>
          ) : (
            filtered.map((item, idx) => (
              <button
                key={item.id}
                type="button"
                role="option"
                aria-selected={idx === cursor}
                data-testid={`atlas-palette-item-${item.id}`}
                className={`palette-item ${idx === cursor ? "selected" : ""}`}
                onMouseEnter={() => setCursor(idx)}
                onClick={() => execute(item)}
              >
                <div>
                  <div className="palette-item-label">{item.label}</div>
                  <div className="palette-item-hint">{item.hint}</div>
                </div>
                <span className="palette-group">{item.group}</span>
              </button>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
