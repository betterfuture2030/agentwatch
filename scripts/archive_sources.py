#!/usr/bin/env python3
"""Archive every case source in the Wayback Machine and record the result in data/source-archive.json.

Copyright (c) 2026 Social Impact Enterprises LLC. Code: MIT License.

    python3 scripts/archive_sources.py [--only-missing] [--delay SECONDS]
    python3 scripts/threat_level.py      # copies archive_url into incidents.json sources

For each source URL it first asks the Wayback Machine availability API for an existing snapshot; if there is
none, it asks the Wayback Machine to save one. Successes are stored as archive_url and archived_at. Failures
are stored with the reason, so every source has either an archive copy or a recorded reason why not.
Posts on AI-agent social networks are the most likely to disappear, so they are tried first.
"""
import argparse
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model  # noqa: E402
from validate import is_agent_source  # noqa: E402

UA = "AgentWatch-source-archiver/1.0 (+https://agentwatch.sie.life)"
PATH = os.path.join(model.ROOT, "data", "source-archive.json")


def now():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def get(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.geturl(), r.read()


def existing_snapshot(url):
    status, _, body = get("https://archive.org/wayback/available?url=" + urllib.parse.quote(url, safe=""))
    snap = json.loads(body).get("archived_snapshots", {}).get("closest")
    if snap and snap.get("available") and str(snap.get("status", "200")).startswith("2"):
        ts = snap["timestamp"]
        return snap["url"].replace("http://", "https://", 1), f"{ts[:4]}-{ts[4:6]}-{ts[6:8]}"
    return None


def save_snapshot(url):
    status, final, _ = get("https://web.archive.org/save/" + url, timeout=90)
    if "/web/" in final:
        ts = final.split("/web/")[1].split("/")[0]
        return final, f"{ts[:4]}-{ts[4:6]}-{ts[6:8]}"
    raise RuntimeError(f"save returned HTTP {status} without a snapshot URL")


def reason(e):
    if isinstance(e, urllib.error.HTTPError):
        return f"HTTP {e.code} from the Wayback Machine"
    if isinstance(e, urllib.error.URLError):
        return f"Wayback Machine unreachable ({e.reason})"
    return f"{type(e).__name__}: {e}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only-missing", action="store_true", help="skip URLs that already have an archive copy")
    ap.add_argument("--delay", type=float, default=6.0, help="seconds between requests (be polite)")
    a = ap.parse_args()
    J = json.load(open(os.path.join(model.ROOT, "data", "incidents.json"), encoding="utf-8"))
    store = model.load_json(PATH, {"about": "Wayback Machine copies of case sources, written by scripts/archive_sources.py.",
                                   "sources": {}})
    urls = []
    for c in J["cases"]:
        for s in c["sources"]:
            if s.get("url") and s["url"] not in urls:
                urls.append(s["url"])
    urls.sort(key=lambda u: not is_agent_source(u))  # agent-network posts first
    ok = fail = 0
    for u in urls:
        rec = store["sources"].get(u, {})
        if a.only_missing and rec.get("archive_url"):
            continue
        try:
            found = existing_snapshot(u) or save_snapshot(u)
            rec = {"archive_url": found[0], "archived_at": found[1], "checked": now()}
            ok += 1
        except Exception as e:  # record why, keep any earlier copy
            rec = {k: v for k, v in rec.items() if k in ("archive_url", "archived_at")}
            rec.update({"error": reason(e), "checked": now()})
            fail += 1
        store["sources"][u] = rec
        time.sleep(a.delay)
    store["sources"] = dict(sorted(store["sources"].items()))
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(store, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(f"{len(urls)} source URLs: {ok} archived, {fail} failed (reasons recorded in {PATH})")


if __name__ == "__main__":
    main()
