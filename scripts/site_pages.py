"""Generated pages and files for the AgentWatch site. Called by scripts/threat_level.py on every build.

Copyright (c) 2026 Social Impact Enterprises LLC. Code: MIT License. Content: CC BY 4.0.

Never edit the files this writes; change the data, CHANGELOG.md or this script and rebuild.
"""
import html
import os
import re

import model

E = html.escape


def page(title, path, body, description, extra_head=""):
    """A full page in the same frame as /atcon: shared header, notice, footer."""
    canon = model.SITE + path
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)} · AgentWatch</title>
<meta name="description" content="{E(description)}">
<link rel="canonical" href="{canon}">
<meta property="og:title" content="{E(title)} · AgentWatch">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{model.SITE}/og.png">
<meta name="copyright" content="© 2026 Social Impact Enterprises LLC">
<link rel="license" href="https://creativecommons.org/licenses/by/4.0/">
<link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png" sizes="180x180">
<link rel="manifest" href="/site.webmanifest">
<link rel="alternate" type="application/atom+xml" title="AgentWatch: new and updated cases" href="/feed.xml">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#f4efe6" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#14171b" data-dark="1" media="(prefers-color-scheme: dark)">
<script src="/theme.js"></script>
<link rel="stylesheet" href="/style.css">
{extra_head}</head>
<body>
<header id="siteHeader"></header>
<main class="page-main">
{prerelease()}
{body}
</main>
<footer class="foot">
<div class="foot-inner">
  <a class="foot-sie" href="https://sie.life" rel="noopener"><img src="/assets/sie-logo.png" width="500" height="500" alt="Social Impact Enterprises" loading="lazy" decoding="async"></a>
  <div class="foot-text">
  <p><strong>© 2026 Social Impact Enterprises LLC.</strong> Text, data, chart and PDF licensed under <a href="https://creativecommons.org/licenses/by/4.0/" rel="license">Creative Commons Attribution 4.0 International (CC BY 4.0)</a>: free to use, share and adapt for any purpose, with full attribution. Website code under the MIT License. <a href="https://www.sie.life">www.sie.life</a></p>
  <p><a href="/#feedback">Feedback</a> · Contact: <a href="mailto:agentwatch@sie.life">agentwatch@sie.life</a> · <a href="/about">About</a> · <a href="/corrections">Corrections</a></p>
  <p class="muted"><a href="/">Back to the AgentWatch chart</a></p>
  <p class="muted">Method version {model.METHOD_VERSION} (pre-release) · <a href="{model.REPO}/blob/main/docs/METHOD_CHANGELOG.md">Method changelog</a></p>
  </div>
</div>
</footer>
<script src="/header.js"></script>
</body>
</html>
"""


def prerelease():
    return (f'<p class="prerelease" role="note"><strong>Pre-release (alpha):</strong> definitions, methods and threat '
            f'criteria may change before the beta. Method version <span class="mv">{model.METHOD_VERSION}</span>; see the '
            f'<a href="{model.REPO}/blob/main/docs/METHOD_CHANGELOG.md">method changelog</a>.</p>')


def write(root, rel, text):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)


def changelog_entries(root):
    """Parse CHANGELOG.md into (section, tag, text) items."""
    out, section = [], ""
    for line in open(os.path.join(root, "CHANGELOG.md"), encoding="utf-8").read().splitlines():
        if line.startswith("## "):
            section = line[3:].strip()
        m = re.match(r"^- \*\*(\w+)\*\* (.*)$", line)
        if m:
            out.append([section, m.group(1), m.group(2)])
        elif line.startswith("  ") and out:
            out[-1][2] += " " + line.strip()
    return out


def md_inline(t):
    t = E(t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)


def corrections_page(root):
    items = [e for e in changelog_entries(root) if e[1] == "correction"]
    rows = []
    for section, _, text in items:
        m = re.match(r"^(\d{4}-\d{2}-\d{2}):\s*(.*)$", text)
        date, txt = (m.group(1), m.group(2)) if m else ("", text)
        rows.append(f"<li><time datetime=\"{date}\">{date or E(section)}</time>: {md_inline(txt)}</li>")
    body = f"""<h1>Corrections</h1>
