/* AgentWatch theme: Auto (follows prefers-color-scheme) / Light / Dark, saved in localStorage.
   Loaded blocking in <head> so the theme is set before first paint. MIT License. */
(function () {
  "use strict";
  var KEY = "aw-theme", root = document.documentElement;
  var mq = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;
  function pref() { try { var v = localStorage.getItem(KEY); return v === "light" || v === "dark" ? v : "auto"; } catch (e) { return "auto"; } }
  function apply(p) {
    var dark = p === "dark" || (p === "auto" && mq && mq.matches);
    root.setAttribute("data-theme", dark ? "dark" : "light");
    root.setAttribute("data-theme-pref", p);
    var cs = document.querySelector('meta[name="color-scheme"]');
    if (cs) cs.setAttribute("content", p === "auto" ? "light dark" : p);
    var metas = document.querySelectorAll('meta[name="theme-color"]');
    for (var i = 0; i < metas.length; i++) {
      var m = metas[i], md = m.getAttribute("data-dark") === "1";
      if (p === "auto") m.setAttribute("media", md ? "(prefers-color-scheme: dark)" : "(prefers-color-scheme: light)");
      else m.setAttribute("media", (md === (p === "dark")) ? "all" : "not all");
    }
    var btns = document.querySelectorAll(".sh-theme-opts button[data-theme-set]");
    for (var j = 0; j < btns.length; j++) btns[j].setAttribute("aria-pressed", btns[j].getAttribute("data-theme-set") === p ? "true" : "false");
  }
  window.AWTheme = {
    get: pref,
    set: function (p) { if (p !== "light" && p !== "dark") p = "auto"; try { localStorage.setItem(KEY, p); } catch (e) {} apply(p); },
    refresh: function () { apply(pref()); }
  };
  apply(pref());
  if (mq) { var onChange = function () { if (pref() === "auto") apply("auto"); }; if (mq.addEventListener) mq.addEventListener("change", onChange); else if (mq.addListener) mq.addListener(onChange); }
  window.addEventListener("storage", function (e) { if (e.key === KEY) apply(pref()); });
})();
