"use client";

import React from "react";

/** Render inline markdown (**bold**, *italic*, `code`) safely as React nodes. */
export function renderInlineMarkdown(
  text: string,
  darkSurface = false
): React.ReactNode[] {
  const nodes: React.ReactNode[] = [];
  const tokenRe = /(`[^`]+`|\*\*[^*]+\*\*|\*[^*]+\*)/g;
  let lastIndex = 0;
  let match: RegExpExecArray | null;
  let key = 0;

  while ((match = tokenRe.exec(text)) !== null) {
    if (match.index > lastIndex) {
      nodes.push(text.slice(lastIndex, match.index));
    }
    const token = match[0];
    if (token.startsWith("`") && token.endsWith("`")) {
      nodes.push(
        <code
          key={key++}
          style={{
            fontFamily: "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace",
            fontSize: "0.88em",
            padding: "1px 6px",
            borderRadius: "4px",
            background: darkSurface ? "#241C17" : "#EFE6D7",
            border: darkSurface ? "1px solid #7A6352" : "1px solid #DCCFBA",
            color: darkSurface ? "#E3B98F" : "#3A2E26",
          }}
        >
          {token.slice(1, -1)}
        </code>
      );
    } else if (token.startsWith("**") && token.endsWith("**")) {
      nodes.push(
        <strong
          key={key++}
          style={{
            color: darkSurface ? "#FBF8F2" : "#241C17",
            fontWeight: 700,
          }}
        >
          {token.slice(2, -2)}
        </strong>
      );
    } else if (token.startsWith("*") && token.endsWith("*")) {
      nodes.push(<em key={key++}>{token.slice(1, -1)}</em>);
    }
    lastIndex = tokenRe.lastIndex;
  }

  if (lastIndex < text.length) {
    nodes.push(text.slice(lastIndex));
  }
  return nodes;
}

/** Lightweight, zero-dependency Markdown block renderer for Stage Whitepapers. */
export function StageMarkdown({ content }: { content: string }) {
  if (!content.trim()) return null;

  const lines = content.split("\n");
  const blocks: React.ReactNode[] = [];
  let i = 0;
  let bKey = 0;

  while (i < lines.length) {
    const trimmed = lines[i].trim();
    if (!trimmed || trimmed === "---") {
      i += 1;
      continue;
    }

    // Blockquote
    if (trimmed.startsWith(">")) {
      const qLines: string[] = [];
      while (i < lines.length && lines[i].trim().startsWith(">")) {
        qLines.push(lines[i].trim().replace(/^>\s?/, ""));
        i += 1;
      }
      blocks.push(
        <blockquote
          key={bKey++}
          style={{
            margin: "12px 0",
            padding: "11px 15px",
            borderLeft: "3px solid #9B4019",
            background: "#EFE6D7",
            borderRadius: "0 8px 8px 0",
            fontSize: "13.5px",
            lineHeight: 1.62,
            color: "#241C17",
          }}
        >
          {qLines.map((ql, idx) => (
            <div key={idx}>{renderInlineMarkdown(ql)}</div>
          ))}
        </blockquote>
      );
      continue;
    }

    // Markdown table
    if (
      trimmed.startsWith("|") &&
      i + 1 < lines.length &&
      /^\|[\s:\-|]+\|?$/.test(lines[i + 1].trim())
    ) {
      const tLines: string[] = [];
      while (i < lines.length && lines[i].trim().startsWith("|")) {
        tLines.push(lines[i].trim());
        i += 1;
      }
      const headers = tLines[0]
        .replace(/^\||\|$/g, "")
        .split("|")
        .map((c) => c.trim());
      const rows = tLines.slice(2).map((row) =>
        row
          .replace(/^\||\|$/g, "")
          .split("|")
          .map((c) => c.trim())
      );
      blocks.push(
        <div key={bKey++} style={{ overflowX: "auto", margin: "12px 0" }}>
          <table
            style={{
              width: "100%",
              borderCollapse: "collapse",
              fontSize: "13.5px",
              color: "#241C17",
            }}
          >
            <thead>
              <tr style={{ background: "#EFE6D7" }}>
                {headers.map((h, idx) => (
                  <th
                    key={idx}
                    style={{
                      textAlign: "left",
                      padding: "8px 10px",
                      borderBottom: "1px solid #DCCFBA",
                      color: "#3A2E26",
                      fontSize: "11px",
                      fontWeight: 700,
                      textTransform: "uppercase",
                      letterSpacing: "0.06em",
                    }}
                  >
                    {renderInlineMarkdown(h)}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map((r, rIdx) => (
                <tr key={rIdx}>
                  {r.map((cell, cIdx) => (
                    <td
                      key={cIdx}
                      style={{
                        padding: "8px 10px",
                        borderBottom: "1px solid #E6DAC6",
                        verticalAlign: "top",
                        lineHeight: 1.52,
                        color: "#241C17",
                      }}
                    >
                      {renderInlineMarkdown(cell)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      );
      continue;
    }

    // Unordered list
    if (/^[-*+]\s+/.test(trimmed)) {
      const items: string[] = [];
      while (i < lines.length && /^[-*+]\s+/.test(lines[i].trim())) {
        items.push(lines[i].trim().replace(/^[-*+]\s+/, ""));
        i += 1;
      }
      blocks.push(
        <ul
          key={bKey++}
          style={{
            margin: "8px 0 12px",
            paddingLeft: "20px",
            display: "flex",
            flexDirection: "column",
            gap: "7px",
            lineHeight: 1.64,
            color: "#241C17",
          }}
        >
          {items.map((item, idx) => (
            <li key={idx}>{renderInlineMarkdown(item)}</li>
          ))}
        </ul>
      );
      continue;
    }

    // Ordered list
    if (/^\d+\.\s+/.test(trimmed)) {
      const items: string[] = [];
      while (i < lines.length && /^\d+\.\s+/.test(lines[i].trim())) {
        items.push(lines[i].trim().replace(/^\d+\.\s+/, ""));
        i += 1;
      }
      blocks.push(
        <ol
          key={bKey++}
          style={{
            margin: "8px 0 12px",
            paddingLeft: "22px",
            display: "flex",
            flexDirection: "column",
            gap: "7px",
            lineHeight: 1.64,
            color: "#241C17",
          }}
        >
          {items.map((item, idx) => (
            <li key={idx}>{renderInlineMarkdown(item)}</li>
          ))}
        </ol>
      );
      continue;
    }

    // Paragraph
    const pLines: string[] = [];
    while (
      i < lines.length &&
      lines[i].trim() &&
      lines[i].trim() !== "---" &&
      !lines[i].trim().startsWith(">") &&
      !lines[i].trim().startsWith("|") &&
      !/^[-*+]\s+/.test(lines[i].trim()) &&
      !/^\d+\.\s+/.test(lines[i].trim())
    ) {
      pLines.push(lines[i].trim());
      i += 1;
    }
    if (pLines.length) {
      blocks.push(
        <p
          key={bKey++}
          style={{ margin: "0 0 11px", lineHeight: 1.68, color: "#241C17" }}
        >
          {renderInlineMarkdown(pLines.join(" "))}
        </p>
      );
    }
  }

  return <>{blocks}</>;
}
