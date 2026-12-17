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


def build(root, meta, cases, rows):
    n = corrections_page(root)
    return {"corrections": n}
