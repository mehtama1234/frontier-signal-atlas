"use client";

import Link from "next/link";
import { useEffect, useId, useState } from "react";
import { CheckCircle2, ExternalLink, GitBranch, ShieldAlert, ShieldCheck, X } from "lucide-react";

export type LineageChainStep = {
  stage: string;
  label: string;
  href?: string;
  status?: string;
  sha256?: string;
};

export type LineageInspectDetail = {
  title: string;
  evidenceClass: string;
  sha256?: string;
  payload?: unknown;
  chain?: LineageChainStep[];
};

type VerificationState =
  | { status: "idle" }
  | { status: "verifying" }
  | { status: "verified"; digest: string }
  | { status: "mismatch"; digest: string }
  | { status: "unavailable"; reason: string };

const EVENT_NAME = "signal-desk:inspect-lineage";

function canonicalize(value: unknown): unknown {
  if (Array.isArray(value)) {
    return value.map(canonicalize);
  }
  if (value && typeof value === "object") {
    const sorted: Record<string, unknown> = {};
    for (const key of Object.keys(value as Record<string, unknown>).sort()) {
      sorted[key] = canonicalize((value as Record<string, unknown>)[key]);
    }
    return sorted;
  }
  return value;
}

async function sha256Hex(text: string): Promise<string> {
  const bytes = new TextEncoder().encode(text);
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  return Array.from(new Uint8Array(digest))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

function formatScalar(value: unknown): string {
  if (value === null) return "null";
  if (value === undefined) return "—";
  if (typeof value === "boolean") return value ? "true" : "false";
  if (typeof value === "number") return Number.isFinite(value) ? String(value) : "—";
  if (typeof value === "string") return value || "—";
  return String(value);
}

function flattenPayloadEntries(
  payload: unknown,
  prefix = "",
  depth = 0,
): Array<{ key: string; value: string }> {
  if (payload === null || payload === undefined) {
    return prefix ? [{ key: prefix, value: "—" }] : [];
  }
  if (typeof payload !== "object") {
    return [{ key: prefix || "value", value: formatScalar(payload) }];
  }
  if (Array.isArray(payload)) {
    if (payload.length === 0) {
      return [{ key: prefix || "items", value: "0 items" }];
    }
    if (payload.every((item) => item === null || typeof item !== "object")) {
      return [
        {
          key: prefix || "items",
          value: payload.map((item) => formatScalar(item)).join(", "),
        },
      ];
    }
    if (depth >= 2) {
      return [{ key: prefix || "items", value: `${payload.length} entries` }];
    }
    return payload.slice(0, 8).flatMap((item, index) =>
      flattenPayloadEntries(item, `${prefix}[${index}]`, depth + 1),
    );
  }

  const entries = Object.entries(payload as Record<string, unknown>);
  if (entries.length === 0) {
    return prefix ? [{ key: prefix, value: "empty object" }] : [];
  }
  if (depth >= 3) {
    return [{ key: prefix || "object", value: `${entries.length} fields` }];
  }
  return entries.flatMap(([k, v]) => {
    const nextKey = prefix ? `${prefix}.${k}` : k;
    return flattenPayloadEntries(v, nextKey, depth + 1);
  });
}

function evidenceTone(evidenceClass: string): "verified" | "warn" | "neutral" {
  const normalized = evidenceClass.toLowerCase();
  if (
    normalized.includes("verified") ||
    normalized.includes("pinned") ||
    normalized.includes("audited") ||
    normalized.includes("canonical")
  ) {
    return "verified";
  }
  if (
    normalized.includes("draft") ||
    normalized.includes("unverified") ||
    normalized.includes("stale") ||
    normalized.includes("expired")
  ) {
    return "warn";
  }
  return "neutral";
}

export default function LineageDrawer() {
  const [detail, setDetail] = useState<LineageInspectDetail | null>(null);
  const [verification, setVerification] = useState<VerificationState>({ status: "idle" });
  const titleId = useId();

  useEffect(() => {
    const onInspect = (event: Event) => {
      const custom = event as CustomEvent<LineageInspectDetail>;
      if (!custom.detail || typeof custom.detail.title !== "string") return;
      setDetail(custom.detail);
    };
    window.addEventListener(EVENT_NAME, onInspect);
    return () => window.removeEventListener(EVENT_NAME, onInspect);
  }, []);

  useEffect(() => {
    if (!detail) return;
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        event.preventDefault();
        setDetail(null);
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [detail]);

  useEffect(() => {
    if (!detail || detail.payload === undefined || !detail.sha256) {
      setVerification({ status: "idle" });
      return;
    }

    if (typeof crypto === "undefined" || !crypto.subtle) {
      setVerification({
        status: "unavailable",
        reason: "WebCrypto SubtleCrypto is unavailable in this browser context.",
      });
      return;
    }

    let cancelled = false;
    const expected = detail.sha256.trim().toLowerCase();
    setVerification({ status: "verifying" });

    (async () => {
      try {
        const candidates =
          typeof detail.payload === "string"
            ? [detail.payload]
            : [
                JSON.stringify(detail.payload),
                JSON.stringify(canonicalize(detail.payload)),
              ];

        let firstDigest = "";
        for (const candidate of candidates) {
          const digest = await sha256Hex(candidate);
          if (!firstDigest) firstDigest = digest;
          if (digest === expected) {
            if (!cancelled) setVerification({ status: "verified", digest });
            return;
          }
        }
        if (!cancelled) {
          setVerification({ status: "mismatch", digest: firstDigest });
        }
      } catch (error) {
        if (!cancelled) {
          setVerification({
            status: "unavailable",
            reason: error instanceof Error ? error.message : "Verified source fingerprint check failed.",
          });
        }
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [detail]);

  if (!detail) return null;

  const summaryRows =
    detail.payload !== undefined ? flattenPayloadEntries(detail.payload) : [];
  const tone = evidenceTone(detail.evidenceClass);

  return (
    <div
      className="lineage-drawer-backdrop"
      onClick={(event) => {
        if (event.target === event.currentTarget) setDetail(null);
      }}
    >
      <aside
        className="lineage-drawer"
        role="dialog"
        aria-modal="true"
        aria-labelledby={titleId}
      >
        <header className="lineage-drawer-header">
          <div className="lineage-drawer-heading">
            <span className="eyebrow">
              <GitBranch size={13} /> SOURCE RECORD &amp; FINGERPRINT LINEAGE
            </span>
            <h2 id={titleId}>{detail.title}</h2>
          </div>
          <button
            type="button"
            className="lineage-drawer-close"
            onClick={() => setDetail(null)}
            aria-label="Close lineage drawer"
          >
            <X size={18} />
          </button>
        </header>

        <div className="lineage-drawer-body">
          <section className="lineage-drawer-section">
            <div className="lineage-drawer-badges">
              <span className={`lineage-drawer-badge lineage-drawer-badge-${tone}`}>
                {detail.evidenceClass}
              </span>
              {detail.sha256 && (
                <code className="lineage-drawer-hash" title={detail.sha256}>
                  sha256:{detail.sha256.slice(0, 12)}…{detail.sha256.slice(-6)}
                </code>
              )}
            </div>

            {detail.sha256 && detail.payload !== undefined && (
              <div
                className={`lineage-drawer-verify lineage-drawer-verify-${verification.status}`}
                role="status"
                aria-live="polite"
              >
                {verification.status === "verifying" && (
                  <span>Checking verified source fingerprint in browser…</span>
                )}
                {verification.status === "verified" && (
                  <>
                    <ShieldCheck size={16} />
                    <div>
                      <strong>Verified source fingerprint matched</strong>
                      <div className="mono">{verification.digest}</div>
                    </div>
                  </>
                )}
                {verification.status === "mismatch" && (
                  <>
                    <ShieldAlert size={16} />
                    <div>
                      <strong>Verified source fingerprint mismatch</strong>
                      <div className="mono">Expected: {detail.sha256}</div>
                      <div className="mono">Computed: {verification.digest}</div>
                    </div>
                  </>
                )}
                {verification.status === "unavailable" && (
                  <>
                    <ShieldAlert size={16} />
                    <span>Verification unavailable: {verification.reason}</span>
                  </>
                )}
              </div>
            )}
          </section>

          {detail.chain && detail.chain.length > 0 && (
            <section className="lineage-drawer-section">
              <h3 className="lineage-drawer-subtitle">Causal Lineage Chain</h3>
              <ol className="lineage-drawer-chain">
                {detail.chain.map((step, index) => (
                  <li key={`${step.stage}-${index}`} className="lineage-drawer-step">
                    <div className="lineage-drawer-step-meta">
                      <span className="lineage-drawer-stage">{step.stage}</span>
                      {step.status && (
                        <span className="lineage-drawer-step-status">
                          <CheckCircle2 size={12} /> {step.status}
                        </span>
                      )}
                    </div>
                    <div className="lineage-drawer-step-label">
                      {step.href ? (
                        step.href.startsWith("/") ? (
                          <Link href={step.href} onClick={() => setDetail(null)}>
                            {step.label}
                          </Link>
                        ) : (
                          <a href={step.href} target="_blank" rel="noreferrer">
                            {step.label} <ExternalLink size={12} />
                          </a>
                        )
                      ) : (
                        <span>{step.label}</span>
                      )}
                    </div>
                    {step.sha256 && (
                      <code className="lineage-drawer-step-hash" title={step.sha256}>
                        {step.sha256.slice(0, 16)}…
                      </code>
                    )}
                  </li>
                ))}
              </ol>
            </section>
          )}

          {summaryRows.length > 0 && (
            <section className="lineage-drawer-section">
              <h3 className="lineage-drawer-subtitle">Structured Payload Summary</h3>
              <dl className="lineage-drawer-kv">
                {summaryRows.map((row, idx) => (
                  <div key={`${row.key}-${idx}`} className="lineage-drawer-kv-row">
                    <dt>{row.key}</dt>
                    <dd>{row.value}</dd>
                  </div>
                ))}
              </dl>
            </section>
          )}
        </div>
      </aside>
    </div>
  );
}
