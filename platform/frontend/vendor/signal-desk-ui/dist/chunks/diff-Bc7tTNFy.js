function u(s, i) {
  const e = s.length, f = i.length, n = Array.from({ length: e + 1 }, () => new Array(f + 1).fill(0));
  for (let r = e - 1; r >= 0; r--) for (let h = f - 1; h >= 0; h--) n[r][h] = s[r] === i[h] ? n[r + 1][h + 1] + 1 : Math.max(n[r + 1][h], n[r][h + 1]);
  const t = [];
  let o = 0, l = 0;
  for (; o < e && l < f; )
    s[o] === i[l] ? (t.push(["same", s[o]]), o++, l++) : n[o + 1][l] >= n[o][l + 1] ? t.push(["out", s[o++]]) : t.push(["in", i[l++]]);
  for (; o < e; ) t.push(["out", s[o++]]);
  for (; l < f; ) t.push(["in", i[l++]]);
  return t;
}
function a(s, i) {
  const e = [];
  for (const [f, n] of u(s.split(/\s+/).filter(Boolean), i.split(/\s+/).filter(Boolean))) {
    const t = e[e.length - 1];
    t && t.kind === f ? t.text += ` ${n}` : e.push({ kind: f, text: n });
  }
  return e;
}
export {
  u as d,
  a as w
};
//# sourceMappingURL=diff-Bc7tTNFy.js.map
