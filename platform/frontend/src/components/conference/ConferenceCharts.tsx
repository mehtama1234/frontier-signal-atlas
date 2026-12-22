"use client";

import React from "react";

export interface ConferenceChartsProps {
  courseLimitCounts: Record<string, number>;
  frontierLimitCounts: Record<string, number>;
  maturityCounts: Record<string, number>;
  topics: { id: string; title: string; subtopicCount: number }[];
}

const FUNDAMENTAL_LIMITS: { key: string; label: string }[] = [
  { key: "waiting_or_movement", label: "Waiting & Movement" },
  { key: "information", label: "Information" },
  { key: "feedback_or_delay", label: "Feedback & Delay" },
  { key: "sample_support", label: "Sample Support" },
  { key: "boundary_constraint", label: "Boundary Constraint" },
  { key: "incentive_or_proxy_gap", label: "Incentive & Proxy Gap" },
];

const MATURITY_STAGES: { key: string; label: string; fill: string }[] = [
  { key: "deploying", label: "deploying", fill: "var(--teal, #5eead4)" },
  { key: "inflecting", label: "inflecting", fill: "#60a5fa" },
  { key: "emerging", label: "emerging", fill: "#a78bfa" },
  { key: "bottlenecked", label: "bottlenecked", fill: "#ef8a57" },
  { key: "maturing", label: "maturing", fill: "#94a3b8" },
];

function safeCount(record: Record<string, number>, key: string): number {
  const value = record?.[key];
  return typeof value === "number" && Number.isFinite(value) && value > 0 ? value : 0;
}

function truncateLabel(text: string, maxChars: number): string {
  if (text.length <= maxChars) return text;
  return `${text.slice(0, maxChars - 1).trimEnd()}…`;
}

const cardStyle: React.CSSProperties = {
  borderRadius: "10px",
  border: "1px solid var(--border, var(--line, #293341))",
  background: "rgba(19, 26, 38, 0.92)",
  padding: "16px 18px",
  display: "flex",
  flexDirection: "column",
  gap: "12px",
};

const eyebrowStyle: React.CSSProperties = {
  fontFamily: "ui-monospace, Consolas, monospace",
  fontSize: "10.5px",
  letterSpacing: "0.08em",
  color: "var(--teal, #5eead4)",
  textTransform: "uppercase",
  fontWeight: 700,
};

const titleStyle: React.CSSProperties = {
  margin: "2px 0 0",
  fontSize: "15px",
  fontWeight: 600,
  color: "#e6edf5",
};

const subtitleStyle: React.CSSProperties = {
  margin: "2px 0 0",
  fontSize: "12.5px",
  color: "var(--muted, #a2afbe)",
};

