import { S as f, c as d, G as _ } from "./words-TLrjDgDv.js";
const g = "1.0", y = /* @__PURE__ */ new Set([...Object.keys(f), ...Object.keys(d)]), h = new Set(Object.keys(d)), i = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"), v = (s) => s in d;
function m(s) {
  return v(s.tag) ? d[s.tag] : s.tagWord ?? f[s.tag];
}
function r(s) {
  return s.value === null || s.value === "" ? d[s.missingKind ?? "notRecorded"] : s.unit ? s.unit === "%" ? `${s.value}%` : `${s.value} ${s.unit}` : s.value;
}
function R(s) {
  const e = [];
  if (!s || typeof s != "object") return { ok: !1, errors: ["Record must be an object."] };
  const n = s;
  return n.schemaVersion !== g && e.push(`schemaVersion must be "${g}".`), (typeof n.id != "string" || !n.id.trim()) && e.push("id must be a non-empty string."), (typeof n.revision != "string" || !n.revision.trim()) && e.push("revision must be a non-empty string."), (typeof n.claim != "string" || !n.claim.trim()) && e.push("claim must be a non-empty string."), (typeof n.entity != "string" || !n.entity.trim()) && e.push("entity must be a non-empty string."), n.value !== null && typeof n.value != "string" && e.push("value must be a string or null."), (typeof n.tag != "string" || !y.has(n.tag)) && e.push("tag must be a valid kit StatusKind or AbsenceKind."), (typeof n.doesNotShow != "string" || !n.doesNotShow.trim()) && e.push("doesNotShow must be a non-empty string."), n.missingKind !== void 0 && (typeof n.missingKind != "string" || !h.has(n.missingKind)) && e.push("missingKind must be a valid AbsenceKind."), n.missing !== void 0 && (Array.isArray(n.missing) ? n.missing.forEach((o, c) => {
    const t = o;
    (!t || typeof t.kind != "string" || !h.has(t.kind) || typeof t.what != "string" || !t.what.trim()) && e.push(`missing[${c}] must have a valid AbsenceKind and non-empty what.`);
  }) : e.push("missing must be an array.")), e.length ? { ok: !1, errors: e } : { ok: !0, record: s };
}
function A(s, e) {
  return s.filter((n) => n.sourceRevision === e);
}
function C(s, e) {
  const n = [], o = ["value", "unit", "conditions", "tag", "claim", "source", "sourceRevision", "doesNotShow", "wouldChange", "withdrawn"];
  for (const a of o) {
    const u = s[a] === null || s[a] === void 0 ? "" : String(s[a]), l = e[a] === null || e[a] === void 0 ? "" : String(e[a]);
    u !== l && n.push({ field: a, before: u || d.notStated, after: l || d.notStated });
  }
  const c = n.some((a) => ["value", "unit", "conditions", "source", "sourceRevision"].includes(a.field)), t = n.some((a) => ["tag", "claim", "doesNotShow", "wouldChange"].includes(a.field)), p = e.withdrawn && !s.withdrawn ? "withdrawn" : c && t ? "both" : c ? "source" : t ? "interpretation" : "unchanged";
  return { id: e.id, fromRevision: s.revision, toRevision: e.revision, kind: p, changes: n };
}
function b(s) {
  var n;
  return (n = s.missing) != null && n.length ? `<ul class="sd-card__slots" aria-label="Known gaps">${s.missing.map((o) => `<li><span class="sd-gap sd-gap--${i(o.kind)}">${i(d[o.kind])}</span>: ${i(o.what)}</li>`).join("")}</ul>` : "";
}
function k(s, e = {}) {
  const n = e.headingLevel ?? 2, o = m(s), c = v(s.tag) ? `<span class="sd-gap sd-gap--${i(s.tag)}">${i(o)}</span>` : `<span class="sd-tag sd-tag--${i(s.tag)}" data-line="${i(_[s.tag])}">${i(o)}</span>`, t = s.value === null || s.value === "" ? `<div class="sd-card__nofig"><span class="sd-gap sd-gap--${i(s.missingKind ?? "notRecorded")}">${i(r(s))}</span></div>` : `<div class="sd-card__fig">${i(r(s))}</div>`, p = s.source ? s.sourceHref ? `<a class="sd-link" href="${i(s.sourceHref)}">${i(s.source)}</a>` : i(s.source) : `<span class="sd-gap sd-gap--notStated">${i(d.notStated)}</span>`, a = s.sourceRevision ? ` (${i(s.sourceRevision)})` : "", u = s.conditions ? ` · ${i(s.conditions)}` : "", l = s.updated ? `<p class="sd-card__kicker">Updated ${i(s.updated)}${s.was ? ` · ${i(s.was)}` : ""}</p>` : "", $ = s.withdrawn ? `<p class="sd-card__kicker">Withdrawn ${i(s.withdrawn)}</p>` : "", w = s.wouldChange ? `<p class="sd-card__line"><strong>What would change it:</strong> ${i(s.wouldChange)}</p>` : "", S = e.provenance ? `<p class="sd-card__kicker">${i(e.provenance)}</p>` : "";
  return [
    `<article class="sd-card sd-card--finding sd-card--figure" data-evidence-id="${i(s.id)}" data-evidence-rev="${i(s.revision)}"${s.sourceRevision ? ` data-source-rev="${i(s.sourceRevision)}"` : ""}>`,
    $,
    l,
    `<div class="sd-card__top">${c}${s.asOf ? `<span class="sd-card__kicker">As of ${i(s.asOf)}</span>` : ""}</div>`,
    t,
    `<p class="sd-card__measures">${i(s.entity)}${u}</p>`,
    `<h${n} class="sd-card__title">${i(s.claim)}</h${n}>`,
    `<p class="sd-card__line"><strong>Source:</strong> ${p}${a}</p>`,
    w,
    b(s),
    `<div class="sd-card__limit"><span class="sd-card__limitlabel">Does not show</span>${i(s.doesNotShow)}</div>`,
    S,
    "</article>"
  ].filter(Boolean).join("");
}
function N(s, e = {}) {
  return `<section class="sd-print-evidence" data-evidence-id="${i(s.id)}" data-evidence-rev="${i(s.revision)}">${k(s, e)}</section>`;
}
function K(s, e = {}) {
  var c;
  const n = [];
  s.withdrawn && n.push(`Withdrawn ${s.withdrawn}.`), n.push(`${s.claim}`);
  const o = s.value === null || s.value === "" ? `${s.entity}: ${r(s)}.` : `${s.entity}: ${r(s)}${s.conditions ? ` (${s.conditions})` : ""}.`;
  return n.push(o), n.push(`Status: ${m(s)}${s.asOf ? ` as of ${s.asOf}` : ""}.`), n.push(`Source: ${s.source ? `${s.source}${s.sourceRevision ? ` (${s.sourceRevision})` : ""}` : d.notStated}.`), n.push(`Does not show: ${s.doesNotShow}`), s.wouldChange && n.push(`What would change it: ${s.wouldChange}`), (c = s.missing) != null && c.length && n.push(`Known gaps: ${s.missing.map((t) => `${d[t.kind]} — ${t.what}`).join("; ")}.`), e.provenance && n.push(e.provenance), n.join(`
`);
}
export {
  g as E,
  r as a,
  A as b,
  N as c,
  C as d,
  m as e,
  k as f,
  K as r,
  R as v
};
//# sourceMappingURL=evidenceRecord-DSMgI8Ig.js.map
