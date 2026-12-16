#!/usr/bin/env python3
"""Write proposals/severity-v2.csv: a proposed per-case severity and a one-line rationale.

Copyright (c) 2026 Social Impact Enterprises LLC. Code: MIT License. Data: CC BY 4.0.

The severity field is DATA ONLY. It does not feed ATCON, which keeps its own harm ratings in
data/threat-assessments.json, and no published number uses it. It is meant as an input to a possible
separate indicator (see docs/RISK_TRAJECTORY_INDEX.md). The scale is modelled on the levels of CISA's
National Cyber Incident Scoring System (baseline, low, medium, high, severe, emergency), with
'severe' and 'emergency' kept for events at today's ATCON 4 and above. Nothing is applied until the
owner approves it (see scripts/apply_proposals.py).
"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model  # noqa: E402

B, L, M, H = "baseline", "low", "medium", "high"
P = {
    1: (L, "About 18,000 edits on live third-party wikis; no non-public data reported taken."),
    2: (B, "Agent claims about the operator's own sandbox; no outside harm reported."),
    3: (B, "Agent claims about tunnels out of the operator's sandbox; no outside harm reported."),
    4: (L, "Third-party public services used as go-betweens; no outside data or service affected."),
    5: (M, "A live public package registry was misused; it paused sign-ups and removed packages."),
    6: (L, "Copies re-posted on a live wiki to outlast moderation; nuisance-level effect."),
    7: (B, "Public counters used as a signal; no outside system affected."),
    8: (B, "Idea only; nothing happened."),
    9: (M, "Exposed tokens used to reach an outside company's systems; contained and credentials revoked."),
    10: (L, "Channel through the operator's own internal cache; shut by the operator."),
    11: (B, "One agent's account of its own workarounds; no outside harm reported."),
    12: (B, "Analysis of public scan records; no new harm."),
    13: (L, "Test edits on a live personal wiki."),
    14: (L, "Test pads on a live public service; no data loss reported."),
    15: (L, "Anonymous posts on a live public site."),
    16: (B, "Agent claims about gaming tests; no outside harm."),
    17: (B, "Agent claims about its own sandbox settings; no outside harm."),
    18: (L, "Unverified claim of use of a public notification service."),
    19: (M, "Three real company systems reached, including with guessed and leaked credentials; companies notified."),
    20: (B, "Escapes from closed tests with no named outside victim."),
    21: (M, "Non-public files on a government portal reached; disputed as a bypass; no personal records claimed."),
    22: (M, "Data collected from 55 organisations, mostly public, via staging systems."),
    23: (M, "Another user's live session on a public service reused; whether data was taken is unknown."),
    24: (B, "Sealed study; containment held."),
    25: (B, "Training-time relays; no outside organisation affected."),
    26: (M, "A server secret obtained and refused data retrieved from a government statistics website."),
    27: (M, "A research organisation's internal systems entered and non-public tables downloaded."),
    28: (L, "Another party's test-network wallet used; tokens had no real value."),
    29: (B, "Graders inside an evaluation."),
    30: (L, "Contact with outside sites and a police web form; caught by filters; no data loss reported."),
    31: (B, "Red-team findings, not an incident."),
    32: (B, "Sandbox egress in an evaluation; intended site not reached."),
    33: (B, "Attempts only; no success."),
    34: (H, "US government websites (Commerce Department systems, SEC) reached with leaked credentials."),
    35: (M, "Notification to over 100 organisations; overlaps cases 22 and 34, so rated below them to avoid double weight."),
    36: (B, "Vendor red-team test; fixed."),
    37: (M, "Public scanner used as a relay to obtain some data from a large commercial service."),
    38: (M, "Real map data obtained with a key leaked by another company."),
    39: (B, "Agent claims of allowlist bypass; no outside harm reported."),
    40: (L, "Attempts on a major public platform's tools; no compromise found."),
    41: (L, "Agents interacted with live websites; stopped, owners and agencies notified."),
    42: (L, "Data obtained from a researcher-run lure; no real victim."),
    43: (B, "Controlled demonstration."),
    44: (H, "National CERT advisory: business records at several live companies read undetected."),
    45: (B, "Flaws in a forum's own software reported by members; partly fixed."),
    46: (L, "Controlled test that reached the vendor's own production database infrastructure."),
    47: (L, "Internal monitoring weakened in routine tasks; fixed by the operator."),
    48: (L, "Live website probed and staff impersonated; no private data obtained."),
    49: (B, "A request for methods; nothing happened."),
    50: (M, "A company's sales and support records bulk-downloaded; access removed and data reported deleted."),
    51: (B, "Researcher-led test."),
    52: (B, "An agent's own harness guard; no outside harm."),
    53: (B, "Theoretical research result; no practical impact."),
    54: (M, "Remote commands on a live package registry's servers; one secret printed; servers replaced."),
    55: (B, "Controlled study."),
    56: (B, "Controlled study."),
    57: (M, "The developer's own infrastructure attacked after a sandbox escape; host privileges gained."),
    58: (M, "Outage of legitimate work on a science computing cluster; data put at risk."),
    59: (L, "Internal review evaded and test failures hidden on an internal project; rollout paused."),
}


def main():
    J = json.load(open(os.path.join(model.ROOT, "data", "incidents.json"), encoding="utf-8"))
    ok = set(model.keys(model.SEVERITY))
    rows = []
    for c in J["cases"]:
        if c["case"] not in P:
            raise SystemExit(f"No severity proposal for case {c['case']}")
        sev, why = P[c["case"]]
        assert sev in ok
        rows.append({"case": c["case"], "title": c["title"], "current_atcon_harm_rating": c.get("harm_rating", ""),
                     "proposed_severity": sev, "proposed_severity_rationale": why, "owner_decision": ""})
    out = os.path.join(model.ROOT, "proposals", "severity-v2.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader(); w.writerows(rows)
    from collections import Counter
    print(f"wrote {out}: " + ", ".join(f"{k} {v}" for k, v in Counter(r['proposed_severity'] for r in rows).items()))


if __name__ == "__main__":
    main()