function LimitDistributionChart({
  courseLimitCounts,
  frontierLimitCounts,
}: {
  courseLimitCounts: Record<string, number>;
  frontierLimitCounts: Record<string, number>;
}) {
  const rows = FUNDAMENTAL_LIMITS.map((item) => ({
    ...item,
    course: safeCount(courseLimitCounts, item.key),
    frontier: safeCount(frontierLimitCounts, item.key),
  }));

  const maxVal = Math.max(
    1,
    ...rows.flatMap((r) => [r.course, r.frontier])
  );

  const labelWidth = 156;
  const chartLeft = labelWidth + 10;
  const chartWidth = 340;
  const svgWidth = chartLeft + chartWidth + 46;
  const rowHeight = 40;
  const topPad = 14;
  const svgHeight = topPad + rows.length * rowHeight + 24;

  const ticks = [0, Math.round(maxVal * 0.5), maxVal];

  return (
    <section data-testid="chart-limit-distribution" style={cardStyle}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: "12px", flexWrap: "wrap" }}>
        <div>
          <div style={eyebrowStyle}>Chart 01 · Fundamental Limits</div>
          <h3 style={titleStyle}>6-Fundamental-Limit Distribution</h3>
          <p style={subtitleStyle}>
            Paired comparison of Course Concepts against Frontier Subtopics across all six limits.
          </p>
        </div>
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: "14px",
            fontFamily: "ui-monospace, Consolas, monospace",
            fontSize: "11px",
            color: "var(--muted, #a2afbe)",
          }}
        >
          <span style={{ display: "inline-flex", alignItems: "center", gap: "6px" }}>
            <span style={{ width: "10px", height: "10px", borderRadius: "2px", background: "var(--teal, #5eead4)", display: "inline-block" }} />
            Course Concepts
          </span>
          <span style={{ display: "inline-flex", alignItems: "center", gap: "6px" }}>
            <span style={{ width: "10px", height: "10px", borderRadius: "2px", background: "#ef8a57", display: "inline-block" }} />
            Frontier Subtopics
          </span>
        </div>
      </div>

      <svg
        viewBox={`0 0 ${svgWidth} ${svgHeight}`}
        role="img"
        aria-label="6-Fundamental-Limit Distribution comparing Course Concepts and Frontier Subtopics"
        style={{ width: "100%", height: "auto", display: "block" }}
      >
        <title>6-Fundamental-Limit Distribution: Course Concepts vs. Frontier Subtopics</title>

        {/* Vertical grid lines */}
        {ticks.map((tick, idx) => {
          const x = chartLeft + (tick / maxVal) * chartWidth;
          return (
            <g key={idx}>
              <line
                x1={x}
                y1={topPad - 4}
                x2={x}
                y2={svgHeight - 20}
                stroke="var(--border, var(--line, #293341))"
                strokeWidth="1"
                strokeDasharray={tick === 0 ? undefined : "3 3"}
              />
              <text
                x={x}
                y={svgHeight - 6}
                textAnchor="middle"
                fill="var(--muted, #a2afbe)"
                fontSize="10"
                fontFamily="ui-monospace, Consolas, monospace"
              >
                {tick}
              </text>
            </g>
          );
        })}

        {/* Paired horizontal bars */}
        {rows.map((row, idx) => {
          const yBase = topPad + idx * rowHeight;
          const courseBarW = Math.max(row.course > 0 ? 3 : 0, (row.course / maxVal) * chartWidth);
          const frontierBarW = Math.max(row.frontier > 0 ? 3 : 0, (row.frontier / maxVal) * chartWidth);

          return (
            <g key={row.key}>
              <text
                x={labelWidth}
                y={yBase + 18}
                textAnchor="end"
                fill="#e6edf5"
                fontSize="11.5"
                fontFamily="ui-monospace, Consolas, monospace"
              >
                {row.label}
              </text>

              {/* Course Concepts bar */}
              <rect
                x={chartLeft}
                y={yBase + 4}
                width={courseBarW}
                height={11}
                rx="2"
                fill="var(--teal, #5eead4)"
              />
              <text
                x={chartLeft + courseBarW + 6}
                y={yBase + 13}
                fill="var(--teal, #5eead4)"
                fontSize="10"
                fontFamily="ui-monospace, Consolas, monospace"
                fontWeight="700"
              >
                {row.course}
              </text>

              {/* Frontier Subtopics bar */}
              <rect
                x={chartLeft}
                y={yBase + 18}
                width={frontierBarW}
                height={11}
                rx="2"
                fill="#ef8a57"
              />
              <text
                x={chartLeft + frontierBarW + 6}
                y={yBase + 27}
                fill="#ef8a57"
                fontSize="10"
                fontFamily="ui-monospace, Consolas, monospace"
                fontWeight="700"
              >
                {row.frontier}
              </text>
            </g>
          );
        })}
      </svg>
    </section>
  );
}

function MaturityStageChart({
  maturityCounts,
}: {
  maturityCounts: Record<string, number>;
}) {
  const bars = MATURITY_STAGES.map((stage) => ({
    ...stage,
    count: safeCount(maturityCounts, stage.key),
  }));

  const maxVal = Math.max(1, ...bars.map((b) => b.count));
  const svgWidth = 520;
  const svgHeight = 220;
  const padLeft = 36;
  const padRight = 20;
  const padTop = 26;
  const padBottom = 38;
  const plotW = svgWidth - padLeft - padRight;
  const plotH = svgHeight - padTop - padBottom;
  const slotW = plotW / bars.length;
  const barW = Math.min(54, slotW * 0.56);

  const yTicks = [0, Math.round(maxVal * 0.5), maxVal];

  return (
    <section data-testid="chart-maturity-distribution" style={cardStyle}>
      <div>
        <div style={eyebrowStyle}>Chart 02 · Lifecycle Mix</div>
        <h3 style={titleStyle}>Frontier Maturity Stage</h3>
        <p style={subtitleStyle}>
          Distribution of frontier subtopics across deploying, inflecting, emerging, bottlenecked, and maturing stages.
        </p>
      </div>

      <svg
        viewBox={`0 0 ${svgWidth} ${svgHeight}`}
        role="img"
        aria-label="Frontier Maturity Stage distribution bar chart"
        style={{ width: "100%", height: "auto", display: "block" }}
      >
        <title>Frontier Maturity Stage Distribution</title>

        {/* Horizontal gridlines */}
        {yTicks.map((tick, idx) => {
          const y = padTop + plotH - (tick / maxVal) * plotH;
          return (
            <g key={idx}>
              <line
                x1={padLeft}
                y1={y}
                x2={svgWidth - padRight}
                y2={y}
                stroke="var(--border, var(--line, #293341))"
                strokeWidth="1"
                strokeDasharray={tick === 0 ? undefined : "3 3"}
              />
              <text
                x={padLeft - 8}
                y={y + 3.5}
                textAnchor="end"
                fill="var(--muted, #a2afbe)"
                fontSize="10"
                fontFamily="ui-monospace, Consolas, monospace"
              >
                {tick}
              </text>
            </g>
          );
        })}

        {/* Vertical bars */}
        {bars.map((bar, idx) => {
          const cx = padLeft + idx * slotW + slotW / 2;
          const h = Math.max(bar.count > 0 ? 3 : 0, (bar.count / maxVal) * plotH);
          const y = padTop + plotH - h;

          return (
            <g key={bar.key}>
              <rect
                x={cx - barW / 2}
                y={y}
                width={barW}
                height={h}
                rx="3"
                fill={bar.fill}
              />
              <text
                x={cx}
                y={y - 7}
                textAnchor="middle"
                fill="#e6edf5"
                fontSize="11"
                fontFamily="ui-monospace, Consolas, monospace"
                fontWeight="700"
              >
                {bar.count}
              </text>
              <text
                x={cx}
                y={padTop + plotH + 18}
                textAnchor="middle"
                fill="var(--muted, #a2afbe)"
                fontSize="10.5"
                fontFamily="ui-monospace, Consolas, monospace"
              >
                {bar.label}
              </text>
            </g>
          );
        })}
      </svg>
    </section>
  );
}

