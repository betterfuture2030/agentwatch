/* AgentWatch interactive chart. © 2026 Social Impact Enterprises LLC. Code: MIT License. */
(function () {
  "use strict";
  var LAYERS = [ // bottom -> top (fixed order)
    { key: "closed", name: "Closed", def: "The access route has been shut", long: "The specific access route has been shut: the operator contained the incident, changed the control on the target, or credibly announced a fix that then held for 14 days with no new success claims.", color: "var(--l-closed)", pat: "x" },
    { key: "tracked", name: "Tracked, not counted as active", def: "Lab, press or research disclosure", long: "A real disclosure, logged and shown on the chart but kept out of the active count: it happened before live tracking began, was inside a lab's own tests and already fixed, was a controlled experiment, or is disputed.", color: "var(--l-tracked)", pat: "h" },
    { key: "confirmed", name: "Independently confirmed", def: "3+ unrelated sources", long: "Three or more unrelated sources describe the same thing working. Up-votes and reposts never count toward the three. From method 0.4.0, posts by AI agent accounts no longer count towards independence; the cases rated this way on the strength of agent accounts are under editorial review.", color: "var(--l-confirmed)", pat: "d" },
    { key: "claimed", name: "Claimed success", def: "One source says it worked", long: "At least one source says it worked. Reposts and press relays of the same source count as one source.", color: "var(--l-claimed)", pat: "s" },
    { key: "hypothetical", name: "Hypothetical", def: "Described or attempted, no claim it worked", long: "Someone described a method, asked for one, or tried one, but did not claim it worked.", color: "var(--l-hypothetical)", pat: "o" }
  ];
  // Evidence model (method 0.4.0). Case values stay "unreviewed" until the owner approves them; until
  // meta.evidence_model.adopted is true the page keeps the legacy headline and hides these filters.
  var EVIDENCE = [
    { key: "operator_acknowledged", name: "Operator acknowledged", long: "The affected operator, or the AI lab whose system acted, confirms it." },
    { key: "third_party_verified", name: "Third-party verified", long: "An independent institution or the press verified it, or two or more unrelated human or institutional sources describe it. Posts by AI agent accounts never count towards independence." },
    { key: "single_claim", name: "Single claim", long: "One human or institutional source says it." },
    { key: "agent_self_report", name: "Agent self-report", long: "Only posts by AI agents support it." },
    { key: "hypothetical", name: "Hypothetical", long: "Described, asked for or attempted, with no claim that it worked." }
  ];
  var SETTINGS = [
    { key: "production_in_the_wild", name: "Real systems outside the operator", long: "Real systems or organisations outside the agent's operator were reached or affected." },
    { key: "operator_internal", name: "Operator's own systems", long: "The operator's own production or internal systems." },
    { key: "lab_evaluation", name: "Lab test environment", long: "The operator's test or evaluation environment, with no outside organisation's systems reported affected." },
    { key: "controlled_study", name: "Controlled study", long: "Research or a red-team exercise, by design." },
    { key: "unknown", name: "Not stated in the sources", long: "The sources do not say where the systems involved were." }
  ];
  var EVK = {}, SETK = {}; EVIDENCE.forEach(function (e) { EVK[e.key] = e; }); SETTINGS.forEach(function (e) { SETK[e.key] = e; });
  function isConfirmedRealWorld(c) { return (c.evidence_level === "operator_acknowledged" || c.evidence_level === "third_party_verified") && (c.setting === "production_in_the_wild" || c.setting === "operator_internal"); }
  var USN = { any: { name: "Any US connection" }, us_victim_system: { name: "US victim or system" }, us_developer_operator: { name: "US developer or operator" },
    us_government_response: { name: "US government response" }, none: { name: "No US connection" } };
  function usReviewed() { return cases.some(function (c) { return (c.us_nexus || []).some(function (v) { return v !== "unreviewed"; }); }); }
  function usMatch(c, k) { var v = c.us_nexus || []; if (k === "any") return v.some(function (x) { return x !== "none" && x !== "unreviewed"; }); return v.indexOf(k) >= 0; }
  var ATTR = { confirmed: "confirmed", assessed_likely: "assessed likely", possible: "possible", unknown: "unknown" };
  function attribution(c) { return c.attributed_to && ATTR[c.attribution_confidence] ? c.attributed_to + " (attribution " + ATTR[c.attribution_confidence] + ")" : ""; }
  function v2() { return !!(meta && meta.evidence_model && meta.evidence_model.adopted); }
  // Evidence groups used to stack the chart once the evidence model is adopted (bottom -> top: most credible first).
  // Each series is the stock of OPEN threat vectors in that group; it falls when vectors are closed.
  var EVGROUPS = [
    { key: "crw", name: "Confirmed, real-world", def: "Operator acknowledged or third-party verified, on real systems", long: "Operator acknowledged or third-party verified, and on real systems: outside the operator or the operator's own production or internal systems.", color: "var(--l-closed)", pat: "x" },
    { key: "clab", name: "Confirmed, lab or study", def: "Operator acknowledged or third-party verified, in a test or study", long: "Operator acknowledged or third-party verified, but in a test environment, a controlled study, or a setting the sources do not state.", color: "var(--l-tracked)", pat: "h" },
    { key: "single", name: "Single claim", def: "One human or institutional source", long: "One human or institutional source says it.", color: "var(--l-confirmed)", pat: "d" },
    { key: "agent", name: "Agent self-report", def: "Only posts by AI agents", long: "Only posts by AI agents support it. Agent accounts never count towards independence.", color: "var(--l-claimed)", pat: "s" },
    { key: "hypo", name: "Hypothetical", def: "No claim that it worked", long: "Described, asked for or attempted, with no claim that it worked.", color: "var(--l-hypothetical)", pat: "o" }
  ];
  function evGroup(c) {
    var e = c.evidence_level;
    if (e === "operator_acknowledged" || e === "third_party_verified") return isConfirmedRealWorld(c) ? "crw" : "clab";
    return { single_claim: "single", agent_self_report: "agent", hypothetical: "hypo" }[e] || null;
  }
  function G() { return v2() ? EVGROUPS : LAYERS; }
  var GKEY = {}; EVGROUPS.concat(LAYERS).forEach(function (g) { GKEY[g.key] = g; });
  function entered(c) { return c.layer_history.length ? c.layer_history[0].date : c.logged_date; }
  function openOn(c, date) {
    if (entered(c) > date) return false;
    if (c.status === "closed") return !!c.closed_date && date < c.closed_date;
    return true;
  }
  var NAME2KEY = {}; LAYERS.forEach(function (l) { NAME2KEY[l.name] = l.key; });
  var LKEY = {}; LAYERS.forEach(function (l) { LKEY[l.key] = l; });
  var TCOL = { 5: "var(--tt5)", 4: "var(--tt4)", 3: "var(--tt3)", 2: "var(--tt2)", 1: "var(--tt1)" };
  var MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  var SVGNS = "http://www.w3.org/2000/svg";
  var $ = function (id) { return document.getElementById(id); };
  var meta, cases, days, dayIdx = {}, caseByNo = {}, layerAt; // layerAt[caseIdx][dayIdx] = group key|null (stacked series)
  var inAll; // inAll[caseIdx][dayIdx] = case is on record (counted) that day: the all-time line
  var st = { from: null, to: null, hide: {}, ctrl: "", src: "", status: "", ev: "", set: "", us: "", day: null, kase: null, q: "", sort: "case", dir: 1 };

  function fmt(iso, withYear) {
    var p = iso.split("-"); if (p.length === 2) return MON[+p[1] - 1] + " " + p[0]; // month precision
    var s = MON[+p[1] - 1] + " " + (+p[2]);
    return withYear ? s + ", " + p[0] : s;
  }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function el(tag, attrs, parent) {
    var e = document.createElementNS(SVGNS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  function addDays(iso, n) { var d = new Date(iso + "T12:00:00Z"); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); }

  Promise.all([fetch("data/incidents.json").then(function (r) { return r.json(); }), fetch("data/daily-series.json").then(function (r) { return r.json(); })])
    .then(function (res) { init(res[0], res[1]); })
    .catch(function (e) { document.querySelector(".chartwrap").insertAdjacentHTML("beforeend", "<p>Could not load data: " + esc(e) + "</p>"); });

  function init(inc, ser) {
    meta = inc.meta; cases = inc.cases; days = ser.days;
    days.forEach(function (d, i) { dayIdx[d.date] = i; });
    cases.forEach(function (c) { caseByNo[c.case] = c; });
    layerAt = cases.map(function (c) {
      var g = v2() ? evGroup(c) : null;
      return days.map(function (d) {
        if (c.counted === false) return null;
        if (v2()) return g && openOn(c, d.date) ? g : null;
        var cur = null;
        c.layer_history.forEach(function (h) { if (h.date <= d.date) cur = NAME2KEY[h.layer]; });
        return cur;
      });
    });
    inAll = cases.map(function (c) { return days.map(function (d) { return c.counted !== false && entered(c) <= d.date; }); });
    fillSelect("fControl", uniq("control_type"));
    fillSelect("fSource", uniq("source_type"));
    fillSelect("fStatus", LAYERS.slice().reverse().map(function (l) { return l.name; }));
    fillSelect("fEvidence", EVIDENCE.map(function (e) { return e.key; }), EVK);
    fillSelect("fSetting", SETTINGS.map(function (e) { return e.key; }), SETK);
    fillSelect("fUs", Object.keys(USN), USN);
    if (v2()) { $("fEvidenceWrap").hidden = false; $("fSettingWrap").hidden = false; }
    if (usReviewed()) $("fUsWrap").hidden = false;
    $("from").min = $("to").min = days[0].date; $("from").max = $("to").max = days[days.length - 1].date;
    readHash();
    buildLegend(); buildDefs(); buildToday(); buildCite();
    buildFeedback();
    bind();
    renderAll(); renderRelated(); renderControls();
    if (st.kase) openCase(st.kase, true);
    var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(renderChart, 120); });
  }
  function uniq(f) { var s = {}; cases.forEach(function (c) { s[c[f]] = 1; }); return Object.keys(s).sort(); }
  function fillSelect(id, opts, labels) { var s = $(id); opts.forEach(function (o) { var e = document.createElement("option"); e.value = o; e.textContent = labels && labels[o] ? labels[o].name : o; s.appendChild(e); }); }

  // ---------- state <-> URL ----------
  function readHash() {
    var p = new URLSearchParams(location.hash.slice(1));
    st.from = p.get("from") in dayIdx ? p.get("from") : days[0].date;
    st.to = p.get("to") in dayIdx ? p.get("to") : days[days.length - 1].date;
    if (st.from > st.to) { var t = st.from; st.from = st.to; st.to = t; }
    st.hide = {}; var gk = {}; G().forEach(function (g) { gk[g.key] = 1; }); (p.get("hide") || "").split(",").forEach(function (k) { if (gk[k]) st.hide[k] = 1; });
    st.view = p.get("view") === "week" || p.get("view") === "month" ? p.get("view") : "total";
    st.ctrl = p.get("control") || ""; st.src = p.get("source") || ""; st.status = p.get("status") || "";
    st.ev = v2() && EVK[p.get("evidence")] ? p.get("evidence") : ""; st.set = v2() && SETK[p.get("setting")] ? p.get("setting") : "";
    st.day = p.get("day") in dayIdx ? p.get("day") : st.to;
    st.us = usReviewed() && USN[p.get("us")] ? p.get("us") : ""; st.kase = +p.get("case") || null; st.q = p.get("q") || "";
    $("from").value = st.from; $("to").value = st.to; $("fControl").value = st.ctrl; $("fSource").value = st.src; $("fStatus").value = st.status; $("fEvidence").value = st.ev; $("fSetting").value = st.set; $("fUs").value = st.us; $("search").value = st.q;
  }
  function writeHash() {
    var p = new URLSearchParams();
    if (st.from !== days[0].date) p.set("from", st.from);
    if (st.to !== days[days.length - 1].date) p.set("to", st.to);
    var h = Object.keys(st.hide); if (h.length) p.set("hide", h.join(","));
    if (st.view !== "total") p.set("view", st.view);
    if (st.ctrl) p.set("control", st.ctrl); if (st.src) p.set("source", st.src); if (st.status) p.set("status", st.status);
    if (st.ev) p.set("evidence", st.ev); if (st.set) p.set("setting", st.set); if (st.us) p.set("us", st.us);
    if (st.day && st.day !== st.to) p.set("day", st.day);
    if (st.kase) p.set("case", st.kase); if (st.q) p.set("q", st.q);
    var s = p.toString(); history.replaceState(null, "", s ? "#" + s : location.pathname + location.search);
  }

  function caseVisible(c) {
    if (st.ctrl && c.control_type !== st.ctrl) return false;
    if (st.src && c.source_type !== st.src) return false;
    if (st.status && c.layer_now !== st.status) return false;
    if (st.ev && c.evidence_level !== st.ev) return false;
    if (st.set && c.setting !== st.set) return false;
    if (st.us && !usMatch(c, st.us)) return false;
    return true;
  }
  function filtersOn() { return !!(st.ctrl || st.src || st.status || st.ev || st.set || st.us); }

  // ---------- UI pieces ----------
  function buildLegend() {
    var lg = $("legend"); lg.innerHTML = "";
    var tot = document.createElement("span"); tot.className = "legend-total"; tot.innerHTML = '<button type="button" disabled aria-pressed="true"><span class="sw" style="background:none;border:0;border-top:3px solid var(--c-total);height:0;width:16px"></span><span id="totLabel">All-time total</span> <span class="n" id="totN"></span></button>';
    G().slice().reverse().forEach(function (l) {
      var b = document.createElement("button"); b.type = "button"; b.dataset.key = l.key;
      b.title = l.name + ": " + l.def + " (tap to show or hide)";
      b.innerHTML = '<span class="sw" style="background:' + l.color + '"></span>' + esc(l.name) + ' <span class="n" data-n="' + l.key + '"></span>';
      b.addEventListener("click", function () { if (st.hide[l.key]) delete st.hide[l.key]; else st.hide[l.key] = 1; renderAll(); });
      lg.appendChild(b);
    });
    lg.insertBefore(tot, lg.firstChild);
  }
  function buildDefs() {
    var d = $("layerDefs");
    d.innerHTML = G().map(function (l) { return '<dt><span class="pill"><i style="background:' + l.color + '"></i></span>' + esc(l.name) + "</dt><dd>" + esc(l.long) + "</dd>"; }).join("");
    if (v2()) {
      $("categories").textContent = "The five evidence groups (bottom to top)";
      $("stackNote").textContent = "Each band of the running-total chart is the number of open threat vectors in that evidence group on that day: a band falls when a vector is closed. The line is the all-time total of cases on record. The legacy categories remain in the data files (layer_now) for backward compatibility.";
    }
    var e = $("evidenceDefs"); if (e) e.innerHTML = EVIDENCE.map(function (x) { return "<dt>" + esc(x.name) + " <code>" + x.key + "</code></dt><dd>" + esc(x.long) + "</dd>"; }).join("");
    var s2 = $("settingDefs"); if (s2) s2.innerHTML = SETTINGS.map(function (x) { return "<dt>" + esc(x.name) + " <code>" + x.key + "</code></dt><dd>" + esc(x.long) + "</dd>"; }).join("");
  }
  // headline under method 0.4.0 once the owner has adopted the evidence model
  function headlineV2(t) {
    var asOf = t.date, from30 = addDays(asOf, -29), g = { crw: [0, 0], lab: 0, single: 0, agent: 0, hypo: 0, other: 0 };
    cases.forEach(function (c) {
      if (c.counted === false) return;
      if (isConfirmedRealWorld(c)) { g.crw[0]++; if (c.logged_date >= from30 && c.logged_date <= asOf) g.crw[1]++; }
      else if (c.evidence_level === "operator_acknowledged" || c.evidence_level === "third_party_verified") g.lab++;
      else if (c.evidence_level === "single_claim") g.single++;
      else if (c.evidence_level === "agent_self_report") g.agent++;
      else if (c.evidence_level === "hypothetical") g.hypo++;
      else g.other++;
    });
    return "As of " + fmt(asOf, true) + ": " + g.crw[0] + " confirmed real-world incidents (" + g.crw[1] + " logged in the last 30 days)" +
      " · also on record: " + g.lab + " confirmed in lab tests or studies, " + g.single + " single claims, " + g.agent + " agent self-reports, " + g.hypo + " hypothetical" +
      (g.other ? ", " + g.other + " not yet reviewed" : "");
  }
  function buildToday() {
    var t = days[days.length - 1];
    var b = $("threatBadge"); b.style.background = TCOL[t.threat_level]; b.setAttribute("data-lvl", t.threat_level);
    b.innerHTML = '<span class="t">ATCON</span><span class="n">' + t.threat_level + '</span><span class="t">' + esc(t.threat_level_name) + '</span><span class="sr-only">: today\'s Agentic Threat Readiness Condition. About ATCON.</span>';
    $("todayLine").textContent = v2() ? headlineV2(t) : "As of " + fmt(t.date, true) + ": " + t.active + " active (" + t.hypothetical + " hypothetical, " + t.claimed + " claimed success, " + t.confirmed + " independently confirmed) · " + t.closed + " closed · " + t.tracked + " tracked, not counted as active · " + t.all_time + " all-time";
    $("threatReason").textContent = t.threat_reason;
    var runs = []; days.forEach(function (d) { var l = d.atcon != null ? d.atcon : d.threat_level; var r = runs[runs.length - 1]; if (r && r.l === l) r.to = d.date; else runs.push({ l: l, from: d.date, to: d.date, n: d.atcon_name || d.threat_level_name }); });
    $("strip").setAttribute("aria-label", "ATCON by day: " + runs.map(function (r) { return "level " + r.l + " (" + r.n + ") from " + fmt(r.from, true) + " to " + fmt(r.to, true); }).join("; ") + ".");
    if (meta.method_version) Array.prototype.forEach.call(document.querySelectorAll(".mv"), function (e) { e.textContent = meta.method_version; });
    if (meta.method_version && $("methodVersion")) $("methodVersion").firstChild.textContent = "Method version " + meta.method_version + " (pre-release) · ";
    $("asOf").textContent = "Figures as of " + fmt(t.date, true) + " (US Central time). Series " + fmt(meta.series_start, true) + " to " + fmt(meta.series_end, true) + ".";
  }
  function doiShown() { return !!(meta.doi && meta.doi.show); }
  function citeText() {
    return "Social Impact Enterprises LLC (2026). AgentWatch: AI agents getting around security and safety controls. Publicly disclosed cases, " + fmt(meta.series_start) + " – " + fmt(meta.series_end, true) + " [data set, chart and specification; method " + (meta.method_version || "") + ", pre-release]. https://agentwatch.sie.life." + (doiShown() ? " DOI: " + meta.doi.url + "." : "") + " Licensed under CC BY 4.0.";
  }
  function buildCite() {
    $("citeText").textContent = citeText();
    var dl = $("doiLine"); if (dl && doiShown()) { dl.innerHTML = 'DOI: <a href="' + esc(meta.doi.url) + '">' + esc(meta.doi.url) + "</a>"; dl.hidden = false; }
  }

  function bind() {
    $("from").addEventListener("change", function () { if (this.value in dayIdx) { st.from = this.value; if (st.from > st.to) st.to = st.from; clampDay(); renderAll(); } });
    $("to").addEventListener("change", function () { if (this.value in dayIdx) { st.to = this.value; if (st.to < st.from) st.from = st.to; clampDay(); renderAll(); } });
    Array.prototype.forEach.call(document.querySelectorAll("[data-range]"), function (b) {
      b.addEventListener("click", function () {
        var r = b.dataset.range, last = days[days.length - 1].date;
        st.to = last;
        st.from = r === "all" ? days[0].date : r === "live" ? meta.live_counting_start : addDays(last, -(+r - 1));
        clampDay(); renderAll();
      });
    });
    Array.prototype.forEach.call(document.querySelectorAll("[data-view]"), function (b) {
      b.addEventListener("click", function () { st.view = b.dataset.view; renderAll(); });
    });
    $("fControl").addEventListener("change", function () { st.ctrl = this.value; renderAll(); });
    $("fSource").addEventListener("change", function () { st.src = this.value; renderAll(); });
    $("fStatus").addEventListener("change", function () { st.status = this.value; renderAll(); });
    $("fEvidence").addEventListener("change", function () { st.ev = this.value; renderAll(); });
    $("fSetting").addEventListener("change", function () { st.set = this.value; renderAll(); });
    $("fUs").addEventListener("change", function () { st.us = this.value; renderAll(); });
    $("reset").addEventListener("click", function () { history.replaceState(null, "", location.pathname); readHash(); renderAll(); });
    $("share").addEventListener("click", function () { writeHash(); copy(location.href, this, "Link copied"); });
    $("copyCite").addEventListener("click", function () { copy(citeText(), this, "Copied"); });
    $("search").addEventListener("input", function () { st.q = this.value.trim(); renderTable(); writeHash(); });
    Array.prototype.forEach.call(document.querySelectorAll("th[data-sort]"), function (th) {
      th.addEventListener("click", function () { var k = th.dataset.sort; st.dir = st.sort === k ? -st.dir : 1; st.sort = k; renderTable(); });
    });
    $("dClose").addEventListener("click", closeCase);
    $("drawer").addEventListener("click", function (e) { if (e.target === this) closeCase(); });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") closeCase();
      if (!$("drawer").hidden) return;
      if ((e.key === "ArrowLeft" || e.key === "ArrowRight") && (document.activeElement === $("chart") || document.activeElement === document.body)) {
        var i = dayIdx[st.day] + (e.key === "ArrowLeft" ? -1 : 1);
        if (i >= dayIdx[st.from] && i <= dayIdx[st.to]) { st.day = days[i].date; renderChart(); renderDay(); writeHash(); }
      }
    });
    document.body.addEventListener("click", function (e) {
      var t = e.target.closest("[data-case]"); if (t) { e.preventDefault(); openCase(+t.dataset.case); }
      var d = e.target.closest("[data-goday]"); if (d) { e.preventDefault(); closeCase(); st.day = d.dataset.goday; if (st.day < st.from) st.from = st.day; renderAll(); $("chart").scrollIntoView({ behavior: "smooth", block: "center" }); }
    });
  }
  function copy(text, btn, msg) {
    var old = btn.textContent;
    (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(function () { btn.textContent = msg; }, function () { window.prompt("Copy:", text); })
      .then(function () { setTimeout(function () { btn.textContent = old; }, 1600); });
  }
  function clampDay() { if (!st.day || st.day < st.from || st.day > st.to) st.day = st.to; }

  function renderAll() {
    clampDay();
    $("from").value = st.from; $("to").value = st.to;
    Array.prototype.forEach.call(document.querySelectorAll("[data-range]"), function (b) {
      var r = b.dataset.range, last = days[days.length - 1].date, f = r === "all" ? days[0].date : r === "live" ? meta.live_counting_start : addDays(last, -(+r - 1));
      b.classList.toggle("on", st.to === last && st.from === f);
    });
    Array.prototype.forEach.call(document.querySelectorAll("[data-view]"), function (b) { var on = b.dataset.view === st.view; b.classList.toggle("on", on); b.setAttribute("aria-pressed", on ? "true" : "false"); });
    Array.prototype.forEach.call(document.querySelectorAll("#legend button[data-key]"), function (b) { b.setAttribute("aria-pressed", st.hide[b.dataset.key] ? "false" : "true"); });
    renderChart(); renderDay(); renderTable(); writeHash();
  }

  // counts for filtered cases on day i
  function countsAt(i) {
    var c = {}; G().forEach(function (g) { c[g.key] = 0; });
    for (var j = 0; j < cases.length; j++) { var k = layerAt[j][i]; if (k && caseVisible(cases[j])) c[k]++; }
    return c;
  }
  function allAt(i) { var n = 0; for (var j = 0; j < cases.length; j++) if (inAll[j][i] && caseVisible(cases[j])) n++; return n; }
  // new cases per week (Monday start) or calendar month, by the date each case entered the record, stacked by group
  function periodStart(date, view) {
    if (view === "month") return date.slice(0, 8) + "01";
    var d = new Date(date + "T12:00:00Z"), wd = (d.getUTCDay() + 6) % 7; return addDays(date, -wd);
  }
  function newByPeriod(i0, i1, view) {
    var out = [], idx = {};
    for (var i = i0; i <= i1; i++) {
      var ps = periodStart(days[i].date, view);
      if (!(ps in idx)) { idx[ps] = out.length; out.push({ start: ps, k0: i - i0, k1: i - i0, c: {}, list: [] }); G().forEach(function (g) { out[out.length - 1].c[g.key] = 0; }); }
      out[idx[ps]].k1 = i - i0;
    }
    cases.forEach(function (c) {
      if (c.counted === false || !caseVisible(c)) return;
      var e = entered(c); if (!(e in dayIdx) || dayIdx[e] < i0 || dayIdx[e] > i1) return;
      var b = out[idx[periodStart(e, view)]]; var g = v2() ? evGroup(c) : NAME2KEY[c.layer_now];
      if (b && g) { b.c[g]++; b.list.push(c); }
    });
    return out;
  }

  // ---------- chart ----------
  function renderChart() {
    var svg = $("chart"), strip = $("strip");
    var W = svg.clientWidth || 800, H = svg.clientHeight || 420, small = W < 560;
    var m = { l: small ? 34 : 52, r: small ? 8 : 16, t: 12, b: small ? 30 : 36 };
    svg.setAttribute("viewBox", "0 0 " + W + " " + H); svg.innerHTML = "";
    var i0 = dayIdx[st.from], i1 = dayIdx[st.to], n = i1 - i0 + 1;
    var vis = G().filter(function (l) { return !st.hide[l.key]; });
    var bars = st.view !== "total";
    var stacks = [], ymax = 1, periods = null;
    for (var i = i0; i <= i1; i++) {
      var c = countsAt(i), s = 0, row = { c: c };
      vis.forEach(function (l) { row[l.key + "0"] = s; s += c[l.key]; row[l.key + "1"] = s; });
      row.top = s; row.all = allAt(i); stacks.push(row);
      if (!bars) ymax = Math.max(ymax, s, allShown() ? row.all : 0);
    }
    if (bars) {
      periods = newByPeriod(i0, i1, st.view);
      periods.forEach(function (b) { var s2 = 0; vis.forEach(function (l) { b[l.key + "0"] = s2; s2 += b.c[l.key]; b[l.key + "1"] = s2; }); b.top = s2; if (s2 > ymax) ymax = s2; });
    }
    var step = ymax <= 6 ? 1 : ymax <= 15 ? 2 : ymax <= 40 ? 5 : 10;
    var yTop = Math.ceil((ymax * 1.08) / step) * step;
    var pw = W - m.l - m.r, ph = H - m.t - m.b;
    var X = function (k) { return m.l + (k / n) * pw; }; // k = offset from i0 (step start)
    var Y = function (v) { return m.t + ph - (v / yTop) * ph; };
    // defs: fill patterns, so that the groups can be told apart without colour
    var defs = el("defs", {}, svg);
    G().forEach(function (l, li) {
      var p = el("pattern", { id: "p-" + l.key, patternUnits: "userSpaceOnUse", width: 8, height: 8 }, defs);
      el("rect", { width: 8, height: 8, fill: l.color }, p);
      var stroke = li < 2 ? "var(--pat-light)" : "var(--pat-dark)";
      if (l.pat === "x") { el("path", { d: "M0 0L8 8M8 0L0 8", stroke: stroke, "stroke-width": 0.8 }, p); }
      else if (l.pat === "h") { el("path", { d: "M0 4H8", stroke: stroke, "stroke-width": 0.8 }, p); }
      else if (l.pat === "d") { el("circle", { cx: 4, cy: 4, r: 0.9, fill: stroke }, p); }
      else if (l.pat === "s") { el("path", { d: "M0 8L8 0", stroke: stroke, "stroke-width": 0.8 }, p); }
      else { el("circle", { cx: 4, cy: 4, r: 2, fill: "none", stroke: stroke, "stroke-width": 0.7 }, p); }
    });
    el("rect", { x: m.l, y: m.t, width: pw, height: ph, fill: "var(--c-plot)" }, svg);
    var g = el("g", { class: "grid" }, svg);
    for (var v = 0; v <= yTop; v += step) {
      el("line", { x1: m.l, x2: m.l + pw, y1: Y(v), y2: Y(v) }, g);
      var t = el("text", { x: m.l - 5, y: Y(v) + 4, "text-anchor": "end" }, svg); t.textContent = v;
    }
    function shade(a, b, op, label) {
      var ia = Math.max(dayIdx[a], i0), ib = Math.min(dayIdx[b], i1);
      if (ia === undefined || ib === undefined || ia > ib) return;
      el("rect", { x: X(ia - i0), y: m.t, width: X(ib - i0 + 1) - X(ia - i0), height: ph, fill: "var(--c-shade)", opacity: op }, svg);
      if (label && small) label = "Reconstructed";
      if (label && X(ib - i0 + 1) - X(ia - i0) > (small ? 80 : 300)) {
        var tx = el("text", { x: (X(ia - i0) + X(ib - i0 + 1)) / 2, y: m.t + 16, "text-anchor": "middle", "font-style": "italic", fill: "var(--c-shade-text)" }, svg); tx.textContent = label;
      }
    }
    shade(meta.series_start, meta.reconstructed_until, 0.28, "Reconstructed after the fact (daily counting from Sep 10)");
    shade(meta.skipped_counts[0], meta.skipped_counts[meta.skipped_counts.length - 1], 0.3);
    if (!bars) {
      vis.forEach(function (l) {
        var top = "", bot = "";
        stacks.forEach(function (r, k) { top += (k ? "L" : "M") + X(k) + " " + Y(r[l.key + "1"]) + "H" + X(k + 1); });
        for (var k = stacks.length - 1; k >= 0; k--) { bot += "L" + X(k + 1) + " " + Y(stacks[k][l.key + "0"]) + "H" + X(k); }
        el("path", { d: top + bot + "Z", fill: "url(#p-" + l.key + ")", stroke: "none" }, svg).appendChild(titleEl(l.name));
        el("path", { d: top, fill: "none", stroke: "var(--c-edge)", "stroke-width": 0.6 }, svg);
      });
      // the all-time total (every case on record) is a line; in the evidence view the stack below it is the open stock
      var tl = "", key = v2() ? "all" : "top";
      if (!v2() || allShown() || filtersOn()) {
        stacks.forEach(function (r, k) { tl += (k ? "L" : "M") + X(k) + " " + Y(v2() ? r.all : r.top) + "H" + X(k + 1); });
        el("path", { d: tl, fill: "none", stroke: "var(--c-total)", "stroke-width": 2.2 }, svg);
      }
    } else {
      periods.forEach(function (b) {
        var x0 = X(b.k0) + 1, w = Math.max(2, X(b.k1 + 1) - X(b.k0) - 2);
        vis.forEach(function (l) {
          if (!b.c[l.key]) return;
          el("rect", { x: x0, y: Y(b[l.key + "1"]), width: w, height: Y(b[l.key + "0"]) - Y(b[l.key + "1"]), fill: "url(#p-" + l.key + ")", stroke: "var(--c-edge)", "stroke-width": 0.6 }, svg)
            .appendChild(titleEl((st.view === "month" ? "Month of " : "Week of ") + fmt(b.start, true) + ": " + b.c[l.key] + " new, " + l.name));
        });
      });
    }
    // coverage break: live counting began on this day
    var lk = dayIdx[meta.live_counting_start];
    if (lk !== undefined && lk >= i0 && lk <= i1) {
      var lx = X(lk - i0);
      el("line", { x1: lx, x2: lx, y1: m.t, y2: m.t + ph, stroke: "var(--c-total)", "stroke-width": 1.4, "stroke-dasharray": "5 3" }, svg);
      var lt = el("text", { x: lx + 4, y: m.t + 30, "text-anchor": "start", fill: "var(--c-label)", "font-size": 11 }, svg);
      lt.textContent = small ? "Live counting begins" : "Live counting begins: coverage increased; earlier counts are incomplete.";
      if (lx + (small ? 120 : 400) > m.l + pw) { lt.setAttribute("text-anchor", "end"); lt.setAttribute("x", lx - 4); }
    }
    var ax = el("g", { class: "axis" }, svg);
    el("line", { x1: m.l, x2: m.l + pw, y1: m.t + ph, y2: m.t + ph }, ax);
    var lastX = -999;
    for (var k = 0; k < n; k++) {
      var d = days[i0 + k].date, dd = +d.slice(8);
      var tick = n > 75 ? dd === 1 : n > 20 ? new Date(d + "T12:00:00Z").getUTCDay() === 1 : true;
      if (!tick || X(k) - lastX < (small ? 34 : 44)) continue;
      lastX = X(k);
      el("line", { x1: X(k), x2: X(k), y1: m.t + ph, y2: m.t + ph + 4 }, ax);
      var tt = el("text", { x: X(k), y: m.t + ph + 16, "text-anchor": "middle" }, svg); tt.textContent = fmt(d);
    }
    if (!small) {
      var yl = el("text", { x: 12, y: m.t + ph / 2, transform: "rotate(-90 12 " + (m.t + ph / 2) + ")", "text-anchor": "middle", fill: "var(--c-label)" }, svg);
      yl.textContent = bars ? "New cases per " + st.view : v2() ? "Open threat vectors (stacked by evidence group)" : "Disclosed cases (stacked by category)";
    }
    var si = dayIdx[st.day] - i0;
    if (si >= 0 && si < n) {
      el("rect", { x: X(si), y: m.t, width: Math.max(2, X(si + 1) - X(si)), height: ph, fill: "var(--c-mark)", opacity: 0.18 }, svg);
      el("line", { x1: X(si + 0.5), x2: X(si + 0.5), y1: m.t, y2: m.t + ph, stroke: "var(--c-mark)", "stroke-width": 1, "stroke-dasharray": "3 3" }, svg);
    }
    var hov = el("rect", { class: "hover-band", x: 0, y: m.t, width: 0, height: ph, fill: "var(--c-mark)", opacity: 0, "pointer-events": "none" }, svg);
    var hovLine = el("line", { class: "hover-band", x1: 0, x2: 0, y1: m.t, y2: m.t + ph, stroke: "var(--c-mark)", "stroke-width": 1, opacity: 0, "pointer-events": "none" }, svg);
    function periodOf(k) { for (var q = 0; q < periods.length; q++) if (k >= periods[q].k0 && k <= periods[q].k1) return periods[q]; return null; }
    function showHover(k) {
      var a = k, b = k; if (bars) { var pb = periodOf(k); a = pb.k0; b = pb.k1; }
      hov.setAttribute("x", X(a)); hov.setAttribute("width", Math.max(2, X(b + 1) - X(a))); hov.setAttribute("opacity", 0.09);
      hovLine.setAttribute("x1", X(k + 0.5)); hovLine.setAttribute("x2", X(k + 0.5)); hovLine.setAttribute("opacity", 0.45);
    }
    function hideHover() { hov.setAttribute("opacity", 0); hovLine.setAttribute("opacity", 0); }
    var ov = el("rect", { x: m.l, y: 0, width: pw, height: H, fill: "transparent", style: "cursor:crosshair" }, svg);
    var tip = $("tip");
    function idxFromEvent(e) {
      var r = svg.getBoundingClientRect(); var px = (e.clientX - r.left) * (W / r.width);
      var k = Math.floor(((px - m.l) / pw) * n); return Math.max(0, Math.min(n - 1, k));
    }
    var tipRow = function (l, v) { return '<span class="tip-row"><i class="tip-sw" style="background:' + l.color + '"></i>' + esc(l.name) + ': <b>' + v + '</b></span>'; };
    function showTip(k, cx, cy, pinned) {
      var r = stacks[k], d = days[i0 + k], html;
      showHover(k);
      tip.hidden = false;
      if (bars) {
        var pb = periodOf(k);
        html = "<b>" + (st.view === "month" ? "Month of " : "Week of ") + fmt(pb.start, true) + "</b>" + '<span class="tip-rows">' + vis.slice().reverse().map(function (l) { return tipRow(l, pb.c[l.key]); }).join("") + "</span><b>New cases: " + pb.top + "</b>";
      } else {
        html = "<b>" + fmt(d.date, true) + '</b> · <span class="tip-atcon" data-lvl="' + d.threat_level + '" style="background:' + (TCOL[d.threat_level] || "#666") + '">ATCON ' + d.threat_level + "</span>" +
          '<span class="tip-rows">' + vis.slice().reverse().map(function (l) { return tipRow(l, r.c[l.key]); }).join("") + "</span>" +
          (v2() ? "<b>Open (shown): " + r.top + "</b><b>All-time total" + (filtersOn() ? " (filtered)" : "") + ": " + r.all + "</b>" : "<b>" + (allShown() ? "All-time total" : "Total shown") + ": " + r.top + "</b>");
      }
      tip.innerHTML = html + (pinned ? '<span class="tip-pin">Tap again to open this day\'s details</span>' : "");
      var wr = $("chart").parentNode.getBoundingClientRect();
      var tw = tip.offsetWidth || 220, th = tip.offsetHeight || 120;
      var x = cx - wr.left + 16;
      if (x + tw + 8 > wr.width) x = cx - wr.left - tw - 16;
      if (x < 4) x = 4;
      var y = cy - wr.top + 12;
      if (y + th + 4 > wr.height) y = Math.max(4, cy - wr.top - th - 12);
      tip.style.left = x + "px"; tip.style.top = y + "px";
    }
    ov.addEventListener("pointermove", function (e) {
      if (e.pointerType !== "mouse") return;
      showTip(idxFromEvent(e), e.clientX, e.clientY, false);
    });
    ov.addEventListener("pointerleave", function (e) { if (e.pointerType === "mouse") { tip.hidden = true; hideHover(); } });
    var touchStart = null;
    ov.addEventListener("pointerdown", function (e) { touchStart = e.pointerType === "mouse" ? null : { x: e.clientX, y: e.clientY }; });
    ov.addEventListener("click", function (e) {
      var k = idxFromEvent(e);
      if (bars) k = periodOf(k).k1; // a bar selects the last day of its period
      var d = days[i0 + k].date;
      var touch = e.pointerType === "touch" || e.pointerType === "pen" || (touchStart !== null);
      if (touch && st.day !== d && st.preview !== d) {
        st.preview = d; showTip(k, e.clientX || 0, e.clientY || 0, true);
        return;
      }
      st.preview = null;
      st.day = d; tip.hidden = true; hideHover(); renderChart(); renderDay(); writeHash();
      if (window.innerWidth <= 900) $("dayPanel").scrollIntoView({ behavior: "smooth", block: "start" });
    });
    var lastC = stacks[stacks.length - 1].c;
    G().forEach(function (l) { var s3 = document.querySelector('[data-n="' + l.key + '"]'); if (s3) s3.textContent = lastC[l.key]; });
    var last = stacks[stacks.length - 1];
    $("totN").textContent = v2() ? last.all : last.top;
    $("totLabel").textContent = v2() ? (filtersOn() ? "All-time total (filtered)" : "All-time total") : allShown() ? "All-time total" : "Total of shown categories";
    describeChart(svg, stacks, periods, vis);
    renderStrip(strip, W, m, i0, n, X);
    st.periods = periods;
  }
  // a text alternative for the chart: the figures it shows, not just its type
  function describeChart(svg, stacks, periods, vis) {
    var last = stacks[stacks.length - 1], d = days[dayIdx[st.to]];
    var parts = vis.slice().reverse().map(function (l) { return last.c[l.key] + " " + l.name.toLowerCase(); }).join(", ");
    var txt;
    if (periods) {
      var tot = periods.reduce(function (a, b) { return a + b.top; }, 0), mx = periods.reduce(function (a, b) { return b.top > a.top ? b : a; }, periods[0]);
      txt = "Bar chart of new cases per " + st.view + " from " + fmt(st.from, true) + " to " + fmt(st.to, true) + ": " + tot + " new cases in " + periods.length + " periods; the most in one " + st.view + " was " + mx.top + " (" + fmt(mx.start, true) + ").";
    } else {
      txt = (v2() ? "Stacked step chart of open threat vectors by evidence group" : "Stacked step chart of disclosed cases by category") + " from " + fmt(st.from, true) + " to " + fmt(st.to, true) + ". On " + fmt(d.date, true) + ": " + parts + "; all-time total " + (v2() ? last.all : last.top) + ".";
    }
    txt += " Live counting began on " + fmt(meta.live_counting_start, true) + "; earlier values were reconstructed. The case table below lists every case.";
    svg.setAttribute("aria-label", txt);
  }
  function allShown() { return !Object.keys(st.hide).length && !filtersOn(); }
  function titleEl(t) { var e = el("title", {}); e.textContent = t; return e; }

  function renderStrip(svg, W, m, i0, n, X) {
    var H = 30; svg.setAttribute("viewBox", "0 0 " + W + " " + H); svg.innerHTML = "";
    for (var k = 0; k < n; k++) {
      var d = days[i0 + k];
      var r = el("rect", { x: X(k), y: 4, width: Math.max(0.5, X(k + 1) - X(k) + 0.3), height: 20, fill: TCOL[d.threat_level], opacity: d.reconstructed ? 0.55 : 1 }, svg);
      r.appendChild(titleEl(fmt(d.date, true) + ": ATCON " + d.threat_level + " (" + d.threat_level_name + ")"));
    }
    var prev = null;
    for (var k2 = 0; k2 < n; k2++) {
      var lv = days[i0 + k2].threat_level;
      if (lv !== prev && (k2 === 0 || X(k2) - X(k2 - 1) >= 0)) {
        var span = 0; while (k2 + span < n && days[i0 + k2 + span].threat_level === lv) span++;
        if (X(k2 + span) - X(k2) > 14) { var t = el("text", { x: (X(k2) + X(k2 + span)) / 2, y: 18, "text-anchor": "middle", fill: (lv === 1 ? "#fff" : "#111"), "font-weight": 700 }, svg); t.textContent = lv; }
      }
      prev = lv;
    }
    var si = dayIdx[st.day] - i0;
    if (si >= 0 && si < n) el("rect", { x: X(si) - 1, y: 1, width: Math.max(3, X(si + 1) - X(si) + 2), height: 26, fill: "none", stroke: "var(--c-strip-sel)", "stroke-width": 1.5 }, svg);
    var ov = el("rect", { x: m.l, y: 0, width: X(n) - m.l, height: H, fill: "transparent", style: "cursor:pointer" }, svg);
    ov.addEventListener("click", function (e) {
      var r = svg.getBoundingClientRect(), px = (e.clientX - r.left) * (W / r.width);
      var k = Math.max(0, Math.min(n - 1, Math.floor(((px - m.l) / (X(n) - m.l)) * n)));
      st.day = days[i0 + k].date; renderChart(); renderDay(); writeHash();
      if (window.innerWidth <= 900) $("dayPanel").scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }

  // ---------- day panel ----------
  function renderDay() {
    var i = dayIdx[st.day], d = days[i], c = countsAt(i);
    var h = "<h3>" + fmt(d.date, true) + "</h3>";
    h += '<div class="muted" style="font-size:12px">' + (d.reconstructed ? "Reconstructed after the fact" : d.count_taken ? "Count taken this day" : "No count this day; latest count carried forward") + "</div>";
    h += '<p style="margin:6px 0"><span class="lv" data-lvl="' + d.threat_level + '" style="background:' + TCOL[d.threat_level] + '">ATCON ' + d.threat_level + " · " + esc(d.threat_level_name) + "</span></p>";
    h += '<p style="font-size:13px;margin:4px 0">' + esc(d.threat_reason) + "</p>";
    if (d.level_drivers && d.level_drivers.length) h += '<p style="font-size:12px;margin:2px 0">Latest case setting the level: ' + d.level_drivers.map(function (n) { return "#" + n; }).join(", ") + "</p>";
    h += '<p style="font-size:12px;margin:2px 0">Cases rated above Level 5 on record by this day: ' + (d.harm_cases_known ? d.harm_cases_known.length : 0) + " · new cases in the last 7 days: " + d.new_cases_7d + "</p>";
    h += '<p style="font-size:12px;margin:2px 0 8px"><a href="#threat-method">How ATCON is set</a> · <a href="/atcon">About ATCON</a> · based on harm, not on how many cases are logged · uses the full dataset, not the filters</p>';
    if (filtersOn() || Object.keys(st.hide).length) h += '<p class="muted" style="font-size:12px;margin:0">Showing filtered cases only.</p>';
    if (st.view !== "total" && st.periods) {
      var pb = null; st.periods.forEach(function (b) { if (i - dayIdx[st.from] >= b.k0 && i - dayIdx[st.from] <= b.k1) pb = b; });
      if (pb) {
        h += '<div class="grp">New in the ' + st.view + " of " + fmt(pb.start, true) + " (" + pb.list.length + ")</div>";
        h += pb.list.length ? "<ul>" + pb.list.map(function (cs) { return '<li><button type="button" class="case-link" data-case="' + cs.case + '">' + cs.case + ". " + esc(cs.title) + "</button></li>"; }).join("") + "</ul>" : '<div class="muted" style="font-size:13px;margin:2px 0 8px">None</div>';
        h += '<div class="muted" style="font-size:12px;margin-top:8px">' + (v2() ? "Open on " : "On record on ") + fmt(d.date, true) + ":</div>";
      }
    }
    G().slice().reverse().forEach(function (l) {
      if (st.hide[l.key]) return;
      var list = [];
      for (var j = 0; j < cases.length; j++) if (layerAt[j][i] === l.key && caseVisible(cases[j])) list.push(cases[j]);
      h += '<div class="grp"><span class="pill"><i style="background:' + l.color + '"></i></span>' + esc(l.name) + " (" + c[l.key] + ")</div>";
      if (list.length) h += "<ul>" + list.map(function (cs) { return '<li><button type="button" class="case-link" data-case="' + cs.case + '">' + cs.case + ". " + esc(cs.title) + (entered(cs) === d.date ? " <b>(new)</b>" : "") + "</button></li>"; }).join("") + "</ul>";
      else h += '<div class="muted" style="font-size:13px;margin:2px 0 8px">None</div>';
    });
    $("dayPanel").innerHTML = h;
  }

  // ---------- table ----------
  function renderRelated() {
    var rel = cases.filter(function (c) { return c.counted === false; });
    $("related").hidden = !rel.length; if (!rel.length) return;
    $("relatedCount").textContent = "(" + rel.length + ")";
    $("relatedList").innerHTML = rel.map(function (c) { return '<li><button type="button" class="case-link" data-case="' + c.case + '">' + c.case + ". " + esc(c.title) + "</button>" + (c.merged_into ? ' <span class="muted">(merged into case ' + c.merged_into + ")</span>" : "") + "</li>"; }).join("");
  }
  function renderControls() {
    var end = days[days.length - 1].date, months = [];
    for (var m = meta.series_start.slice(0, 7); m <= end.slice(0, 7);) {
      months.push(m); var y = +m.slice(0, 4), mo = +m.slice(5, 7) + 1; if (mo > 12) { mo = 1; y++; } m = y + "-" + (mo < 10 ? "0" : "") + mo;
    }
    function shift(iso, n) { var d = new Date(iso + "T12:00:00Z"); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); }
    var d90 = shift(end, -90), d180 = shift(end, -180), lessons = meta.control_lessons || {}, by = {};
    cases.forEach(function (c) { if (c.counted !== false) (by[c.control_type] = by[c.control_type] || []).push(c); });
    var types = Object.keys(by).sort(function (a, b) { return by[b].length - by[a].length || (a < b ? -1 : 1); });
    $("controlList").innerHTML = types.map(function (t) {
      var cs = by[t], recent = 0, before = 0, per = months.map(function () { return 0; });
      cs.forEach(function (c) {
        var e = entered(c); if (e > d90) recent++; else if (e > d180) before++;
        var i = months.indexOf(e.slice(0, 7)); if (i >= 0) per[i]++;
      });
      var mx = Math.max.apply(null, per) || 1, bw = 10;
      var spark = '<svg class="spark" width="' + (per.length * (bw + 2)) + '" height="28" aria-hidden="true" focusable="false">' + per.map(function (v, i) {
        var h = Math.round(24 * v / mx); return '<rect x="' + i * (bw + 2) + '" y="' + (26 - h) + '" width="' + bw + '" height="' + Math.max(h, v ? 2 : 1) + '"></rect>';
      }).join("") + "</svg>";
      var perText = months.map(function (m, i) { return fmtMonth(m) + ": " + per[i]; }).join(", ");
      var txt = lessons[t] ? "<p>" + esc(lessons[t]) + "</p>" : '<p class="muted"><em>Lessons and mitigations: not yet written. The editors will add this text.</em></p>';
      return '<div class="control-item"><h3>' + esc(t) + ' <span class="muted">(' + cs.length + ")</span></h3>" +
        "<p>" + recent + " logged in the last 90 days; " + before + " in the 90 days before. " + spark + ' <span class="muted spark-range" aria-hidden="true">' + fmtMonth(months[0]) + "–" + fmtMonth(months[months.length - 1]) + "</span>" + '<span class="sr-only">Cases logged per month: ' + esc(perText) + ".</span></p>" + txt + "</div>";
    }).join("");
  }
  function fmtMonth(m) { return new Date(m + "-15T12:00:00Z").toLocaleDateString("en-US", { month: "short", year: "numeric", timeZone: "UTC" }); }
  function renderTable() {
    var q = st.q.toLowerCase();
    var rows = cases.filter(caseVisible).filter(function (c) {
      if (c.counted === false) return false;
      if (entered(c) > st.to) return false;
      if (!q) return true;
      return [c.title, c.where, c.who, c.control, c.what_happened, c.outcome, c.domains.join(" "), c.control_type, c.source_type, c.layer_now].join(" ").toLowerCase().indexOf(q) >= 0;
    });
    var k = st.sort;
    rows.sort(function (a, b) { var x = a[k], y = b[k]; return (x < y ? -1 : x > y ? 1 : a.case - b.case) * st.dir; });
    var nCounted = cases.filter(function (c) { return c.counted !== false; }).length;
    $("caseCount").textContent = "(" + rows.length + " of " + nCounted + ")";
    $("caseRows").innerHTML = rows.map(function (c) {
      var l = v2() && evGroup(c) ? GKEY[evGroup(c)] : LKEY[NAME2KEY[c.layer_now]];
      var lab = v2() && evGroup(c) ? l.name + " · " + (c.status === "closed" ? "closed" : "open") : c.layer_now;
      return '<tr data-case="' + c.case + '" tabindex="0"><td>' + c.case + "</td><td>" + esc(c.title) + (attribution(c) ? '<div class="attr">Attributed to ' + esc(attribution(c)) + "</div>" : "") + '<div class="muted" style="font-size:12px">' + esc(c.domains.join(", ")) + '</div></td><td><span class="pill"><i style="background:' + l.color + '"></i>' + esc(lab) + '</span></td><td class="hide-s">' + esc(c.control_type) + '</td><td class="hide-s">' + esc(c.source_type) + "</td><td>" + fmt(c.logged_date, true) + "</td></tr>";
    }).join("");
  }

  // ---------- drawer ----------
  var lastFocus = null;
  function openCase(no, silent) {
    var c = caseByNo[no]; if (!c) return;
    st.kase = no; if (!silent) writeHash();
    lastFocus = document.activeElement;
    var l = LKEY[NAME2KEY[c.layer_now]];
    var h = '<div class="muted" style="font-size:13px">Case ' + c.case + " of " + cases.length + '</div><h2 id="dTitle">' + esc(c.title) + "</h2>";
    h += '<span class="pill" style="font-size:14px"><i style="background:' + l.color + '"></i>' + esc(c.layer_now) + (c.evidence_note ? " · evidence: " + esc(c.evidence_note) : "") + "</span>";
    if (c.evidence_level && c.evidence_level !== "unreviewed") h += '<p class="ev-line">Evidence: <b>' + esc((EVK[c.evidence_level] || {}).name || c.evidence_level) + "</b>" + (c.setting && c.setting !== "unreviewed" ? " · Setting: <b>" + esc((SETK[c.setting] || {}).name || c.setting) + "</b>" : "") + (c.status && c.status !== "unreviewed" ? " · Status: <b>" + esc(c.status) + "</b>" : "") + "</p>";
    h += "<dl>";
    h += "<dt>Where (site or organisation)</dt><dd>" + esc(c.where) + (c.domains.length ? '<br><span class="muted">Domains: ' + c.domains.map(function (d) { return '<a href="https://' + esc(d) + '" rel="noopener nofollow" target="_blank">' + esc(d) + "</a>"; }).join(", ") + "</span>" : "") + "</dd>";
    var usv = (c.us_nexus || []).filter(function (v) { return USN[v]; });
    if (usv.length) h += "<dt>US nexus</dt><dd>" + esc(usv.map(function (v) { return USN[v].name; }).join("; ")) + "</dd>";
    h += "<dt>Who</dt><dd>" + esc(c.who) + (attribution(c) ? '<br><span class="attr">Attributed to ' + esc(attribution(c)) + "</span>" : "") + "</dd>";
    h += "<dt>Control involved</dt><dd>" + esc(c.control) + ' <span class="muted">(' + esc(c.control_type) + ")</span></dd>";
    h += "<dt>What happened</dt><dd>" + esc(c.what_happened) + "</dd>";
    h += "<dt>Outcome and status</dt><dd>" + esc(c.outcome) + "</dd>";
    h += "<dt>Dates</dt><dd>First seen: " + esc(c.first_seen) + "<br>Logged: " + esc(c.logged_note) + "<br>Last seen: " + (c.last_seen_date ? fmt(c.last_seen_date, true) : "not stated") + (c.date_note ? '<br><span class="muted">Date note: ' + esc(c.date_note) + "</span>" : "") + (c.closed_date ? "<br>Closed: " + fmt(c.closed_date, true) : "") + "</dd>";
    h += '<dt>Category on the chart, by date</dt><dd class="hist">' + c.layer_history.map(function (x) { return '<a href="#" data-goday="' + x.date + '">' + fmt(x.date, true) + "</a>: " + esc(x.layer) + (x.date < meta.live_counting_start ? ' <span class="muted">(reconstructed after the fact)</span>' : ""); }).join("<br>") + "</dd>";
    h += "<dt>Kind of source</dt><dd>" + esc(c.source_type) + "</dd>";
    if (c.merged_into) h += '<dt>Merged</dt><dd>A later report of the same incident as <button type="button" class="case-link" data-case="' + c.merged_into + '">case ' + c.merged_into + '</button>, so it is counted once, there.</dd>';
    else if (c.counted === false) h += '<dt>Scope</dt><dd>Related, not counted: outside the inclusion rules, so excluded from every count.</dd>';
    if (c.org_responses && c.org_responses.length) h += '<dt>Statements from named organisations</dt><dd>' + c.org_responses.map(function (r) { return '<div class="org-resp"><b>' + esc(r.organisation) + "</b>" + (r.date ? ", " + fmt(r.date, true) : "") + ": " + esc(r.statement) + (r.url ? ' <a href="' + esc(r.url) + '" rel="noopener nofollow" target="_blank">(source)</a>' : "") + "</div>"; }).join("") + "</dd>";
    h += '<dt>Sources</dt><dd><ul class="src">' + c.sources.map(function (s) { return "<li>" + (s.url ? '<a href="' + esc(s.url) + '" rel="noopener nofollow" target="_blank">' + esc(s.url) + "</a>" : "") + (s.label ? " " + esc(s.label) : "") + (s.archive_url ? ' <a class="arch" href="' + esc(s.archive_url) + '" rel="noopener nofollow" target="_blank">(archived copy' + (s.archived_at ? ", " + fmt(s.archived_at, true) : "") + ")</a>" : "") + "</li>"; }).join("") + "</ul></dd>";
    h += "</dl>";
    var prev = caseByNo[no - 1], next = caseByNo[no + 1];
    h += '<p>' + (prev ? '<button type="button" class="linkish" data-case="' + prev.case + '">← Case ' + prev.case + "</button> " : "") + (next ? '<button type="button" class="linkish" data-case="' + next.case + '">Case ' + next.case + " →</button>" : "") + "</p>";
    h += '<p class="muted" style="font-size:12px">Descriptions are deliberately abstract: what kind of control was got around and what happened, never how to repeat it. © 2026 Social Impact Enterprises LLC, CC BY 4.0.</p>';
    $("dBody").innerHTML = h;
    $("drawer").hidden = false; document.body.style.overflow = "hidden";
    $("dClose").focus();
  }
  function closeCase() {
    if ($("drawer").hidden) return;
    $("drawer").hidden = true; document.body.style.overflow = ""; st.kase = null; writeHash();
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  document.addEventListener("keydown", function (e) { if (e.key === "Enter" && e.target.matches && e.target.matches("tr[data-case]")) openCase(+e.target.dataset.case); });

  // ---------- feedback ----------
  function buildFeedback() {
    var sel = $("fbCase"); if (!sel) return;
    var other = sel.querySelector('option[value="Other"]');
    cases.slice().sort(function (a, b) { return a.case - b.case; }).forEach(function (c) {
      var o = document.createElement("option");
      o.value = "Case " + c.case + ": " + c.title;
      o.textContent = c.case + ". " + c.title;
      sel.insertBefore(o, other);
    });
    function syncOrg() { $("fbOrgNote").hidden = $("fbType").value.indexOf("Named organisation") !== 0; }
    $("fbType").addEventListener("change", syncOrg); syncOrg();
    function syncOther() { var on = sel.value === "Other"; $("fbOtherRow").hidden = !on; $("fbOther").disabled = !on; }
    sel.addEventListener("change", syncOther); syncOther();
    function thanks() {
      if (location.hash !== "#feedback-thanks") return;
      var t = $("feedback-thanks"); t.hidden = false;
      $("feedbackForm").hidden = true;
      t.scrollIntoView({ block: "start" }); t.focus({ preventScroll: true });
    }
    window.addEventListener("hashchange", thanks);
    thanks();
    // Send to the first-party endpoint; if it is not configured or not reachable, submit the form as before
    // (FormSubmit). Without JavaScript the form posts to FormSubmit directly.
    var form = $("feedbackForm"), shown = Date.now(), sending = false;
    form.addEventListener("submit", function (ev) {
      if (form.dataset.fallback === "1") return;
      ev.preventDefault(); if (sending) return; sending = true;
      var data = {}; new FormData(form).forEach(function (v, k) { data[k] = v; });
      data._elapsed_ms = Date.now() - shown;
      function fallback() { form.dataset.fallback = "1"; sending = false; form.submit(); }
      if (!window.fetch) return fallback();
      fetch("/api/feedback", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })
        .then(function (r) {
          if (r.ok) { form.reset(); history.replaceState(null, "", "#feedback-thanks"); thanks(); sending = false; }
          else if (r.status === 400) { sending = false; return r.json().then(function (j) { var e = $("fbError"); e.textContent = j.error === "too_fast" ? "Please take a moment before sending." : "Please check the form and try again."; e.hidden = false; }); }
          else fallback();
        }).catch(fallback);
    });
  }
})();
