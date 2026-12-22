import React from "react";

export type EvidenceClass =
  | "simulated"
  | "local_measured_unattested"
  | "hardware_attested"
  | "operator_reported"
  | "draft_awaiting_meaning_review"
  | "unavailable";

interface EvidenceMeta {
  label: string;
  description: string;
  badgeClass: string;
  dotClass: string;
}

const EVIDENCE_META: Record<EvidenceClass, EvidenceMeta> = {
  simulated: {
    label: "Simulated",
    description: "Produced by deterministic simulation without hardware measurement.",
    badgeClass: "border-sky-500/40 bg-sky-500/10 text-sky-200",
    dotClass: "bg-sky-400",
  },
  local_measured_unattested: {
    label: "Local Measured (Unattested)",
    description: "Measured locally without remote hardware attestation.",
    badgeClass: "border-amber-500/40 bg-amber-500/10 text-amber-200",
    dotClass: "bg-amber-400",
  },
  hardware_attested: {
    label: "Hardware Attested",
    description: "Backed by verifiable hardware attestation.",
    badgeClass: "border-emerald-500/40 bg-emerald-500/10 text-emerald-200",
    dotClass: "bg-emerald-400",
  },
  operator_reported: {
    label: "Operator Reported",
    description: "Reported by an operator without automated cryptographic verification.",
    badgeClass: "border-violet-500/40 bg-violet-500/10 text-violet-200",
    dotClass: "bg-violet-400",
  },
  draft_awaiting_meaning_review: {
    label: "Draft — Awaiting Meaning Review",
    description: "Draft artifact awaiting human meaning review; claims are not yet allowed.",
    badgeClass: "border-orange-500/40 bg-orange-500/10 text-orange-200",
    dotClass: "bg-orange-400",
  },
  unavailable: {
    label: "Unavailable",
    description: "Evidence class is not available.",
    badgeClass: "border-slate-500/40 bg-slate-500/10 text-slate-300",
    dotClass: "bg-slate-400",
  },
};

export interface EvidenceClassBadgeProps {
  evidenceClass: EvidenceClass;
  className?: string;
}

export function EvidenceClassBadge({
  evidenceClass,
  className = "",
}: EvidenceClassBadgeProps) {
  const meta = EVIDENCE_META[evidenceClass] ?? EVIDENCE_META.unavailable;

  return (
    <span
      role="status"
      data-evidence-class={evidenceClass}
      aria-label={`Evidence class: ${meta.label}`}
      title={meta.description}
      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium tracking-wide ${meta.badgeClass} ${className}`.trim()}
    >
      <span
        aria-hidden="true"
        className={`h-1.5 w-1.5 rounded-full ${meta.dotClass}`}
      />
      <span>{meta.label}</span>
    </span>
  );
}
