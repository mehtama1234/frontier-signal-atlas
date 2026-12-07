import { jsxs as g, jsx as s, Fragment as te } from "react/jsx-runtime";
import { useState as K, useRef as De, Fragment as Fe } from "react";
import { I as ee } from "./icons-CT_oB0DN.js";
import { S as Ce } from "./Status-CWRjdk7G.js";
import { B as O } from "./Button-CeTM4X5b.js";
import { D as Ue } from "./Overlays2-KrhuzRLJ.js";
import { S as We } from "./parts-DyFCF6pI.js";
import { u as He } from "./hooks-PCHJpgDi.js";
import { R as n, s as Oe, l as Ge } from "./Markdown-Mb-lMtag.js";
import { u as qe, c as le } from "./utils-DHSPp2Zo.js";
import { S as me } from "./words-TLrjDgDv.js";
import { G as y } from "./grids-words-4QO5S4Xz.js";
function Se(p, r) {
  const l = [];
  for (const i of p.matchAll(/[A-Za-z-]+/g)) {
    const m = i[0].toLowerCase();
    r[m] && l.push({ start: i.index, end: i.index + i[0].length, word: m, tip: r[m] });
  }
  return l;
}
function pe(p, r, l, i) {
  const m = [];
  for (const d of p) {
    if (d.k !== r || d.e <= l || d.s >= i) {
      m.push(d);
      continue;
    }
    d.s < l && m.push({ ...d, e: l }), d.e > i && m.push({ ...d, s: i });
  }
  return m;
}
function ke(p, r, l, i) {
  if (l === i) return p.some((d) => d.k === r && d.s <= l && d.e > l);
  let m = l;
  for (const d of p.filter((w) => w.k === r).sort((w, h) => w.s - h.s)) d.s <= m && d.e > m && (m = d.e);
  return m >= i;
}
function Je(p, r, l, i) {
  const m = ke(p, r, l, i), d = pe(p, r, l, i);
  return m ? d : [...d, { k: r, s: l, e: i }];
}
function Ve(p, r, l) {
  let i = 0;
  for (; i < r.length && i < l.length && r[i] === l[i]; ) i++;
  let m = 0;
  for (; m < r.length - i && m < l.length - i && r[r.length - 1 - m] === l[l.length - 1 - m]; ) m++;
  const d = r.length - m, w = l.length - r.length, h = [];
  for (const a of p) {
    const v = a.s >= d ? a.s + w : a.s > i ? i : a.s, b = a.e >= d ? a.e + w : a.e > i ? Math.max(i, a.e + Math.min(0, w)) : a.e;
    b > v && h.push({ ...a, s: v, e: b });
  }
  return h;
}
function fe(p, r, l) {
  if (r === l) {
    for (const i of p.matchAll(/\S+/g)) if (i.index <= r && i.index + i[0].length >= r) {
      r = i.index, l = i.index + i[0].length;
      break;
    }
  }
  for (; r < l && /\s/.test(p[r]); ) r++;
  for (; l > r && /[\s,.;:!?]/.test(p[l - 1]); ) l--;
  return [r, l];
}
function Ze(p, r, l) {
  const i = p.marks ?? [], m = p.text.slice(0, r).replace(/\s+$/, ""), d = p.text.slice(r).match(/^\s*/)[0].length, w = r + d, h = { ...p, text: m, marks: i.filter((v) => v.s < m.length).map((v) => ({ ...v, e: Math.min(v.e, m.length) })) }, a = { ...p, id: l, text: p.text.slice(w), marks: i.filter((v) => v.e > w).map((v) => ({ ...v, s: Math.max(0, v.s - w), e: v.e - w })) };
  return [h, a];
}
function Qe(p, r) {
  let l = "";
  const i = [], m = /* @__PURE__ */ new Set();
  return p.forEach((d, w) => {
    const h = w === 0 || !l || /\s$/.test(l) || /^\s/.test(d.text) ? "" : " ", a = l.length + h.length;
    l += h + d.text, (d.marks ?? []).forEach((v) => i.push({ ...v, s: v.s + a, e: v.e + a })), (d.cites ?? []).forEach((v) => m.add(v));
  }), { ...p[0], text: l, marks: i, tag: r, cites: [...m].sort((d, w) => d - w) };
}
function Me({ p, avoid: r, check: l, onLinkFocus: i, onLinkBlur: m }) {
  const d = p.marks ?? [], w = l ? Se(p.text, r) : [], h = /* @__PURE__ */ new Set([0, p.text.length]);
  for (const b of d)
    h.add(b.s), h.add(b.e);
  for (const b of w)
    h.add(b.start), h.add(b.end);
  const a = [...h].filter((b) => b >= 0 && b <= p.text.length).sort((b, P) => b - P), v = [];
  for (let b = 0; b < a.length - 1; b++) {
    const P = a[b], B = a[b + 1];
    if (B <= P) continue;
    const V = (z) => d.find((L) => L.k === z && L.s <= P && L.e >= B), D = w.find((z) => z.start <= P && z.end >= B);
    let $ = p.text.slice(P, B);
    D && ($ = /* @__PURE__ */ g("mark", { className: "sd-rt__avoid", title: D.tip, children: [
      $,
      /* @__PURE__ */ g("span", { className: "sd-vh", children: [
        " (",
        y.avoidWord,
        ": ",
        D.tip,
        ")"
      ] })
    ] })), V("i") && ($ = /* @__PURE__ */ s("em", { children: $ })), V("b") && ($ = /* @__PURE__ */ s("strong", { children: $ }));
    const R = V("a");
    R != null && R.href && ($ = /* @__PURE__ */ s("a", { className: "sd-rich__a", href: R.href, onFocus: () => i == null ? void 0 : i(R.href), onBlur: m, "data-s": R.s, children: $ })), v.push(/* @__PURE__ */ s(Fe, { children: $ }, P));
  }
  return /* @__PURE__ */ s(te, { children: v });
}
function ut({ label: p, paragraphs: r, sources: l, avoid: i, onChange: m, defaultMode: d = "edit", className: w }) {
  const h = qe(void 0, "rich"), [a, v] = K(r.map((e) => ({ ...e, marks: e.marks ?? [] }))), [b, P] = K(d), [B, V] = K(!0), [D, $] = K(null), [R, z] = K([0, 0]), [L, W] = K(null), [Te, M] = K(""), [ge, _e] = K(""), [_, E] = K(null), [C, se] = K(null), [re, ve] = K(null), oe = De(null), Le = De(1), Z = (e) => setTimeout(() => {
    var t;
    return (t = typeof document < "u" ? document.getElementById(e) : null) == null ? void 0 : t.focus();
  }, 0), Q = He() === "phone", A = b === "edit", ne = (e) => {
    v(e), m == null || m(e);
  }, S = ((e) => a.findIndex((t) => t.id === e))(D), f = S >= 0 ? a[S] : null, [N, j] = L ? [Math.min(...L), Math.max(...L)] : S >= 0 ? [S, S] : [-1, -1], G = N < 0 ? 0 : j - N + 1, F = (e, t) => {
    Z(`${h}-ta-${e}`), setTimeout(() => {
      const c = typeof document < "u" ? document.getElementById(`${h}-ta-${e}`) : null;
      c == null || c.setSelectionRange(t, t);
    }, 0);
  }, be = (e, t) => {
    const u = a.find((o) => o.id === e).text.length;
    $(e), z([u, u]), E(null), ve(null), F(e, u);
  }, Ee = () => {
    const e = D;
    $(null), W(null), E(null), e && Z(`${h}-ed-${e}`);
  }, X = () => {
    const e = oe.current;
    return e ? [e.selectionStart, e.selectionEnd] : R;
  }, q = (e, t) => ne(a.map((c, u) => u === e ? { ...c, ...t } : c)), ie = (e) => {
    if (!f) return;
    const [t, c] = fe(f.text, ...X());
    if (t === c) {
      M(n.pickWords);
      return;
    }
    const u = ke(f.marks, e, t, c);
    q(S, { marks: Je(f.marks, e, t, c) });
    const o = e === "b" ? "bold" : "italic";
    M(u ? n.removed(o, f.text.slice(t, c)) : n.made(o, f.text.slice(t, c))), setTimeout(() => {
      var k;
      return (k = oe.current) == null ? void 0 : k.setSelectionRange(t, c);
    }, 0);
  }, we = (e) => {
    if (!f) return;
    const [t, c] = e ?? X(), u = f.marks.find((x) => x.k === "a" && x.s <= t && x.e > t), [o, k] = u ? [u.s, u.e] : fe(f.text, t, c);
    if (o === k) {
      M(n.pickWords);
      return;
    }
    E({ s: o, e: k, draft: (u == null ? void 0 : u.href) ?? "https://", had: !!u, err: !1 }), Z(`${h}-lk`);
  }, Ne = () => {
    if (!f || !_) return;
    const e = Oe(_.draft);
    if (!e || e === "https://") {
      E({ ..._, err: !0 }), Z(`${h}-lk`);
      return;
    }
    q(S, { marks: [...pe(f.marks, "a", _.s, _.e), { k: "a", s: _.s, e: _.e, href: e }] }), M(n.linked(f.text.slice(_.s, _.e))), E(null), F(f.id, _.e);
  }, Ae = () => {
    !f || !_ || (q(S, { marks: pe(f.marks, "a", _.s, _.e) }), M(n.unlinked(f.text.slice(_.s, _.e))), E(null), F(f.id, _.e));
  }, de = (e) => {
    if (N < 0) return;
    if (e < 0 && N === 0) {
      M(n.alreadyFirst);
      return;
    }
    if (e > 0 && j === a.length - 1) {
      M(n.alreadyLast);
      return;
    }
    const t = a.slice(), c = t.splice(N, j - N + 1);
    t.splice(N + e, 0, ...c), ne(t), L && W([N + e, j + e]), M(n.moved(j - N + 1, e < 0 ? "up" : "down", N + e + 1, j + e + 1, t.length)), D && F(D, X()[0]);
  }, xe = (e, t) => {
    const c = a[e];
    if (t <= 0 || t >= c.text.length) {
      M(n.splitWhere);
      return;
    }
    const [u, o] = Ze(c, t, `${c.id}-${Le.current++}`), k = a.slice();
    k.splice(e, 1, u, o), ne(k), W(null), M(n.split(e + 1, e + 2)), $(o.id), z([0, 0]), F(o.id, 0);
  }, ae = (e, t, c) => {
    var T;
    const u = a.slice(e, t + 1), o = [...new Set(u.map((I) => I.tag).filter(Boolean))];
    if (c === void 0 && o.length > 1) {
      se({ a: e, z: t, tags: o, choice: Ge(o) });
      return;
    }
    const k = a[e].text.length + (a[e].text && ((T = a[e + 1]) != null && T.text) && !/\s$/.test(a[e].text) ? 1 : 0), x = Qe(u, c ?? o[0]), H = a.slice();
    H.splice(e, t - e + 1, x), ne(H), W(null), se(null), M(n.joined(t - e + 1, e + 1)), $(x.id), F(x.id, k);
  }, Ke = () => {
    G > 1 ? ae(N, j) : N >= 0 && N < a.length - 1 && ae(N, N + 1);
  }, Be = (e) => {
    var u, o, k, x;
    if (!A) return;
    const t = e.ctrlKey || e.metaKey, c = e.key.toLowerCase();
    if (t && c === "k" && !f) {
      const H = (o = (u = e.target).closest) == null ? void 0 : o.call(u, "a[data-s]"), T = (x = (k = e.target).closest) == null ? void 0 : x.call(k, "[data-pid]");
      if (H && T) {
        e.preventDefault();
        const I = T.getAttribute("data-pid"), Y = a.find((ce) => ce.id === I).marks.find((ce) => ce.k === "a" && ce.s === Number(H.getAttribute("data-s")));
        $(I), z([Y.s, Y.e]), E({ s: Y.s, e: Y.e, draft: Y.href ?? "https://", had: !0, err: !1 }), Z(`${h}-lk`);
      }
    }
  }, ze = (e, t) => {
    const c = e.currentTarget, u = e.ctrlKey || e.metaKey, o = e.key, [k, x] = [c.selectionStart, c.selectionEnd], H = c.value.length;
    if (u && (o === "b" || o === "B"))
      e.preventDefault(), ie("b");
    else if (u && (o === "i" || o === "I"))
      e.preventDefault(), ie("i");
    else if (u && (o === "k" || o === "K"))
      e.preventDefault(), we([k, x]);
    else if (e.altKey && (o === "ArrowUp" || o === "ArrowDown"))
      e.preventDefault(), de(o === "ArrowUp" ? -1 : 1);
    else if (e.shiftKey && o === "ArrowDown" && x === H && t < a.length - 1) {
      e.preventDefault();
      const T = L ?? [t, t], I = Math.min(a.length - 1, T[1] + 1);
      W([T[0], I]), M(n.pickedN(Math.abs(I - T[0]) + 1));
    } else if (e.shiftKey && o === "ArrowUp" && k === 0 && t > 0) {
      e.preventDefault();
      const T = L ?? [t, t], I = Math.max(0, T[1] - 1);
      W([T[0], I]), M(n.pickedN(Math.abs(I - T[0]) + 1));
    } else o === "Enter" && !e.shiftKey && !u ? (e.preventDefault(), xe(t, k)) : o === "Backspace" && k === 0 && x === 0 && t > 0 ? (e.preventDefault(), ae(t - 1, t)) : o === "Escape" && (e.preventDefault(), _ ? E(null) : L ? (W(null), M(n.pickCleared)) : Ee());
  }, he = B ? a.flatMap((e, t) => Se(e.text, i).map((c) => ({ ...c, at: t + 1 }))) : [], je = a.reduce((e, t) => e + t.text.split(/\s+/).filter(Boolean).length, 0), [Ie, Pe] = R, J = f ? fe(f.text, Ie, Pe) : [0, 0], ue = (e) => !!f && J[0] !== J[1] && ke(f.marks, e, J[0], J[1]), U = (e) => e.preventDefault(), ye = (e) => /* @__PURE__ */ g("div", { className: le("sd-rich__tools", e && "is-bar"), role: "toolbar", "aria-label": e ? n.selectionBar : y.toolbarFor(S + 1), children: [
    /* @__PURE__ */ s("button", { type: "button", className: "sd-rich__tb", "aria-label": n.bold, "aria-pressed": ue("b"), onMouseDown: U, onClick: () => ie("b"), children: /* @__PURE__ */ s("b", { "aria-hidden": "true", children: "B" }) }),
    /* @__PURE__ */ s("button", { type: "button", className: "sd-rich__tb", "aria-label": n.italic, "aria-pressed": ue("i"), onMouseDown: U, onClick: () => ie("i"), children: /* @__PURE__ */ s("i", { "aria-hidden": "true", children: "I" }) }),
    /* @__PURE__ */ s("button", { type: "button", className: "sd-rich__tb", "aria-label": n.link, "aria-pressed": ue("a"), onMouseDown: U, onClick: () => we(), children: /* @__PURE__ */ s(ee, { name: "link", size: 18 }) }),
    /* @__PURE__ */ s("label", { className: "sd-rich__tl", htmlFor: `${h}-tag${e ? "b" : ""}`, children: e ? n.tag : y.statusTag }),
    /* @__PURE__ */ g("select", { id: `${h}-tag${e ? "b" : ""}`, className: "sd-input sd-rich__sel", value: (f == null ? void 0 : f.tag) ?? "", onChange: (t) => q(S, { tag: t.target.value || void 0 }), children: [
      /* @__PURE__ */ s("option", { value: "", children: y.noTag }),
      Object.keys(me).map((t) => /* @__PURE__ */ s("option", { value: t, children: me[t] }, t))
    ] }),
    e ? /* @__PURE__ */ s("button", { type: "button", className: "sd-rich__tb is-wide", onMouseDown: U, onClick: () => {
      var u;
      const [t, c] = X();
      (u = navigator.clipboard) == null || u.writeText(f.text.slice(t, c)).catch(() => {
      });
    }, children: n.copy }) : /* @__PURE__ */ g(te, { children: [
      /* @__PURE__ */ s("label", { className: "sd-rich__tl", htmlFor: `${h}-cite`, children: y.cite }),
      /* @__PURE__ */ g("select", { id: `${h}-cite`, className: "sd-input sd-rich__sel", value: "", onChange: (t) => {
        const c = Number(t.target.value);
        c && f && q(S, { cites: [.../* @__PURE__ */ new Set([...f.cites ?? [], c])].sort((u, o) => u - o) });
      }, children: [
        /* @__PURE__ */ s("option", { value: "", children: y.citeSource }),
        l.map((t, c) => /* @__PURE__ */ g("option", { value: c + 1, children: [
          "[",
          c + 1,
          "] ",
          t
        ] }, t))
      ] })
    ] })
  ] }), $e = /* @__PURE__ */ g("div", { className: "sd-rich__acts", role: "group", "aria-label": N < 0 ? n.nothingPicked : G > 1 ? n.pickedN(G).split(".")[0] : n.paragraphOf(N + 1, a.length), children: [
    /* @__PURE__ */ s(O, { variant: "secondary", size: "sm", onMouseDown: U, disabled: N <= 0, onClick: () => de(-1), children: n.moveUp }),
    /* @__PURE__ */ s(O, { variant: "secondary", size: "sm", onMouseDown: U, disabled: N < 0 || j >= a.length - 1, onClick: () => de(1), children: n.moveDown }),
    /* @__PURE__ */ s(O, { variant: "secondary", size: "sm", onMouseDown: U, disabled: S < 0 || G > 1, onClick: () => xe(S, X()[0]), children: n.splitHere }),
    /* @__PURE__ */ s(O, { variant: "secondary", size: "sm", onMouseDown: U, disabled: N < 0 || G === 1 && j >= a.length - 1, onClick: Ke, children: G > 1 ? n.joinPicked : n.joinNext })
  ] }), Re = !!f && J[0] !== J[1];
  return /* @__PURE__ */ g("div", { className: le("sd-rich", `is-${b}`, w), onKeyDown: Be, children: [
    /* @__PURE__ */ g("div", { className: "sd-rich__bar", children: [
      /* @__PURE__ */ s(We, { label: y.mode, value: b, options: [{ value: "edit", label: y.modes.edit }, { value: "read", label: y.modes.read }], onChange: (e) => {
        P(e), $(null), W(null), E(null);
      } }),
      A && /* @__PURE__ */ g("label", { className: "sd-rich__check", children: [
        /* @__PURE__ */ s("input", { className: "sd-check__box", type: "checkbox", checked: B, onChange: (e) => V(e.target.checked) }),
        " ",
        y.plainCheck
      ] })
    ] }),
    A && f && !Q && ye(!1),
    A && f && !Q && $e,
    _ && f && /* @__PURE__ */ g("div", { className: "sd-rich__link", children: [
      /* @__PURE__ */ s("label", { className: "sd-rich__tl", htmlFor: `${h}-lk`, children: n.linkTo(f.text.slice(_.s, _.e)) }),
      /* @__PURE__ */ s(
        "input",
        {
          id: `${h}-lk`,
          className: le("sd-input", _.err && "is-invalid"),
          type: "url",
          value: _.draft,
          "aria-invalid": _.err || void 0,
          "aria-describedby": _.err ? `${h}-lke` : void 0,
          onChange: (e) => E({ ..._, draft: e.target.value, err: !1 }),
          onKeyDown: (e) => {
            e.key === "Enter" && (e.preventDefault(), Ne()), e.key === "Escape" && (e.preventDefault(), e.stopPropagation(), E(null), F(f.id, _.e));
          }
        }
      ),
      /* @__PURE__ */ g("div", { className: "sd-rich__linkacts", children: [
        /* @__PURE__ */ s(O, { variant: "primary", size: "sm", onClick: Ne, children: _.had ? n.saveLink : n.addLink }),
        /* @__PURE__ */ s(O, { variant: "secondary", size: "sm", onClick: () => {
          E(null), F(f.id, _.e);
        }, children: n.leaveUnlinked }),
        _.had && /* @__PURE__ */ s(O, { variant: "quiet", size: "sm", onClick: Ae, children: n.removeLink })
      ] }),
      _.err && /* @__PURE__ */ g("p", { className: "sd-field__error", id: `${h}-lke`, role: "alert", children: [
        /* @__PURE__ */ s(ee, { name: "alert", size: 16 }),
        n.badLink.what,
        " ",
        n.badLink.fix
      ] })
    ] }),
    /* @__PURE__ */ s("article", { className: "sd-rich__body", "aria-label": p, children: a.map((e, t) => {
      var o;
      const c = !!L && t >= N && t <= j, u = /* @__PURE__ */ g(te, { children: [
        (o = e.cites) == null ? void 0 : o.map((k) => /* @__PURE__ */ g("sup", { className: "sd-rt__cite", children: [
          "[",
          k,
          "]",
          /* @__PURE__ */ g("span", { className: "sd-vh", children: [
            " ",
            l[k - 1]
          ] })
        ] }, k)),
        e.tag && /* @__PURE__ */ g(te, { children: [
          " ",
          /* @__PURE__ */ s(Ce, { kind: e.tag })
        ] })
      ] });
      return /* @__PURE__ */ g("div", { "data-pid": e.id, className: le("sd-rich__row", c && "is-picked", D === e.id && "is-active"), children: [
        /* @__PURE__ */ s("span", { className: "sd-rich__gut", "aria-hidden": "true", children: c ? /* @__PURE__ */ s(ee, { name: "check", size: 16 }) : t + 1 }),
        /* @__PURE__ */ s("div", { className: "sd-rich__cell", children: A && D === e.id ? /* @__PURE__ */ g(te, { children: [
          Q && Re && ye(!0),
          /* @__PURE__ */ g("label", { className: "sd-vh", htmlFor: `${h}-ta-${e.id}`, children: [
            n.paragraphOf(t + 1, a.length),
            c ? `, ${n.picked}` : ""
          ] }),
          /* @__PURE__ */ s(
            "textarea",
            {
              id: `${h}-ta-${e.id}`,
              ref: oe,
              className: "sd-input sd-rich__ta",
              value: e.text,
              rows: 3,
              "aria-describedby": `${h}-hint`,
              onChange: (k) => {
                const x = k.target.value;
                q(t, { text: x, marks: Ve(e.marks, e.text, x) }), z([k.target.selectionStart, k.target.selectionEnd]);
              },
              onSelect: (k) => z([k.currentTarget.selectionStart, k.currentTarget.selectionEnd]),
              onKeyDown: (k) => ze(k, t)
            }
          ),
          /* @__PURE__ */ g("p", { className: "sd-rich__shows", children: [
            /* @__PURE__ */ s("span", { className: "sd-rich__showsl", children: n.showsAs }),
            " ",
            /* @__PURE__ */ s(Me, { p: e, avoid: i, check: B }),
            u
          ] })
        ] }) : /* @__PURE__ */ g("p", { className: "sd-rich__p", onClick: (k) => {
          A && !k.target.closest("a") && be(e.id);
        }, children: [
          /* @__PURE__ */ s(Me, { p: e, avoid: i, check: A && B, onLinkFocus: _e, onLinkBlur: () => _e("") }),
          u
        ] }) }),
        A && D !== e.id && /* @__PURE__ */ g("button", { id: `${h}-ed-${e.id}`, type: "button", className: "sd-rich__edit", onClick: () => be(e.id), children: [
          /* @__PURE__ */ s(ee, { name: "edit", size: 16 }),
          /* @__PURE__ */ g("span", { className: "sd-vh", children: [
            y.edit,
            " ",
            y.paragraphN(t + 1)
          ] })
        ] }),
        A && D === e.id && Q && /* @__PURE__ */ s("span", { className: "sd-rich__more", children: /* @__PURE__ */ s("button", { type: "button", className: "sd-rich__tb", "aria-label": n.more(t + 1), "aria-expanded": re === e.id, onMouseDown: U, onClick: () => ve(re === e.id ? null : e.id), children: /* @__PURE__ */ s(ee, { name: "more", size: 18 }) }) }),
        A && Q && re === e.id && D === e.id && /* @__PURE__ */ s("div", { className: "sd-rich__menu", children: $e })
      ] }, e.id);
    }) }),
    ge && /* @__PURE__ */ g("p", { className: "sd-rich__dest", role: "status", children: [
      /* @__PURE__ */ s("b", { children: n.linkGoesTo }),
      " ",
      ge,
      " ",
      /* @__PURE__ */ g("span", { className: "sd-rich__desth", children: [
        "· ",
        n.linkHow
      ] })
    ] }),
    /* @__PURE__ */ s("p", { className: "sd-vh", id: `${h}-hint`, children: n.editHint }),
    /* @__PURE__ */ s("p", { className: "sd-rich__msg", role: "status", children: Te }),
    /* @__PURE__ */ g("p", { className: "sd-rich__status", role: "status", children: [
      y.wordCount(je),
      " · ",
      A && B ? he.length ? `${y.toChange(he.length)}: ${he.map((e) => `"${e.word}" (${y.paragraphN(e.at).toLowerCase()})`).join(", ")}` : y.plainOk : y.modeNote[b]
    ] }),
    /* @__PURE__ */ g("details", { className: "sd-rich__keys", children: [
      /* @__PURE__ */ s("summary", { children: n.shortcuts }),
      /* @__PURE__ */ s("dl", { children: n.keyList.map(([e, t]) => /* @__PURE__ */ g("div", { children: [
        /* @__PURE__ */ s("dt", { children: /* @__PURE__ */ s("kbd", { children: e }) }),
        /* @__PURE__ */ s("dd", { children: t })
      ] }, e)) })
    ] }),
    /* @__PURE__ */ g(
      Ue,
      {
        open: !!C,
        title: n.whichTag,
        keepLabel: n.keepApart,
        confirmLabel: C ? n.joinWith(me[C.choice]) : "",
        tone: "primary",
        onKeep: () => {
          const e = C == null ? void 0 : C.a;
          se(null), e !== void 0 && D && F(D, 0);
        },
        onConfirm: () => C && ae(C.a, C.z, C.choice),
        children: [
          /* @__PURE__ */ s("p", { children: n.whichTagBody }),
          /* @__PURE__ */ g("fieldset", { className: "sd-rich__pickTag", children: [
            /* @__PURE__ */ s("legend", { className: "sd-vh", children: n.whichTag }),
            C == null ? void 0 : C.tags.map((e) => /* @__PURE__ */ g("label", { className: "sd-rich__radio", children: [
              /* @__PURE__ */ s("input", { className: "sd-check__box sd-radio", type: "radio", name: `${h}-jt`, checked: C.choice === e, onChange: () => se({ ...C, choice: e }) }),
              " ",
              /* @__PURE__ */ s(Ce, { kind: e })
            ] }, e))
          ] })
        ]
      }
    )
  ] });
}
export {
  ut as R,
  Ze as a,
  pe as c,
  ke as h,
  Qe as j,
  Ve as s,
  Je as t,
  fe as w
};
//# sourceMappingURL=RichText-Ch939eEu.js.map
