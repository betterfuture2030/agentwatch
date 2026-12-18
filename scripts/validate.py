#!/usr/bin/env python3
"""Validate data/incidents.json. Run by the build and by CI; exits non-zero on any error.

Copyright (c) 2026 Social Impact Enterprises LLC. Code: MIT License.

    python3 scripts/validate.py [ROOT]

Errors fail the build. Warnings are printed and do not fail it.
"""
import json
import os
import sys
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model  # noqa: E402

AGENT_NET = "AI-agent social network"
# Sites where posts come from AI agent accounts. A source on one of these never counts towards independence.
AGENT_NETWORK_DOMAINS = {"thecolony.ai", "moltbook.com", "www.moltbook.com", "1f916.ai"}


def is_agent_source(url):
    host = (urlparse(url or "").hostname or "").lower()
    return host in AGENT_NETWORK_DOMAINS


def check_independence(c, errors, warnings):
    """Posts by AI agent accounts never count towards independence."""
    ev = c.get("evidence_level")
    urls = [s.get("url") for s in c.get("sources", []) if s.get("url")]
    all_agent = c.get("source_type") == AGENT_NET or bool(urls and all(is_agent_source(u) for u in urls))
    if ev == "third_party_verified" and all_agent:
        errors.append(f"case {c['case']}: evidence_level is third_party_verified but every source is an AI-agent "
                      "social network post; agent accounts never count towards independence")
    if ev == "operator_acknowledged" and all_agent:
        warnings.append(f"case {c['case']}: operator_acknowledged rests only on agent-network posts; check that the "
                        "operator itself made the statement")


def check_schema(J, root, errors):
    try:
        import jsonschema
    except ImportError:
        errors.append("jsonschema is not installed (pip install jsonschema); the schema check cannot run")
        return
    S = json.load(open(os.path.join(root, "data", "incidents.schema.json"), encoding="utf-8"))
    v = jsonschema.Draft202012Validator(S)
    for e in sorted(v.iter_errors(J), key=lambda e: list(e.path)):
        where = "/".join(str(p) for p in e.path)
        if len(e.path) >= 2 and e.path[0] == "cases":
            where = f"case {J['cases'][e.path[1]].get('case')} " + "/".join(str(p) for p in list(e.path)[2:])
        errors.append(f"schema: {where}: {e.message[:200]}")


def check_sources(c, exempt, errors):
    """Every source must point at a specific page, not a site's home page."""
    for s in c.get("sources", []):
        u = s.get("url") or ""
        if not u:
            continue
        if urlparse(u).path in ("", "/") and u not in exempt:
            errors.append(f"case {c['case']}: source {u} is a site's home page, not a specific article; replace it "
                          "(or list it, with a reason, in scripts/validation_exemptions.json)")


def check_dates(c, meta, errors, warnings):
    if c["first_seen_date"] < meta["series_start"] and not c.get("date_note"):
        errors.append(f"case {c['case']}: first_seen_date {c['first_seen_date']} is before series_start "
                      f"{meta['series_start']} with no date_note explaining why")
    if c.get("status") == "closed" and not c.get("closed_date"):
        warnings.append(f"case {c['case']}: status is closed but closed_date is empty")


def check_merges(cases, errors):
    by = {c["case"]: c for c in cases}
    for c in cases:
        m = c.get("merged_into")
        if not m:
            continue
        t = by.get(m)
        if t is None or m == c["case"]:
            errors.append(f"case {c['case']}: merged_into {m} is not another case in the dataset")
        elif t.get("merged_into") or t.get("scope", "in_scope") != "in_scope":
            errors.append(f"case {c['case']}: merged_into {m}, which is itself merged or out of scope")


def validate(root=model.ROOT):
    errors, warnings = [], []
    J = json.load(open(os.path.join(root, "data", "incidents.json"), encoding="utf-8"))
    check_schema(J, root, errors)
    check_merges(J["cases"], errors)
    exempt = model.load_json(os.path.join(HERE, "validation_exemptions.json"), {}).get("home_page_sources", {})
    if exempt:
        warnings.append(f"{len(exempt)} home-page source(s) allowed pending owner action: " + ", ".join(exempt))
    seen = set()
    for c in J["cases"]:
        if c["case"] in seen:
            errors.append(f"case {c['case']}: duplicate case number")
        seen.add(c["case"])
        check_independence(c, errors, warnings)
        check_dates(c, J["meta"], errors, warnings)
        check_sources(c, exempt, errors)
    import lint_wording
    warnings.extend(lint_wording.lint(J["cases"]))
    return errors, warnings


def report(errors, warnings, out=sys.stdout):
    for w in warnings:
        print("warning: " + w, file=out)
    for e in errors:
        print("ERROR: " + e, file=out)
    return not errors


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else model.ROOT
    errors, warnings = validate(root)
    ok = report(errors, warnings)
    print(f"validation {'passed' if ok else 'FAILED'}: {len(errors)} errors, {len(warnings)} warnings")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
