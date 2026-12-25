"use client";

import Link from "next/link";
import { useState } from "react";
import type { Overview } from "../../lib/api";

export interface StudioFlywheelSummary {
  runs_count: number;
  completed_runs: number;
  halted_runs: number;
  total_tokens_used: number;
  total_tokens_saved: number;
  total_fabric_ms_saved: number;
  flywheel_alerts: { run_id: string }[];
  watchlist_audits: { run_id: string; watchlist_count: number }[];
}

export interface StudioOperationsSummary {
  agent_jobs: { expired_leases: number; failed: number };
  lab_worker: {
    status: string;
    queue: { recovery_items: unknown[] };
  };
  publication: {
    proposals_without_delivery_report: number;
    publisher_failures: number;
    ci_pending: number;
    ci_failures: number;
    event_integrity_failures: number;
    shared_review_ledger_proposals_without_tenant_delivery_report: number;
    shared_review_ledger_publisher_failures: number;
    shared_review_ledger_ci_pending: number;
    shared_review_ledger_ci_failures: number;
    shared_review_ledger_event_integrity_failures: number;
  };
}

export interface StudioFloorPlanProps {
  overview?: Overview;
  flywheel?: StudioFlywheelSummary;
  operations?: StudioOperationsSummary;
}

type RoomId = "atlas" | "fabric" | "agents" | "operations";

interface RoomSpec {
  id: RoomId;
  num: string;
  name: string;
  href: string;
  accent: string;
  boundary: string;
  headlineMetric: string;
  detailLine: string;
  note: string;
  svgX: number;
  svgY: number;
}

function fmt(value: number | undefined): string {
  return value == null ? "—" : new Intl.NumberFormat().format(value);
}

