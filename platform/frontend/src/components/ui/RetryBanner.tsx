"use client";

import React from "react";
import { AlertTriangle, RotateCw } from "lucide-react";

export interface RetryBannerProps {
  message: string;
  title?: string;
  onRetry?: () => void;
  retrying?: boolean;
  retryLabel?: string;
  retryingLabel?: string;
  className?: string;
}

export function RetryBanner({
  message,
  title = "Unable to load data",
  onRetry,
  retrying = false,
  retryLabel = "Retry",
  retryingLabel = "Retrying...",
  className = "",
}: RetryBannerProps) {
  return (
    <div
      role="alert"
      className={`flex flex-wrap items-center justify-between gap-3 rounded-lg border border-rose-500/40 bg-rose-950/30 px-4 py-3 text-sm text-rose-100 ${className}`.trim()}
    >
      <div className="flex items-start gap-2.5">
        <AlertTriangle
          className="mt-0.5 h-4 w-4 shrink-0 text-rose-400"
          aria-hidden="true"
        />
        <div>
          {title ? (
            <p className="font-semibold text-rose-100">{title}</p>
          ) : null}
          <p className="text-rose-200/90">{message}</p>
        </div>
      </div>
      {onRetry ? (
        <button
          type="button"
          onClick={onRetry}
          disabled={retrying}
          aria-busy={retrying}
          className="inline-flex items-center gap-1.5 rounded-md border border-rose-400/50 bg-rose-900/50 px-3 py-1.5 text-xs font-medium text-rose-100 hover:bg-rose-800/60 focus-visible:outline focus-visible:outline-2 focus-visible:outline-rose-300 disabled:cursor-not-allowed disabled:opacity-60"
        >
          <RotateCw
            className={`h-3.5 w-3.5 ${retrying ? "animate-spin" : ""}`.trim()}
            aria-hidden="true"
          />
          <span>{retrying ? retryingLabel : retryLabel}</span>
        </button>
      ) : null}
    </div>
  );
}