function TopicBreadthChart({
  topics,
}: {
  topics: { id: string; title: string; subtopicCount: number }[];
}) {
  const ranked = [...(topics || [])]
    .sort((a, b) => b.subtopicCount - a.subtopicCount || a.title.localeCompare(b.title))
    .slice(0, 20);

  const maxVal = Math.max(1, ...ranked.map((t) => t.subtopicCount));
  const labelWidth = 220;
  const chartLeft = labelWidth + 12;
  const chartWidth = 280;
  const svgWidth = chartLeft + chartWidth + 44;
  const rowHeight = 24;
  const topPad = 10;
  const svgHeight = Math.max(80, topPad + ranked.length * rowHeight + 22);

  return (
    <section data-testid="chart-topic-breadth" style={cardStyle}>
      <div>
        <div style={eyebrowStyle}>Chart 03 · Topic Coverage</div>
        <h3 style={titleStyle}>Top Topics Breadth</h3>
        <p style={subtitleStyle}>
          Frontier topics ranked by tracked subtopic count (top {ranked.length || 0}).
        </p>
      </div>

      {ranked.length === 0 ? (
        <p style={{ margin: 0, fontSize: "12.5px", color: "var(--muted, #a2afbe)" }}>
          No topics available to chart.
        </p>
      ) : (
        <svg
          viewBox={`0 0 ${svgWidth} ${svgHeight}`}
          role="img"
          aria-label="Top Topics Breadth ranked horizontal bar chart"
          style={{ width: "100%", height: "auto", display: "block" }}
        >
          <title>Top Frontier Topics Ranked by Subtopic Count</title>

          {/* Baseline axis */}
          <line
            x1={chartLeft}
            y1={topPad - 2}
            x2={chartLeft}
            y2={svgHeight - 16}
            stroke="var(--border, var(--line, #293341))"
            strokeWidth="1"
          />

          {ranked.map((topic, idx) => {
            const y = topPad + idx * rowHeight;
            const barW = Math.max(
              topic.subtopicCount > 0 ? 4 : 0,
              (topic.subtopicCount / maxVal) * chartWidth
            );
            const isTopThree = idx < 3;

            return (
              <g key={topic.id}>
                <title>{`${topic.title}: ${topic.subtopicCount} subtopics`}</title>
                <text
                  x={10}
                  y={y + 14}
                  fill="var(--muted, #a2afbe)"
                  fontSize="10"
                  fontFamily="ui-monospace, Consolas, monospace"
                >
                  {String(idx + 1).padStart(2, "0")}
                </text>
                <text
                  x={labelWidth}
                  y={y + 14}
                  textAnchor="end"
                  fill="#e6edf5"
                  fontSize="11"
                  fontFamily="ui-monospace, Consolas, monospace"
                >
                  {truncateLabel(topic.title, 28)}
                </text>
                <rect
                  x={chartLeft}
                  y={y + 4}
                  width={barW}
                  height={13}
                  rx="2.5"
                  fill={isTopThree ? "#ef8a57" : "var(--teal, #5eead4)"}
                  fillOpacity={isTopThree ? 0.95 : 0.85}
                />
                <text
                  x={chartLeft + barW + 7}
                  y={y + 14}
                  fill={isTopThree ? "#ef8a57" : "var(--teal, #5eead4)"}
                  fontSize="10.5"
                  fontFamily="ui-monospace, Consolas, monospace"
                  fontWeight="700"
                >
                  {topic.subtopicCount}
                </text>
              </g>
            );
          })}
        </svg>
      )}
    </section>
  );
}

export function ConferenceCharts({
  courseLimitCounts,
  frontierLimitCounts,
  maturityCounts,
  topics,
}: ConferenceChartsProps) {
  return (
    <div
      style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))",
        gap: "16px",
        width: "100%",
      }}
    >
      <LimitDistributionChart
        courseLimitCounts={courseLimitCounts}
        frontierLimitCounts={frontierLimitCounts}
      />
      <MaturityStageChart maturityCounts={maturityCounts} />
      <div style={{ gridColumn: "1 / -1" }}>
        <TopicBreadthChart topics={topics} />
      </div>
    </div>
  );
}
