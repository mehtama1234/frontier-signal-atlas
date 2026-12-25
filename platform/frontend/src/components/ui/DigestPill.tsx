"use client";

import React, { useState } from "react";
import { Check, Copy, Eye } from "lucide-react";

export interface DigestPillProps {
  digest: string;
  label?: string;
  prefixLength?: number;
  suffixLength?: number;
  onInspect?: (digest: string) => void;
  inspectLabel?: string;
  className?: string;
}

export function truncateDigest(
  digest: string,
  prefixLength = 8,
  suffixLength = 6
): string {
  if (!digest) return "unavailable";
  if (digest.length <= prefixLength + suffixLength + 3) {
    return digest;
  }
  return `${digest.slice(0, prefixLength)}...${digest.slice(-suffixLength)}`;
}

export function DigestPill({
  digest,
  label = "Fingerprint",
  prefixLength = 8,
  suffixLength = 6,
  onInspect,
  inspectLabel = "Inspect digest",
  className = "",
}: DigestPillProps) {
  const [copied, setCopied] = useState(false);

  const displayDigest = truncateDigest(digest, prefixLength, suffixLength);

  async function handleCopy() {
    if (!digest) return;
    try {
      if (typeof navigator !== "undefined" && navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(digest);
      }
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // Ignore clipboard failures in restricted environments
    }
  }

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-md border border-[#293341] bg-[#101620] px-2 py-1 font-mono text-xs text-[#e6edf5] ${className}`.trim()}
    >
      <span className="text-[#a2afbe]">{label}</span>
      <code
        aria-label={`${label}: ${digest || "unavailable"}`}
        title={digest || "unavailable"}
        className="text-[#78e4c1]"
      >
        {displayDigest}
      </code>
      <button
        type="button"
        onClick={handleCopy}
        disabled={!digest}
        aria-label={copied ? `${label} copied` : `Copy ${label} digest`}
        className="inline-flex items-center gap-1 rounded px-1 py-0.5 text-[#a2afbe] hover:bg-[#1c3032] hover:text-[#78e4c1] focus-visible:outline focus-visible:outline-2 focus-visible:outline-[#78e4c1] disabled:opacity-40"
      >
        {copied ? (
          <Check className="h-3.5 w-3.5 text-[#78e4c1]" aria-hidden="true" />
        ) : (
          <Copy className="h-3.5 w-3.5" aria-hidden="true" />
        )}
        <span className="sr-only" aria-live="polite">
          {copied ? "Copied" : "Copy"}
        </span>
      </button>
      {onInspect ? (
        <button
          type="button"
          onClick={() => onInspect(digest)}
          aria-label={inspectLabel}
          className="inline-flex items-center gap-1 rounded px-1.5 py-0.5 text-[#a2afbe] hover:bg-[#1c3032] hover:text-[#78e4c1] focus-visible:outline focus-visible:outline-2 focus-visible:outline-[#78e4c1]"
        >
          <Eye className="h-3.5 w-3.5" aria-hidden="true" />
          <span>Inspect</span>
        </button>
      ) : null}
    </span>
  );
}
