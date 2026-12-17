/* AgentWatch shared site header: AgentWatch logo tile, ATCON tile, title, search overlay, menu drawer.
   Copyright (c) 2026 Social Impact Enterprises LLC. Code: MIT License. */
(function () {
  "use strict";
  var TCOL = { 5: "var(--tt5)", 4: "var(--tt4)", 3: "var(--tt3)", 2: "var(--tt2)", 1: "var(--tt1)" };
  var SUBTITLE = "AI agents getting around security and safety controls: publicly disclosed cases, day by day";
  var GITHUB = "https://github.com/betterfuture2030/agentwatch";

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function isHome() { var p = location.pathname.replace(/index\.html$/, ""); return p === "/" || p === ""; }

  var mount = document.getElementById("siteHeader");
  if (!mount) return;
  mount.className = "site-header";
  mount.innerHTML =
    '<div class="sh-inner">' +
      '<a class="sh-tile sh-logo" href="/" aria-label="AgentWatch home">' +
        '<img src="/assets/agentwatch-mark.svg" width="64" height="64" alt="AgentWatch home" decoding="async"></a>' +
      '<a class="sh-tile sh-atcon" id="shAtcon" href="/atcon" aria-label="ATCON – Agentic Threat Readiness Condition">' +
        '<span class="sh-atcon-k">ATCON</span><span class="sh-atcon-n" id="shAtconN">–</span></a>' +
      '<div class="sh-brand"><a class="sh-title" href="/" aria-label="AgentWatch home">AgentWatch</a>' +
        '<span class="sh-sub">' + esc(SUBTITLE) + '</span></div>' +
      '<div class="sh-actions">' +
        '<button type="button" class="sh-btn" id="shSearchBtn" aria-label="Search AgentWatch" aria-haspopup="dialog" aria-expanded="false" title="Search (press /)">' +
          '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M15.5 15.5 L21 21" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg></button>' +
        '<button type="button" class="sh-btn" id="shMenuBtn" aria-label="Menu" aria-haspopup="dialog" aria-expanded="false" aria-controls="shDrawer">' +
          '<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true" focusable="false"><path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" stroke-width="2.3" stroke-linecap="round"/></svg></button>' +
      '</div>' +
    '</div>';

  // overlay + drawer appended to body so they sit above everything
  var wrap = document.createElement("div");
  wrap.innerHTML =
    '<div class="sh-overlay" id="shSearch" hidden>' +
      '<div class="sh-search-box" role="dialog" aria-modal="true" aria-label="Search AgentWatch">' +
        '<div class="sh-search-row"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M15.5 15.5 L21 21" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>' +
        '<input type="search" id="shSearchInput" placeholder="Search cases and sections…" aria-label="Search cases and sections" autocomplete="off" spellcheck="false" aria-controls="shResults">' +
        '<button type="button" class="sh-close" id="shSearchClose" aria-label="Close search">Esc</button></div>' +
        '<ul class="sh-results" id="shResults" role="listbox" aria-label="Search results"></ul>' +
        '<p class="sh-hint">Use ↑ ↓ to move, Enter to open, Esc to close.</p>' +
      '</div></div>' +
    '<div class="sh-overlay sh-menu-overlay" id="shMenu" hidden>' +
      '<nav class="sh-drawer" id="shDrawer" role="dialog" aria-modal="true" aria-label="Site menu">' +
        '<div class="sh-drawer-head"><span>Menu</span><button type="button" class="sh-close" id="shMenuClose" aria-label="Close menu">×</button></div>' +
        '<ul class="sh-menu-list">' +
          '<li><a href="/">Home / Chart</a></li>' +
          '<li><a href="/#downloads">Data &amp; downloads</a></li>' +
          '<li><a href="/atcon">ATCON</a></li>' +
          '<li><a href="/#method">Methodology / spec</a></li>' +
          '<li><a href="/downloads/ai-agent-control-bypass-chart-spec-2026-12-15.pdf">Specification (PDF)</a></li>' +
          '<li><a href="/#feedback">Feedback</a></li>' +
          '<li><a href="/about">About</a></li>' +
          '<li><a href="/briefs/">Monthly briefs</a></li>' +
          '<li><a href="/corrections">Corrections</a></li>' +
          '<li><a href="' + GITHUB + '" rel="noopener">GitHub repo</a></li>' +
          '<li><a href="/LICENSE">License (CC BY 4.0 / MIT)</a></li>' +
        '</ul>' +
        '<div class="sh-theme"><span id="shThemeLabel">Theme</span><div class="sh-theme-opts" role="group" aria-labelledby="shThemeLabel">' +
          '<button type="button" data-theme-set="auto" aria-pressed="true" title="Follow the device setting">Auto</button>' +
          '<button type="button" data-theme-set="light" aria-pressed="false">Light</button>' +
          '<button type="button" data-theme-set="dark" aria-pressed="false">Dark</button>' +
        '</div></div>' +
        '<p class="sh-drawer-foot">© 2026 Social Impact Enterprises LLC · <a href="https://creativecommons.org/licenses/by/4.0/" rel="license">CC BY 4.0</a> content · MIT code</p>' +
      '</nav></div>';
  while (wrap.firstChild) document.body.appendChild(wrap.firstChild);

  // ---------- theme ----------
  Array.prototype.forEach.call(document.querySelectorAll(".sh-theme-opts button[data-theme-set]"), function (b) {
    b.addEventListener("click", function () { if (window.AWTheme) window.AWTheme.set(b.getAttribute("data-theme-set")); });
  });
  if (window.AWTheme) window.AWTheme.refresh();

  // ---------- ATCON tile ----------
  var tile = document.getElementById("shAtcon");
  fetch("/data/daily-series.json", { cache: "no-cache" }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (j) {
      var d = j.days[j.days.length - 1];
      var lvl = d.atcon != null ? d.atcon : d.threat_level;
      if (!TCOL[lvl]) throw new Error("no level");
      document.getElementById("shAtconN").textContent = lvl;
      tile.style.background = TCOL[lvl];
      tile.style.borderColor = TCOL[lvl];
      tile.setAttribute("data-lvl", lvl);
      tile.classList.add("has-level");
      tile.setAttribute("aria-label", "ATCON " + lvl + " – Agentic Threat Readiness Condition" + (d.threat_level_name ? " (" + d.threat_level_name + ")" : ""));
      tile.title = "ATCON " + lvl + " · " + (d.threat_level_name || "");
    }).catch(function () {
      tile.classList.add("no-level");
      tile.setAttribute("aria-label", "ATCON – Agentic Threat Readiness Condition");
    });

  // ---------- helpers for dialogs ----------
  var FOCUSABLE = 'a[href],button:not([disabled]),input:not([disabled]),select,textarea,[tabindex]:not([tabindex="-1"])';
  function trap(container, e) {
    if (e.key !== "Tab") return;
    var f = Array.prototype.filter.call(container.querySelectorAll(FOCUSABLE), function (n) { return n.offsetParent !== null; });
    if (!f.length) return;
    var first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  }
  var searchOv = document.getElementById("shSearch"), menuOv = document.getElementById("shMenu");
  var searchBtn = document.getElementById("shSearchBtn"), menuBtn = document.getElementById("shMenuBtn");
  var input = document.getElementById("shSearchInput"), results = document.getElementById("shResults");
  var lastFocus = null;

  function lockScroll(on) { document.body.style.overflow = on ? "hidden" : ""; }

  // ---------- search ----------
  var index = null, loading = null;
  function sections() {
    var out = [];
    Array.prototype.forEach.call(document.querySelectorAll("main section[id], main h2[id], main h3[id], main [id].block"), function (n) {
      var h = n.matches("h2,h3") ? n : n.querySelector("h2,h3");
      if (!h) return;
      var title = h.textContent.replace(/\s+/g, " ").trim();
      if (out.some(function (s) { return s.id === n.id; })) return;
      out.push({ kind: "section", title: title, text: (n.textContent || "").replace(/\s+/g, " "), url: location.pathname + "#" + n.id });
    });
    var fixed = [
      { title: "Chart (home)", url: "/", text: "chart home stacked daily chart" },
      { title: "Cases", url: "/#cases", text: "cases table list" },
      { title: "Data & downloads", url: "/#downloads", text: "data downloads csv json xlsx excel pdf" },
      { title: "Methodology", url: "/#method", text: "method methodology layers definitions" },
      { title: "ATCON: how it is set", url: "/#threat-method", text: "atcon threat level method scale" },
      { title: "How to cite", url: "/#cite", text: "cite citation doi" },
      { title: "Feedback", url: "/#feedback", text: "feedback form contact" },
      { title: "ATCON – Agentic Threat Readiness Condition", url: "/atcon", text: "atcon defcon ladder scenarios disclaimer sources" },
      { title: "License", url: "/LICENSE", text: "license cc by mit" }
    ];
    fixed.forEach(function (f) { if (!out.some(function (s) { return s.url === f.url; })) out.push({ kind: "section", title: f.title, text: f.text, url: f.url }); });
    return out;
  }
  function loadIndex() {
    if (index) return Promise.resolve(index);
    if (loading) return loading;
    loading = fetch("/data/incidents.json").then(function (r) { return r.json(); }).then(function (j) {
      var cs = (j.cases || []).map(function (c) {
        return { kind: "case", no: c.case, title: c.title, layer: c.layer_now,
          text: [c.title, c.where, (c.domains || []).join(" "), c.who, c.control, c.control_type, c.source_type, c.what_happened, c.outcome, c.layer_now].join(" "),
          url: "/#case=" + c.case };
      });
      index = sections().concat(cs);
      return index;
    }).catch(function () { index = sections(); return index; });
    return loading;
  }
  function snippet(text, q) {
    var i = text.toLowerCase().indexOf(q);
    if (i < 0) return "";
    var a = Math.max(0, i - 40), b = Math.min(text.length, i + q.length + 70);
    return (a > 0 ? "…" : "") + text.slice(a, b) + (b < text.length ? "…" : "");
  }
  var current = [];
  function runSearch() {
    var q = input.value.trim().toLowerCase();
    loadIndex().then(function (idx) {
      if (input.value.trim().toLowerCase() !== q) return;
      if (!q) {
        current = idx.filter(function (x) { return x.kind === "section"; }).slice(0, 8);
        render(q, "Sections");
        return;
      }
      var terms = q.split(/\s+/);
      var hits = idx.filter(function (x) { var t = (x.title + " " + x.text).toLowerCase(); return terms.every(function (w) { return t.indexOf(w) >= 0; }); });
      hits.sort(function (a, b) {
        var at = a.title.toLowerCase().indexOf(q) >= 0 ? 0 : 1, bt = b.title.toLowerCase().indexOf(q) >= 0 ? 0 : 1;
        if (at !== bt) return at - bt;
        return (a.kind === "section" ? 0 : 1) - (b.kind === "section" ? 0 : 1);
      });
      current = hits.slice(0, 30);
      render(q);
    });
  }
  function render(q, label) {
    if (!current.length) { results.innerHTML = '<li class="sh-empty">No results for “' + esc(q) + '”.</li>'; return; }
    results.innerHTML = (label ? '<li class="sh-group" aria-hidden="true">' + label + "</li>" : "") + current.map(function (x, i) {
      var head = x.kind === "case" ? '<span class="sh-kind">Case ' + esc(x.no) + "</span> " + esc(x.title) : '<span class="sh-kind sh-kind-sec">Section</span> ' + esc(x.title);
      var sub = x.kind === "case" ? esc(x.layer) + (q ? " · " + esc(snippet(x.text, q)) : "") : esc(x.url);
      return '<li role="option" id="shRes' + i + '" aria-selected="' + (i === 0) + '"><a href="' + esc(x.url) + '" data-i="' + i + '"><span class="sh-res-title">' + head + '</span><span class="sh-res-sub">' + sub + "</span></a></li>";
    }).join("");
    active = 0;
  }
  var active = 0;
  function setActive(i) {
    var opts = results.querySelectorAll('[role="option"]');
    if (!opts.length) return;
    active = (i + opts.length) % opts.length;
    Array.prototype.forEach.call(opts, function (o, k) { o.setAttribute("aria-selected", k === active); });
    opts[active].scrollIntoView({ block: "nearest" });
    input.setAttribute("aria-activedescendant", "shRes" + active);
  }
  function openSearch() {
    if (!menuOv.hidden) closeMenu(false);
    lastFocus = document.activeElement;
    searchOv.hidden = false; searchBtn.setAttribute("aria-expanded", "true"); lockScroll(true);
    input.value = ""; runSearch();
    setTimeout(function () { input.focus(); }, 0);
  }
  function closeSearch(restore) {
    if (searchOv.hidden) return;
    searchOv.hidden = true; searchBtn.setAttribute("aria-expanded", "false"); lockScroll(false);
    if (restore !== false && lastFocus && lastFocus.focus) lastFocus.focus();
  }
  function go(url) {
    closeSearch(false);
    var target = new URL(url, location.href);
    var samePage = target.pathname.replace(/index\.html$/, "") === location.pathname.replace(/index\.html$/, "");
    if (samePage && target.hash) {
      if (location.hash === target.hash) window.dispatchEvent(new HashChangeEvent("hashchange"));
      else location.hash = target.hash;
      if (/^#case=\d+$/.test(target.hash)) return; // the home page opens the case drill-down
      var el = document.getElementById(target.hash.slice(1));
      if (el) { el.scrollIntoView({ block: "start" }); if (!el.hasAttribute("tabindex")) el.setAttribute("tabindex", "-1"); el.focus({ preventScroll: true }); }
    } else location.href = target.href;
  }
  searchBtn.addEventListener("click", openSearch);
  document.getElementById("shSearchClose").addEventListener("click", function () { closeSearch(); });
  searchOv.addEventListener("mousedown", function (e) { if (e.target === searchOv) closeSearch(); });
  input.addEventListener("input", runSearch);
  results.addEventListener("click", function (e) {
    var a = e.target.closest("a[data-i]"); if (!a) return;
    e.preventDefault(); go(a.getAttribute("href"));
  });
  input.addEventListener("keydown", function (e) {
    if (e.key === "ArrowDown") { e.preventDefault(); setActive(active + 1); }
    else if (e.key === "ArrowUp") { e.preventDefault(); setActive(active - 1); }
    else if (e.key === "Enter") {
      var opts = results.querySelectorAll('[role="option"] a');
      if (opts[active]) { e.preventDefault(); go(opts[active].getAttribute("href")); }
    }
  });

  // ---------- menu ----------
  function openMenu() {
    if (!searchOv.hidden) closeSearch(false);
    lastFocus = document.activeElement;
    menuOv.hidden = false; menuBtn.setAttribute("aria-expanded", "true"); lockScroll(true);
    var first = menuOv.querySelector("a,button"); if (first) first.focus();
  }
  function closeMenu(restore) {
    if (menuOv.hidden) return;
    menuOv.hidden = true; menuBtn.setAttribute("aria-expanded", "false"); lockScroll(false);
    if (restore !== false && lastFocus && lastFocus.focus) lastFocus.focus();
  }
  menuBtn.addEventListener("click", function () { if (menuOv.hidden) openMenu(); else closeMenu(); });
  document.getElementById("shMenuClose").addEventListener("click", function () { closeMenu(); });
  menuOv.addEventListener("mousedown", function (e) { if (e.target === menuOv) closeMenu(); });
  menuOv.addEventListener("click", function (e) {
    var a = e.target.closest("a"); if (!a) return;
    var href = a.getAttribute("href");
    closeMenu(false);
    if (href.charAt(0) === "/" && href.charAt(1) === "#" && isHome()) {
      e.preventDefault();
      if (location.hash === href.slice(1)) window.dispatchEvent(new HashChangeEvent("hashchange")); else location.hash = href.slice(1);
      var el = document.getElementById(href.slice(2)); if (el) el.scrollIntoView({ block: "start" });
    }
  });

  // ---------- keyboard ----------
  document.addEventListener("keydown", function (e) {
    if (!searchOv.hidden) {
      if (e.key === "Escape") { e.preventDefault(); closeSearch(); return; }
      trap(searchOv.querySelector(".sh-search-box"), e); return;
    }
    if (!menuOv.hidden) {
      if (e.key === "Escape") { e.preventDefault(); closeMenu(); return; }
      trap(menuOv.querySelector(".sh-drawer"), e); return;
    }
    if (e.key === "/" && !e.ctrlKey && !e.metaKey && !e.altKey) {
      var t = e.target, tag = (t.tagName || "").toLowerCase();
      if (tag === "input" || tag === "textarea" || tag === "select" || t.isContentEditable) return;
      e.preventDefault(); openSearch();
    }
  });

  // Home page: open a case drill-down when the hash changes to #case=N (for search results on the same page)
  if (isHome()) {
    window.addEventListener("hashchange", function () {
      var m = /^#case=(\d+)$/.exec(location.hash);
      if (!m) return;
      var row = document.querySelector('#caseRows tr[data-case="' + m[1] + '"]');
      if (row) { row.dispatchEvent(new MouseEvent("click", { bubbles: true })); }
    });
  }
})();
