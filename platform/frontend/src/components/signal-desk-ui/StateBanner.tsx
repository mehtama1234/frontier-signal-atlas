"use client";

import React from "react";

export interface StateBannerProps {
  tone?: "hold" | "pass" | "calm" | "fail" | "info";
  label: string;
  meaning?: string;
  head?: string;
  line?: string;
  children?: React.ReactNode;
}

export function StateBanner({ tone = "info", label, meaning, head, line, children }: StateBannerProps) {
  const color =
    tone === "hold"
      ? "#edbd79"
      : tone === "pass" || tone === "calm"
        ? "#78e4c1"
        : tone === "fail"
          ? "#fb9892"
          : "#85cafa";
  return (
    <div
      className="panel"
      style={{
        borderColor: color,
        padding: "10px 14px",
        display: "flex",
        flexWrap: "wrap",
        gap: "8px 14px",
        alignItems: "center",
      }}
    >
      <span className="tag" style={{ color, borderColor: color }}>
        {label}
      </span>
      {meaning && <span className="mono muted">{meaning}</span>}
      {head && <strong>{head}</strong>}
      {line && <span className="muted">{line}</span>}
      {children}
    </div>
  );
}
