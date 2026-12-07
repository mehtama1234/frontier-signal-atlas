function r(e, n) {
  if (e < 0 || e > 1 || n < 0 || !Number.isFinite(e) || !Number.isFinite(n)) throw new RangeError("chainChance: p must be 0 to 1 and n 0 or more");
  return e ** n;
}
export {
  r as c
};
//# sourceMappingURL=chance-XrEsnp9N.js.map