export function StudioFloorPlan({ overview, flywheel, operations }: StudioFloorPlanProps) {
  const [selectedRoom, setSelectedRoom] = useState<RoomId>("atlas");

  const pub = operations?.publication;
  const pubIssues = pub
    ? pub.proposals_without_delivery_report +
      pub.shared_review_ledger_proposals_without_tenant_delivery_report +
      pub.publisher_failures +
      pub.shared_review_ledger_publisher_failures +
      pub.ci_failures +
      pub.shared_review_ledger_ci_failures +
      pub.event_integrity_failures +
      pub.shared_review_ledger_event_integrity_failures
    : 0;
  const opsAlerts =
    (operations?.agent_jobs.expired_leases ?? 0) +
    (operations?.agent_jobs.failed ?? 0) +
    (operations?.lab_worker.queue.recovery_items.length ?? 0) +
    pubIssues;

  const rooms: RoomSpec[] = [
    {
      id: "atlas",
      num: "01",
      name: "AtlasOS",
      href: "/atlas",
      accent: "#82d8c0",
      boundary: "Evidence & claims gate",
      headlineMetric: `${fmt(overview?.claims_count)} claims · ${fmt(overview?.watchlist_count)} watchlist`,
      detailLine: `${fmt(overview?.repos_count)} repos · ${fmt(overview?.themes_count)} themes · ${fmt(overview?.papers_count)} papers`,
      note: "Pins every trend packet to verified source fingerprint records before any downstream plan can cite it.",
      svgX: 256,
      svgY: 28,
    },
    {
      id: "fabric",
      num: "02",
      name: "FabricOS",
      href: "/fabric",
      accent: "#b3a5ef",
      boundary: "Capacity & Pareto bounds",
      headlineMetric: `${fmt(overview?.labs_count)} labs · ${flywheel ? `${flywheel.total_fabric_ms_saved.toFixed(1)} ms` : "—"} saved`,
      detailLine: `${flywheel ? `${fmt(flywheel.total_tokens_saved)} word pieces saved` : "— word pieces saved"} · ${fmt(flywheel?.watchlist_audits.length)} watchlist audits`,
      note: "Compares bounded model-running schedules and hardware assumptions without promoting unverified runs.",
      svgX: 562,
      svgY: 28,
    },
    {
      id: "agents",
      num: "03",
      name: "AgentOS",
      href: "/agents",
      accent: "#83baf0",
      boundary: "Human-gated execution",
      headlineMetric: flywheel ? `${flywheel.completed_runs}/${flywheel.runs_count} runs` : "— runs",
      detailLine: `${fmt(flywheel?.halted_runs)} halted · ${fmt(flywheel?.flywheel_alerts.length)} verifier alerts`,
      note: "Executes department blueprints behind explicit human gates and repeatable replay ledgers.",
      svgX: 256,
      svgY: 176,
    },
    {
      id: "operations",
      num: "04",
      name: "Operations",
      href: "/operations",
      accent: opsAlerts > 0 ? "#efc98d" : "#78e4c1",
      boundary: "Leases, workers & recovery",
      headlineMetric: operations
        ? `${opsAlerts} active ${opsAlerts === 1 ? "flag" : "flags"} · ${operations.lab_worker.status.replaceAll("_", " ")}`
        : "—",
      detailLine: operations
        ? `${operations.agent_jobs.expired_leases} expired leases · ${operations.lab_worker.queue.recovery_items.length} lab recovery · ${pubIssues} pub flags`
        : "Waiting for tenant operations snapshot",
      note: "Tracks durable worker leases, uncertain replay dispositions, and publication integrity.",
      svgX: 562,
      svgY: 176,
    },
  ];

  const active = rooms.find((r) => r.id === selectedRoom) ?? rooms[0];

  return (
    <section className="sd-board" aria-labelledby="studio-floor-plan-heading">
      <div className="sd-board-head">
        <div>
          <div className="eyebrow">Studio floor plan · 4-room architecture</div>
          <h2 id="studio-floor-plan-heading">Four rooms behind the signal wall</h2>
        </div>
        <div className="sd-board-controls" role="group" aria-label="Select studio room">
          {rooms.map((room) => (
            <button
              key={room.id}
              type="button"
              className="sd-board-chip"
              aria-pressed={selectedRoom === room.id}
              onClick={() => setSelectedRoom(room.id)}
            >
              {room.num} · {room.name}
            </button>
          ))}
        </div>
      </div>

      <div className="sd-board-svg-wrap">
        <svg
          className="sd-board-svg"
          viewBox="0 0 880 326"
          role="img"
          aria-label={`Interactive studio floor plan showing the signal corridor and four connected rooms: AtlasOS, FabricOS, AgentOS, and Operations. Selected room: ${active.name}.`}
        >
          <defs>
            <pattern id="sd-studio-grid" width="16" height="16" patternUnits="userSpaceOnUse">
              <circle cx="2" cy="2" r="1" fill="#233242" />
            </pattern>
          </defs>
          <rect x="0" y="0" width="880" height="326" rx="8" fill="url(#sd-studio-grid)" />

          {/* Left Signal Corridor */}
          <rect x="20" y="24" width="166" height="278" rx="8" fill="#101824" stroke="#2c3a4b" strokeWidth="1.5" />
          <text x="103" y="54" textAnchor="middle" fill="#78e4c1" fontSize="10" fontFamily="IBM Plex Mono, monospace" letterSpacing="1.4">
            SIGNAL CORRIDOR
          </text>
          <text x="103" y="76" textAnchor="middle" fill="#a2afbe" fontSize="11" fontFamily="Inter, sans-serif">
            Pinned sources &amp;
          </text>
          <text x="103" y="92" textAnchor="middle" fill="#a2afbe" fontSize="11" fontFamily="Inter, sans-serif">
            tenant work queue
          </text>
          <rect x="40" y="118" width="126" height="44" rx="6" fill="#152130" stroke="#304356" />
          <text x="103" y="138" textAnchor="middle" fill="#dce6f0" fontSize="11" fontFamily="IBM Plex Mono, monospace">
            {fmt(overview?.repos_count)} repos
          </text>
          <text x="103" y="154" textAnchor="middle" fill="#8fa0b3" fontSize="10" fontFamily="IBM Plex Mono, monospace">
            {fmt(overview?.themes_count)} themes
          </text>

          <rect x="40" y="178" width="126" height="44" rx="6" fill="#152130" stroke="#304356" />
          <text x="103" y="198" textAnchor="middle" fill="#dce6f0" fontSize="11" fontFamily="IBM Plex Mono, monospace">
            {flywheel ? `${flywheel.runs_count} dept runs` : "— dept runs"}
          </text>
          <text x="103" y="214" textAnchor="middle" fill="#8fa0b3" fontSize="10" fontFamily="IBM Plex Mono, monospace">
            {operations ? `${operations.lab_worker.status.replaceAll("_", " ")}` : "ops pending"}
          </text>

          <text x="103" y="276" textAnchor="middle" fill="#78e4c1" fontSize="10" fontFamily="IBM Plex Mono, monospace">
            4 REVIEW GATES
          </text>

          {/* Thick Divider Wall with 4 Slots */}
          <rect x="202" y="24" width="18" height="278" rx="3" fill="#1b2635" stroke="#394a5e" strokeWidth="1.5" />
          {[76, 124, 214, 262].map((slotY, idx) => (
            <rect key={idx} x="200" y={slotY} width="22" height="14" rx="2" fill="#78e4c1" fillOpacity="0.3" stroke="#78e4c1" strokeWidth="1" />
          ))}

          {/* Pass-through Lines */}
          <path d="M222 83 H256 M222 131 H546 V83 H562 M222 221 H256 M222 269 H546 V231 H562" fill="none" stroke="#3d5669" strokeWidth="1.5" strokeDasharray="4 4" />

          {/* Four Rooms */}
          {rooms.map((room) => {
            const isSelected = selectedRoom === room.id;
            return (
              <g
                key={room.id}
                className="sd-board-room-node"
                transform={`translate(${room.svgX}, ${room.svgY})`}
                role="button"
                tabIndex={0}
                aria-pressed={isSelected}
                aria-label={`Select ${room.name}: ${room.headlineMetric}`}
                onClick={() => setSelectedRoom(room.id)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    setSelectedRoom(room.id);
                  }
                }}
              >
                <rect
                  x="0"
                  y="0"
                  width="290"
                  height="126"
                  rx="10"
                  fill={isSelected ? "#152330" : "#111824"}
                  stroke={isSelected ? room.accent : "#2d3b4c"}
                  strokeWidth={isSelected ? 2 : 1.25}
                />
                <text x="16" y="26" fill={room.accent} fontSize="11" fontFamily="IBM Plex Mono, monospace" letterSpacing="0.8">
                  {room.num} · {room.boundary.toUpperCase()}
                </text>
                <text x="16" y="54" fill="#f0f5fa" fontSize="20" fontFamily="Fraunces, Georgia, serif" fontWeight="600">
                  {room.name}
                </text>
                <text x="16" y="82" fill={room.accent} fontSize="12" fontFamily="IBM Plex Mono, monospace">
                  {room.headlineMetric}
                </text>
                <text x="16" y="106" fill="#9fb0c2" fontSize="11" fontFamily="Inter, sans-serif">
                  {room.detailLine}
                </text>
              </g>
            );
          })}
        </svg>
      </div>

      <div className="sd-board-rooms">
        {rooms.map((room) => (
          <button
            key={room.id}
            type="button"
            className="sd-board-room"
            aria-pressed={selectedRoom === room.id}
            onClick={() => setSelectedRoom(room.id)}
          >
            <span className="sd-board-room-meta">{room.num} · {room.boundary}</span>
            <span className="sd-board-room-title">{room.name}</span>
            <span className="sd-board-room-stat" style={{ color: room.accent }}>{room.headlineMetric}</span>
            <span className="muted" style={{ fontSize: "12px" }}>{room.detailLine}</span>
          </button>
        ))}
      </div>

      <div className="sd-board-focus" role="region" aria-live="polite" aria-label={`Focused room: ${active.name}`}>
        <div className="sd-board-focus-copy">
          <div className="mono" style={{ color: active.accent }}>
            IN FOCUS · {active.num} {active.name.toUpperCase()} · {active.boundary.toUpperCase()}
          </div>
          <strong>{active.headlineMetric}</strong>
          <span className="muted" style={{ fontSize: "13px" }}>{active.note}</span>
        </div>
        <Link className="action" href={active.href} style={{ marginTop: 0 }}>
          Inspect {active.name} room →
        </Link>
      </div>
    </section>
  );
}
