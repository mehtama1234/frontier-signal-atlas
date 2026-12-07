/* Frontier Signal Atlas — Zero-Dependency Cmd+K Command Palette & Theme Toggle */
(function () {
  "use strict";

  var THEME_KEY = "sd_atlas_theme";
  var LIGHT = "research-light";
  var DARK = "research-dark";

  function readStoredTheme() {
    try {
      var saved = window.localStorage.getItem(THEME_KEY);
      if (saved === DARK || saved === LIGHT) return saved;
    } catch (_) {
      /* ignore storage access errors */
    }
    return LIGHT;
  }

  function applyTheme(theme) {
    var next = theme === DARK ? DARK : LIGHT;
    document.documentElement.dataset.theme = next;
    try {
      window.localStorage.setItem(THEME_KEY, next);
    } catch (_) {
      /* ignore storage access errors */
    }
    var btn = document.getElementById("sd-theme-toggle");
    if (btn) {
      var isDark = next === DARK;
      btn.setAttribute("aria-pressed", String(isDark));
      btn.setAttribute("title", isDark ? "Switch to Research Light theme" : "Switch to Research Dark theme");
      btn.textContent = isDark ? "☀ Light" : "☾ Dark";
    }
    return next;
  }

  function toggleTheme() {
    var current = document.documentElement.dataset.theme === DARK ? DARK : LIGHT;
    return applyTheme(current === DARK ? LIGHT : DARK);
  }

  /* Apply persisted theme immediately */
  applyTheme(readStoredTheme());

  function slugify(text) {
    return (text || "")
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-+|-+$/g, "")
      .slice(0, 64);
  }

  function collectIndex() {
    var items = [];
    var seen = new Set();

    function pushItem(item) {
      var key = item.kind + "::" + (item.href || item.targetId || item.title).toLowerCase();
      if (seen.has(key)) return;
      seen.add(key);
      item._haystack = (item.title + " " + (item.sub || "") + " " + item.kind).toLowerCase();
      items.push(item);
    }

    /* 1. Topbar navigation pages */
    var navLinks = document.querySelectorAll(".topbar .nav a[href]");
    for (var i = 0; i < navLinks.length; i++) {
      var navA = navLinks[i];
      var navTitle = (navA.textContent || "").trim();
      var navHref = navA.getAttribute("href");
      if (navTitle && navHref) {
        pushItem({
          kind: "Page",
          title: navTitle,
          sub: navHref,
          href: navHref,
        });
      }
    }

    /* 2. Trend / concept cards */
    var cards = document.querySelectorAll("article.card, .trend-card");
    for (var c = 0; c < cards.length; c++) {
      var card = cards[c];
      var link = card.querySelector("h3 a[href], h2 a[href], a[href]");
      var heading = card.querySelector("h3, h2");
      var title = heading ? (heading.textContent || "").trim() : "";
      if (!title && link) title = (link.textContent || "").trim();
      if (!title) continue;

      var eyebrow = card.querySelector(".eyebrow");
      var limitChip = card.querySelector(".chip.limit");
      var subParts = [];
      if (limitChip) subParts.push((limitChip.textContent || "").trim());
      if (eyebrow) subParts.push((eyebrow.textContent || "").trim());

      var href = link ? link.getAttribute("href") : "";
      if (href) {
        pushItem({
          kind: "Trend",
          title: title,
          sub: subParts.join(" · ") || href,
          href: href,
        });
      } else {
        if (!card.id) card.id = "sd-card-" + c + "-" + slugify(title);
        pushItem({
          kind: "Card",
          title: title,
          sub: subParts.join(" · "),
          targetId: card.id,
        });
      }
    }

    /* 3. Page headings & sections */
    var headings = document.querySelectorAll("main h2, main h3");
    for (var h = 0; h < headings.length; h++) {
      var el = headings[h];
      if (el.closest("article.card, .trend-card")) continue;
      var hText = (el.textContent || "").trim();
      if (!hText) continue;
      var parentSection = el.closest("section[id]");
      var targetId = el.id || (parentSection && parentSection.id) || "";
      if (!targetId) {
        targetId = "sd-sec-" + h + "-" + slugify(hText);
        el.id = targetId;
      }
      pushItem({
        kind: "Section",
        title: hText,
        sub: "#" + targetId,
        targetId: targetId,
      });
    }

    /* 4. Remaining internal links inside main */
    var mainLinks = document.querySelectorAll("main a[href]");
    for (var m = 0; m < mainLinks.length; m++) {
      var a = mainLinks[m];
      var aHref = a.getAttribute("href") || "";
      var aTitle = (a.textContent || "").trim();
      if (!aTitle || aTitle.length < 3 || aTitle.indexOf("Open 3-lens brief") === 0) continue;
      if (aHref.indexOf("javascript:") === 0) continue;
      pushItem({
        kind: "Link",
        title: aTitle,
        sub: aHref,
        href: aHref,
      });
    }

    /* 5. Built-in theme action */
    pushItem({
      kind: "Action",
      title: "Toggle Light / Dark Theme",
      sub: "Switch between Research Light and Research Dark",
      action: toggleTheme,
    });

    return items;
  }

  function init() {
    var topbar = document.querySelector(".topbar");
    var isMac = /Mac|iPhone|iPad|iPod/i.test(navigator.platform || navigator.userAgent || "");
    var shortcutLabel = isMac ? "⌘K" : "Ctrl+K";

    /* Inject topbar search trigger + theme toggle */
    if (topbar && !document.getElementById("sd-topbar-actions")) {
      var actions = document.createElement("div");
      actions.id = "sd-topbar-actions";
      actions.className = "sd-topbar-actions";

      var trigger = document.createElement("button");
      trigger.type = "button";
      trigger.id = "sd-cmd-trigger";
      trigger.className = "sd-cmd-trigger";
      trigger.setAttribute("aria-label", "Open command search (" + shortcutLabel + ")");
      trigger.innerHTML = '<span>Search</span><kbd class="sd-cmd-kbd">' + shortcutLabel + "</kbd>";
      trigger.addEventListener("click", function () {
        openPalette();
      });

      var themeBtn = document.createElement("button");
      themeBtn.type = "button";
      themeBtn.id = "sd-theme-toggle";
      themeBtn.className = "sd-theme-toggle";
      themeBtn.addEventListener("click", toggleTheme);

      actions.appendChild(trigger);
      actions.appendChild(themeBtn);
      topbar.appendChild(actions);
      applyTheme(document.documentElement.dataset.theme || readStoredTheme());
    }

    /* Build modal DOM */
    var backdrop = document.createElement("div");
    backdrop.id = "sd-cmd-backdrop";
    backdrop.className = "sd-cmd-backdrop";
    backdrop.hidden = true;
    backdrop.setAttribute("role", "dialog");
    backdrop.setAttribute("aria-modal", "true");
    backdrop.setAttribute("aria-label", "Instant Atlas Search");

    backdrop.innerHTML =
      '<div class="sd-cmd-dialog">' +
      '  <div class="sd-cmd-header">' +
      '    <span class="sd-cmd-icon" aria-hidden="true">⌕</span>' +
      '    <input id="sd-cmd-input" class="sd-cmd-input" type="search" autocomplete="off" spellcheck="false" placeholder="Search trends, pages, sections, or actions…" aria-label="Search atlas" />' +
      '    <button type="button" class="sd-cmd-esc" id="sd-cmd-close">Esc</button>' +
      "  </div>" +
      '  <ul id="sd-cmd-list" class="sd-cmd-list" role="listbox"></ul>' +
      '  <div class="sd-cmd-footer">' +
      '    <span><kbd>↑</kbd> <kbd>↓</kbd> Navigate · <kbd>↵</kbd> Open · <kbd>Esc</kbd> Close</span>' +
      '    <span id="sd-cmd-count"></span>' +
      "  </div>" +
      "</div>";

    document.body.appendChild(backdrop);

    var input = document.getElementById("sd-cmd-input");
    var list = document.getElementById("sd-cmd-list");
    var countEl = document.getElementById("sd-cmd-count");
    var closeBtn = document.getElementById("sd-cmd-close");

    var allItems = [];
    var filtered = [];
    var activeIndex = 0;
    var previousFocus = null;

    function filterItems(query) {
      var q = (query || "").trim().toLowerCase();
      if (!q) return allItems.slice(0, 40);
      var tokens = q.split(/\s+/).filter(Boolean);
      var scored = [];
      for (var i = 0; i < allItems.length; i++) {
        var item = allItems[i];
        var ok = true;
        for (var t = 0; t < tokens.length; t++) {
          if (item._haystack.indexOf(tokens[t]) === -1) {
            ok = false;
            break;
          }
        }
        if (!ok) continue;
        var titleLower = item.title.toLowerCase();
        var score = titleLower.indexOf(q) === 0 ? 3 : titleLower.indexOf(q) !== -1 ? 2 : 1;
        scored.push({ item: item, score: score });
      }
      scored.sort(function (a, b) {
        return b.score - a.score;
      });
      return scored.slice(0, 40).map(function (entry) {
        return entry.item;
      });
    }

    function renderList() {
      list.innerHTML = "";
      countEl.textContent = filtered.length + " of " + allItems.length + " items";
      if (!filtered.length) {
        var empty = document.createElement("li");
        empty.className = "sd-cmd-empty";
        empty.textContent = "No matching trends, pages, or sections found.";
        list.appendChild(empty);
        return;
      }
      if (activeIndex >= filtered.length) activeIndex = 0;
      if (activeIndex < 0) activeIndex = filtered.length - 1;

      for (var i = 0; i < filtered.length; i++) {
        (function (idx, item) {
          var li = document.createElement("li");
          li.className = "sd-cmd-item";
          li.setAttribute("role", "option");
          li.setAttribute("aria-selected", String(idx === activeIndex));

          var main = document.createElement("div");
          main.className = "sd-cmd-item-main";

          var titleEl = document.createElement("div");
          titleEl.className = "sd-cmd-item-title";
          titleEl.textContent = item.title;
          main.appendChild(titleEl);

          if (item.sub) {
            var subEl = document.createElement("div");
            subEl.className = "sd-cmd-item-sub";
            subEl.textContent = item.sub;
            main.appendChild(subEl);
          }

          var badge = document.createElement("span");
          badge.className = "sd-cmd-item-kind";
          badge.textContent = item.kind;

          li.appendChild(main);
          li.appendChild(badge);

          li.addEventListener("mouseenter", function () {
            setActive(idx);
          });
          li.addEventListener("click", function () {
            activateItem(item);
          });

          list.appendChild(li);
        })(i, filtered[i]);
      }
    }

    function setActive(nextIdx) {
      if (!filtered.length) return;
      activeIndex = (nextIdx + filtered.length) % filtered.length;
      var nodes = list.querySelectorAll(".sd-cmd-item");
      for (var i = 0; i < nodes.length; i++) {
        var isSel = i === activeIndex;
        nodes[i].setAttribute("aria-selected", String(isSel));
        if (isSel && typeof nodes[i].scrollIntoView === "function") {
          nodes[i].scrollIntoView({ block: "nearest" });
        }
      }
    }

    function activateItem(item) {
      if (!item) return;
      closePalette();
      if (typeof item.action === "function") {
        item.action();
        return;
      }
      if (item.targetId) {
        var target = document.getElementById(item.targetId);
        if (target) {
          target.scrollIntoView({ behavior: "smooth", block: "start" });
          try {
            window.history.replaceState(null, "", "#" + item.targetId);
          } catch (_) {
            /* ignore */
          }
        }
        return;
      }
      if (item.href) {
        if (item.href.charAt(0) === "#") {
          var anchor = document.getElementById(item.href.slice(1));
          if (anchor) anchor.scrollIntoView({ behavior: "smooth", block: "start" });
        } else {
          window.location.href = item.href;
        }
      }
    }

    function openPalette() {
      if (!allItems.length) allItems = collectIndex();
      previousFocus = document.activeElement;
      backdrop.hidden = false;
      input.value = "";
      filtered = filterItems("");
      activeIndex = 0;
      renderList();
      input.focus();
    }

    function closePalette() {
      if (backdrop.hidden) return;
      backdrop.hidden = true;
      if (previousFocus && typeof previousFocus.focus === "function") {
        previousFocus.focus();
      }
    }

    input.addEventListener("input", function () {
      filtered = filterItems(input.value);
      activeIndex = 0;
      renderList();
    });

    input.addEventListener("keydown", function (e) {
      if (e.key === "ArrowDown") {
        e.preventDefault();
        setActive(activeIndex + 1);
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        setActive(activeIndex - 1);
      } else if (e.key === "Enter") {
        e.preventDefault();
        activateItem(filtered[activeIndex]);
      } else if (e.key === "Escape") {
        e.preventDefault();
        closePalette();
      }
    });

    closeBtn.addEventListener("click", closePalette);
    backdrop.addEventListener("click", function (e) {
      if (e.target === backdrop) closePalette();
    });

    document.addEventListener("keydown", function (e) {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        if (backdrop.hidden) {
          openPalette();
        } else {
          closePalette();
        }
      } else if (e.key === "Escape" && !backdrop.hidden) {
        e.preventDefault();
        closePalette();
      }
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
