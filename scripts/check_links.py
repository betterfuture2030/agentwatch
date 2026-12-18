#!/usr/bin/env python3
"""Check every case source link. Used by the weekly link-check workflow.

Copyright (c) 2026 Social Impact Enterprises LLC. Code: MIT License.

    python3 scripts/check_links.py [--report FILE]

401, 403 and 429 mean the site blocks automated clients: they are reported as "blocked, unverified", never as
dead. Only links that fail in other ways (404, 410, 5xx, DNS or connection errors) are "broken". Exit code 1
when at least one link is broken, so the workflow can open an issue listing them.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model  # noqa: E402

BLOCKED = {401, 403, 429}
UA = "Mozilla/5.0 (compatible; AgentWatch-link-check/1.0; +https://agentwatch.sie.life)"


def status(url):
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, ""
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (405, 403, 501):
                continue
            return e.code, ""
        except Exception as e:
            if method == "HEAD":
                continue
            return None, f"{type(e).__name__}: {e}"
    return None, "no response"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", help="write a Markdown report here")
    a = ap.parse_args()
    J = json.load(open(os.path.join(model.ROOT, "data", "incidents.json"), encoding="utf-8"))
    by_url = {}
    for c in J["cases"]:
        for s in c["sources"]:
            if s.get("url"):
                by_url.setdefault(s["url"], []).append(c["case"])
    ok, blocked, broken = [], [], []
    for u, cs in by_url.items():
        code, err = status(u)
        row = (u, cs, code, err)
        (ok if code and code < 400 else blocked if code in BLOCKED else broken).append(row)
        time.sleep(0.5)
    lines = [f"Checked {len(by_url)} source links: {len(ok)} OK, {len(blocked)} blocked (unverified), {len(broken)} broken.", ""]
    if broken:
        lines += ["## Broken", ""] + [f"- case {', '.join(map(str, cs))}: {u} ({code or err})" for u, cs, code, err in broken] + [""]
    if blocked:
        lines += ["## Blocked, unverified (401, 403 or 429: bot-blocking, not link rot)", ""] + \
                 [f"- case {', '.join(map(str, cs))}: {u} ({code})" for u, cs, code, err in blocked]
    text = "\n".join(lines)
    print(text)
    if a.report:
        open(a.report, "w", encoding="utf-8").write(text + "\n")
    sys.exit(1 if broken else 0)


if __name__ == "__main__":
    main()
