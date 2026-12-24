/* house-site/decks.js: one slide at a time on a presenter deck page (site/decks/*.html).
   Without this script every slide shows, one under the other. With it, "Present one slide at a time" shows one
   slide; Left and Right arrows, Page Up and Page Down, Home and End move; Escape shows all slides again.
   Written by hand; no script makes it. */
(function () {
  "use strict";
  var slides = Array.prototype.slice.call(document.querySelectorAll("[data-slide]"));
  var start = document.querySelector("[data-present]");
  var bar = document.querySelector("[data-controls]");
  if (!slides.length || !start || !bar) return;
  var pos = bar.querySelector("[data-pos]");
  var cur = 0;
  var on = false;

  function show(i) {
    cur = Math.max(0, Math.min(slides.length - 1, i));
    slides.forEach(function (s, k) { s.classList.toggle("is-current", k === cur); });
    pos.textContent = (cur + 1) + " of " + slides.length;
    if (on && history.replaceState) history.replaceState(null, "", "#" + slides[cur].id);
  }
  function enter() {
    on = true;
    document.body.classList.add("dv-present");
    bar.hidden = false;
    var h = location.hash ? document.getElementById(location.hash.slice(1)) : null;
    show(h && slides.indexOf(h) >= 0 ? slides.indexOf(h) : 0);
    bar.querySelector("[data-next]").focus();
    window.scrollTo(0, 0);
  }
  function leave() {
    on = false;
    document.body.classList.remove("dv-present");
    bar.hidden = true;
    slides.forEach(function (s) { s.classList.remove("is-current"); });
    slides[cur].scrollIntoView();
    start.focus();
  }
  start.hidden = false;
  start.addEventListener("click", enter);
  bar.querySelector("[data-prev]").addEventListener("click", function () { show(cur - 1); });
  bar.querySelector("[data-next]").addEventListener("click", function () { show(cur + 1); });
  bar.querySelector("[data-exit]").addEventListener("click", leave);
  document.addEventListener("keydown", function (e) {
    if (!on || e.altKey || e.ctrlKey || e.metaKey) return;
    var t = e.target && e.target.tagName;
    if (t === "INPUT" || t === "TEXTAREA" || t === "SUMMARY") return;
    if (e.key === "ArrowRight" || e.key === "PageDown") { e.preventDefault(); show(cur + 1); }
    else if (e.key === "ArrowLeft" || e.key === "PageUp") { e.preventDefault(); show(cur - 1); }
    else if (e.key === "Home") { e.preventDefault(); show(0); }
    else if (e.key === "End") { e.preventDefault(); show(slides.length - 1); }
    else if (e.key === "Escape") { e.preventDefault(); leave(); }
  });
})();
