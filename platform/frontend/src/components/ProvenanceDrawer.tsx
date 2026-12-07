"use client";

import Link from "next/link";
import { useEffect } from "react";
import { X, ShieldAlert, ArrowRight, CheckCircle2, AlertTriangle } from "lucide-react";

export interface ProvenanceItem {
  kind: "paper" | "bet";
  title: string;
  subtitle: string;
  summary: string;
  limit?: string;
  verdict?: string;
  killCheck?: string;
  routes?: string[];
}

export default function ProvenanceDrawer({
  item,
  onClose,
}: {
  item: ProvenanceItem | null;
  onClose: () => void;
}) {
  useEffect(() => {
    if (!item) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [item, onClose]);

  if (!item) return null;

  return (
    <div
      className="sd-drawer-backdrop"
      role="dialog"
      aria-modal="true"
      aria-label="Evidence provenance drawer"
      onClick={onClose}
      data-testid="provenance-drawer"
    >
      <div className="sd-drawer-panel" onClick={(e) => e.stopPropagation()}>
        <div className="sd-card-head">
          <span className="eyebrow">
            {item.kind === "bet" ? "ZERO-GPU COLLISION BET PROVENANCE" : "PAPER FINDING PROVENANCE"}
          </span>
          <button
            type="button"
            className="sd-pill"
            onClick={onClose}
            aria-label="Close provenance drawer"
            data-testid="provenance-drawer-close"
          >
            <X size={14} /> Close
          </button>
        </div>

        <h2 className="sd-h2">{item.title}</h2>
        <p style={{ fontSize: 12.5, opacity: 0.78, margin: "2px 0 12px" }}>{item.subtitle}</p>

        <div className="sd-pill-row" style={{ marginBottom: 14 }}>
          {item.limit && <span className="sd-badge">{item.limit}</span>}
          {item.verdict && (
            <span className={`sd-verdict ${item.verdict === "PROCEED" ? "proceed" : "watch"}`}>
              {item.verdict === "PROCEED" ? <CheckCircle2 size={12} /> : <AlertTriangle size={12} />} {item.verdict}
            </span>
          )}
          <span className="sd-badge">claims_allowed: false (draft)</span>
        </div>

        <div className="sd-subcard" style={{ marginBottom: 12 }}>
          <div className="eyebrow">CORE CLAIM / MEASURED OUTCOME</div>
          <p style={{ fontSize: 13.5, lineHeight: 1.6, margin: "6px 0 0" }}>{item.summary}</p>
        </div>

        {item.killCheck && (
          <div className="sd-kill-box" style={{ marginBottom: 14 }}>
            <ShieldAlert size={14} />
            <span>
              <strong>Kill-criteria check:</strong> {item.killCheck}
            </span>
          </div>
        )}

        <div className="eyebrow" style={{ marginBottom: 8 }}>
          CONTINUE WORKFLOW IN STUDIO
        </div>
        <div className="sd-pill-row">
          {(item.routes ?? ["/papers", "/blind", "/playground"]).map((r) => (
            <Link key={r} href={r} className="sd-action-link" onClick={onClose}>
              Open <code>{r}</code> <ArrowRight size={12} />
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
}