<p>A dated log of corrections to AgentWatch data and pages, newest first. It is generated from the entries tagged
<em>correction</em> in the <a href="{model.REPO}/blob/main/CHANGELOG.md">changelog</a>. Changes to the method itself
are in the <a href="{model.REPO}/blob/main/docs/METHOD_CHANGELOG.md">method changelog</a>.</p>
<p>Found an error, or are you a named organisation that wants to request a correction or add a statement?
Use the <a href="/#feedback">feedback form</a> and choose "Named organisation", or email
<a href="mailto:agentwatch@sie.life">agentwatch@sie.life</a>.</p>
<ul class="corrections">
{chr(10).join(rows) if rows else "<li>No corrections yet.</li>"}
</ul>"""
    write(root, "corrections/index.html", page("Corrections", "/corrections", body,
                                              "Dated log of corrections to AgentWatch data and pages."))
    return len(rows)


# ---------- monthly briefs (/briefs/YYYY-MM) ----------
def _months(start, end):
    y, m = int(start[:4]), int(start[5:7])
    while f"{y:04d}-{m:02d}" <= end[:7]:
        yield f"{y:04d}-{m:02d}"
        m += 1
        if m > 12:
            y, m = y + 1, 1


def _month_name(ym):
    import datetime as dt
    return dt.date(int(ym[:4]), int(ym[5:7]), 1).strftime("%B %Y")


def _n(k, one, many=None):
    return f"{k} {one if k == 1 else (many or one + 's')}"


def _case_li(c):
    return f'<li><a href="/#case={c["case"]}">{c["case"]}. {E(c["title"])}</a></li>'


def _confirmed_real_world(c):
    return (c.get("evidence_level") in ("operator_acknowledged", "third_party_verified")
            and c.get("setting") in ("production_in_the_wild", "operator_internal"))


def brief_page(root, meta, cases, ym, prev_ym, next_ym, end):
    """One month's brief. Templated, factual sentences only: counts and lists taken from the data."""
    counted = [c for c in cases if c.get("counted", True)]
    entered = lambda c: c["layer_history"][0]["date"] if c["layer_history"] else c["logged_date"]  # noqa: E731
    new = sorted((c for c in counted if entered(c)[:7] == ym), key=lambda c: c["case"])
    adopted = bool(meta.get("evidence_model", {}).get("adopted"))
    moves = []  # category changes after a case was first logged
    for c in counted:
        for prev, h in zip(c["layer_history"], c["layer_history"][1:]):
            if h["date"][:7] == ym:
                moves.append((h["date"], c, prev["layer"], h["layer"]))
    moves.sort(key=lambda m: (m[0], m[1]["case"]))
    closed = [m for m in moves if m[3] == "Closed"]
    partial = ym == end[:7]
    out = [f"<h1>AgentWatch monthly brief: {_month_name(ym)}</h1>",
           f'<p class="muted">Generated from the AgentWatch data{" (month to date, as of " + end + ")" if partial else ""}. '
           "Every sentence below is a count or list taken from the data; none is an assessment. "
           "Counts reflect public disclosure and how closely we watch, not the true rate of incidents.</p>",
           "<h2>New cases</h2>",
           f"<p>{_n(len(new), 'case was', 'cases were')} logged in {_month_name(ym)}.</p>"]
    if new:
        out.append('<ul class="brief-list">' + "".join(_case_li(c) for c in new) + "</ul>")
        by = {}
        for c in new:
            by[c["control_type"]] = by.get(c["control_type"], 0) + 1
        out.append("<p>By type of control: " + "; ".join(f"{E(k)} {v}" for k, v in sorted(by.items(), key=lambda kv: (-kv[1], kv[0]))) + ".</p>")
    out.append("<h2>Confirmed real-world incidents</h2>")
    if adopted:
        crw = [c for c in new if _confirmed_real_world(c)]
        out.append(f"<p>{_n(len(crw), 'of the new cases is a confirmed real-world incident', 'of the new cases are confirmed real-world incidents')} "
                   "(operator acknowledged or third-party verified, on real systems).</p>")
        if crw:
            out.append('<ul class="brief-list">' + "".join(_case_li(c) for c in crw) + "</ul>")
    else:
        ic = [c for c in new if c["layer_history"] and c["layer_history"][0]["layer"] == "Independently confirmed"]
        up = [m for m in moves if m[3] == "Independently confirmed"]
        out.append("<p>The evidence model that separates confirmed real-world incidents is under editorial review, so this "
                   f"brief uses the published categories. {_n(len(ic), 'new case was', 'new cases were')} logged as "
                   f"independently confirmed, and {_n(len(up), 'earlier case moved', 'earlier cases moved')} to that category.</p>")
        if ic or up:
            out.append('<ul class="brief-list">' + "".join(_case_li(c) for c in ic + [m[1] for m in up]) + "</ul>")
    out.append("<h2>Cases closed</h2>")
    out.append(f"<p>{_n(len(closed), 'case was', 'cases were')} closed in {_month_name(ym)}.</p>")
    if closed:
        out.append('<ul class="brief-list">' + "".join(_case_li(m[1]) for m in closed) + "</ul>")
    other = [m for m in moves if m[3] != "Closed" and m[3] != "Independently confirmed"]
    out.append("<h2>Other category changes</h2>")
    if other:
        out.append('<ul class="brief-list">' + "".join(
            f'<li>{m[0]}: <a href="/#case={m[1]["case"]}">case {m[1]["case"]}</a> moved from {E(m[2])} to {E(m[3])}.</li>'
            for m in other) + "</ul>")
    else:
        out.append("<p>No other case changed category this month.</p>")
    out.append("<h2>Severity changes</h2>")
    reviewed = [c for c in counted if c.get("severity", model.UNREVIEWED) != model.UNREVIEWED]
    if reviewed:
        out.append(f"<p>{_n(len(reviewed), 'case has', 'cases have')} a reviewed severity. The data does not yet record "
                   "dated severity changes, so none are listed. Severity is recorded as data only and does not affect ATCON.</p>")
    else:
        out.append("<p>Per-case severity has not been reviewed yet, so no severity changes are recorded. Severity is "
                   "recorded as data only and does not affect ATCON.</p>")
    nav = []
    if prev_ym:
        nav.append(f'<a href="/briefs/{prev_ym}">&larr; {_month_name(prev_ym)}</a>')
    nav.append('<a href="/briefs/">All briefs</a>')
    if next_ym:
        nav.append(f'<a href="/briefs/{next_ym}">{_month_name(next_ym)} &rarr;</a>')
    out.append('<p class="brief-nav">' + " · ".join(nav) + "</p>")
    write(root, f"briefs/{ym}/index.html", page(f"Monthly brief, {_month_name(ym)}", f"/briefs/{ym}", "\n".join(out),
                                                 f"AgentWatch cases logged, confirmed and closed in {_month_name(ym)}."))
    return len(new)


def briefs(root, meta, cases):
    end = meta["series_end"]
    months = list(_months(meta["series_start"], end))
    counts = {}
    for i, ym in enumerate(months):
        counts[ym] = brief_page(root, meta, cases, ym, months[i - 1] if i else None,
                                months[i + 1] if i + 1 < len(months) else None, end)
    body = ("<h1>Monthly briefs</h1><p>One page per month, generated from the data: new cases, confirmed incidents, "
            "cases closed and changes. Templated and factual; no assessment.</p><ul class=\"brief-list\">"
            + "".join(f'<li><a href="/briefs/{ym}">{_month_name(ym)}</a> <span class="muted">({_n(counts[ym], "new case")})</span></li>'
                      for ym in reversed(months)) + "</ul>")
    write(root, "briefs/index.html", page("Monthly briefs", "/briefs/", body, "Monthly AgentWatch briefs generated from the data."))
    return months


def build(root, meta, cases, rows):
    n = corrections_page(root)
    months = briefs(root, meta, cases)
    return {"corrections": n, "briefs": months}
