"use client";

import React from "react";

function renderInline(text: string): React.ReactNode[] {
  const tokens = text.split(/(\*\*[^*]+\*\*|`[^`]+`)/g);
  return tokens.map((tok, i) => {
    if (tok.startsWith("**") && tok.endsWith("**") && tok.length > 4) {
      return <strong key={i}>{tok.slice(2, -2)}</strong>;
    }
    if (tok.startsWith("`") && tok.endsWith("`") && tok.length > 2) {
      return <code key={i}>{tok.slice(1, -1)}</code>;
    }
    return <React.Fragment key={i}>{tok}</React.Fragment>;
  });
}

export default function EditorialMarkdown({ markdown }: { markdown: string }) {
  const lines = markdown.split(/\r?\n/);
  const blocks: React.ReactNode[] = [];
  let listItems: string[] = [];

  const flushList = (keyPrefix: string) => {
    if (!listItems.length) return;
    blocks.push(
      <ul key={`${keyPrefix}-ul`} className="sd-md-list">
        {listItems.map((li, idx) => (
          <li key={idx}>{renderInline(li)}</li>
        ))}
      </ul>,
    );
    listItems = [];
  };

  lines.forEach((raw, idx) => {
    const line = raw.trim();
    if (!line) {
      flushList(`b-${idx}`);
      return;
    }
    if (line === "---") {
      flushList(`hr-${idx}`);
      blocks.push(<hr key={`hr-${idx}`} className="sd-md-hr" />);
      return;
    }
    if (line.startsWith("- ") || line.startsWith("* ")) {
      listItems.push(line.slice(2));
      return;
    }
    flushList(`t-${idx}`);
    if (line.startsWith("### ")) {
      blocks.push(<h4 key={`h4-${idx}`} className="sd-md-h4">{renderInline(line.slice(4))}</h4>);
    } else if (line.startsWith("## ")) {
      blocks.push(<h3 key={`h3-${idx}`} className="sd-md-h3">{renderInline(line.slice(3))}</h3>);
    } else if (line.startsWith("# ")) {
      blocks.push(<h2 key={`h2-${idx}`} className="sd-md-h2">{renderInline(line.slice(2))}</h2>);
    } else if (line.startsWith("> ")) {
      blocks.push(<blockquote key={`bq-${idx}`} className="sd-md-quote">{renderInline(line.slice(2))}</blockquote>);
    } else {
      blocks.push(<p key={`p-${idx}`} className="sd-md-p">{renderInline(line)}</p>);
    }
  });
  flushList("end");

  return (
    <div className="sd-editorial-prose" data-testid="editorial-markdown">
      {blocks}
    </div>
  );
}
