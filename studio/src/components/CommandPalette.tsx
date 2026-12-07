import { useEffect, useMemo, useRef, useState } from "react";
import { Search, X } from "lucide-react";
import type { ConceptRecord, RepoRecord } from "../types";

type Props = {
  open: boolean;
  onClose: () => void;
  repos: RepoRecord[];
  concepts: ConceptRecord[];
  onPickRepo: (slug: string) => void;
  onPickConcept: (uid: string) => void;
};

type PaletteEntry =
  | { kind: "repo"; id: string; title: string; detail: string; slug: string }
  | { kind: "concept"; id: string; title: string; detail: string; uid: string };

export function CommandPalette({
  open,
  onClose,
  repos,
  concepts,
  onPickRepo,
  onPickConcept,
}: Props) {
  const [query, setQuery] = useState("");
  const [active, setActive] = useState(0);
  const inputRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    if (open) {
      setQuery("");
      setActive(0);
      setTimeout(() => inputRef.current?.focus(), 20);
    }
  }, [open]);

  const items = useMemo<PaletteEntry[]>(() => {
    const q = query.trim().toLowerCase();
    const repoMatches: PaletteEntry[] = repos
      .filter(
        (r) =>
          !q ||
          r.title.toLowerCase().includes(q) ||
          r.slug.toLowerCase().includes(q) ||
          r.category.toLowerCase().includes(q),
      )
      .slice(0, 6)
      .map((r) => ({
        kind: "repo",
        id: `repo:${r.slug}`,
        title: r.title,
        detail: `${r.category} · ${r.concept_count} briefs · ${r.lab_count} labs`,
        slug: r.slug,
      }));

    const conceptMatches: PaletteEntry[] = concepts
      .filter(
        (c) =>
          !q ||
          c.title.toLowerCase().includes(q) ||
          c.repo_title.toLowerCase().includes(q) ||
          c.fundamental_limit.includes(q),
      )
      .slice(0, 14)
      .map((c) => ({
        kind: "concept",
        id: `concept:${c.uid}`,
        title: c.title,
        detail: `${c.repo_title} · ${c.fundamental_limit}`,
        uid: c.uid,
      }));

    return [...repoMatches, ...conceptMatches];
  }, [repos, concepts, query]);

  function activate(entry: PaletteEntry) {
    if (entry.kind === "repo") {
      onPickRepo(entry.slug);
    } else {
      onPickConcept(entry.uid);
    }
    onClose();
  }

  if (!open) return null;

  return (
    <div
      className="sd-os-backdrop"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div
        className="sd-os-modal"
        role="dialog"
        aria-modal="true"
        aria-label="Cross-course command palette"
      >
        <div className="sd-os-modal__head">
          <Search size={18} aria-hidden="true" />
          <input
            ref={inputRef}
            type="text"
            placeholder="Jump to any of 39 courses, 634 concepts, or 6 limits..."
            value={query}
            onChange={(e) => {
              setQuery(e.target.value);
              setActive(0);
            }}
            onKeyDown={(e) => {
              if (e.key === "Escape") {
                e.preventDefault();
                onClose();
              } else if (e.key === "ArrowDown") {
                e.preventDefault();
                setActive((prev) => Math.min(prev + 1, Math.max(0, items.length - 1)));
              } else if (e.key === "ArrowUp") {
                e.preventDefault();
                setActive((prev) => Math.max(0, prev - 1));
              } else if (e.key === "Enter" && items[active]) {
                e.preventDefault();
                activate(items[active]);
              }
            }}
          />
          <button
            type="button"
            className="sd-os-pill"
            aria-label="Close command palette"
            onClick={onClose}
          >
            <X size={14} />
          </button>
        </div>

        <div className="sd-os-modal__list" role="listbox">
          {items.map((item, idx) => (
            <button
              key={item.id}
              type="button"
              role="option"
              aria-selected={idx === active}
              className="sd-os-modal__row"
              onMouseEnter={() => setActive(idx)}
              onClick={() => activate(item)}
            >
              <div>
                <div style={{ fontWeight: 600, fontSize: "14px" }}>{item.title}</div>
                <div className="sd-os-muted" style={{ fontSize: "12px" }}>
                  {item.detail}
                </div>
              </div>
              <span className="sd-os-code">{item.kind === "repo" ? "Course" : "Brief"}</span>
            </button>
          ))}
          {items.length === 0 && (
            <p className="sd-os-muted" style={{ padding: "14px" }}>
              No matching courses or briefs.
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
