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


def validate(root=model.ROOT):
    errors, warnings = [], []
    J = json.load(open(os.path.join(root, "data", "incidents.json"), encoding="utf-8"))
    seen = set()
    for c in J["cases"]:
        if c["case"] in seen:
            errors.append(f"case {c['case']}: duplicate case number")
        seen.add(c["case"])
        check_independence(c, errors, warnings)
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
