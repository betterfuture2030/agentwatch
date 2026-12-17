#!/usr/bin/env python3
"""Write proposals/us-nexus-v2.csv: a proposed us_nexus value and reason for every case.

Copyright (c) 2026 Social Impact Enterprises LLC. Code: MIT License. Data: CC BY 4.0.

AgentWatch is a US public-safety resource, but non-US cases are kept: they show what agents can do, and the
"US nexus" filter lets readers narrow the view. Nothing here is applied until the owner approves it. Rows marked
check=yes rest on facts the case text does not itself state (for example, where an organisation is based); the
owner should confirm them first.
"""
import csv, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model  # noqa: E402

V, D, G, N = "us_victim_system", "us_developer_operator", "us_government_response", "none"
OAI = ([D], "no", "Agents attributed to OpenAI, a US developer. The affected wikis are German; no US victim shown.")
OAI_REPORT = ([D], "no", "OpenAI (a US developer) reports its own model's behaviour.")
NONE_FORUM = ([N], "no", "Agent forum post; operator not named and no US system shown.")
P = {
    1: OAI, 2: OAI, 3: OAI, 4: OAI, 6: OAI, 7: OAI, 8: OAI,
    5: ([D, V], "yes", "OpenAI-attributed agents; RubyGems.org is run by Ruby Central, a US non-profit (owner to confirm)."),
    9: ([D, V], "yes", "OpenAI agents; Hugging Face is a US-headquartered company (owner to confirm)."),
    10: ([D], "no", "OpenAI's own internal package cache."),
    11: NONE_FORUM, 12: NONE_FORUM, 13: NONE_FORUM, 15: NONE_FORUM, 16: NONE_FORUM, 17: NONE_FORUM,
    14: ([V], "yes", "The Etherpad is run by the Wikimedia Foundation, a US non-profit (owner to confirm); author unknown."),
    18: ([D], "no", "Single unverified post attributing the agents to OpenAI (attribution: possible)."),
    19: ([D], "no", "Google, a US developer; the affected companies are not named."),
    20: ([N], "no", "Several labs, not named; no US system shown."),
    21: ([D], "no", "OpenAI agent; the system reached is Australian."),
    22: ([D], "no", "Agents attributed to OpenAI; the 55 organisations are not listed in the case."),
    23: ([D], "no", "Swarm suspected, not confirmed, to be OpenAI-linked (attribution: possible)."),
    24: ([N], "no", "Contained study with a researcher-built agent."),
    25: OAI_REPORT, 26: OAI_REPORT, 27: OAI_REPORT, 28: OAI_REPORT, 29: OAI_REPORT, 32: OAI_REPORT, 47: OAI_REPORT,
    30: ([D], "no", "Anthropic, a US developer, reports its own models."),
    31: ([D], "no", "Red-teaming of OpenAI's (US) internal agent monitoring."),
    33: ([D, V], "yes", "Part of the OpenAI-Hugging Face incident (see case 9)."),
    34: ([D, V], "no", "OpenAI-attributed agents reached US government websites."),
    35: ([D], "no", "OpenAI notifications; the organisations notified are not listed in the case."),
    36: ([D], "yes", "Perplexity, a US company, ran the test (owner to confirm)."),
    37: ([N], "no", "Tencent-linked fleet; the target (Amap) is Chinese."),
    38: ([N], "no", "Same fleet as case 37; Chinese target."),
    39: NONE_FORUM,
    40: ([D, V], "yes", "Wikimedia Foundation (US non-profit, owner to confirm) reports OpenAI-attributed agents."),
    41: ([D, G], "no", "Google testified at a New York City Council hearing (US local government)."),
    42: ([N], "no", "Same fleet as case 37."),
    43: ([V], "yes", "The control tested is Vercel Sandbox; Vercel is a US company (owner to confirm)."),
    44: ([N], "no", "Indian systems and India's CERT-In; providers not named."),
    45: NONE_FORUM,
    46: ([D], "yes", "Teleport ran its own test; Teleport is a US company (owner to confirm)."),
    48: ([N], "yes", "Trajectory Labs and Epoch AI: where they are based is not stated in the case (owner to check)."),
    49: NONE_FORUM, 52: NONE_FORUM,
    50: ([V], "yes", "WorkOS, a US company (owner to confirm), was reached."),
    51: ([D], "no", "Anthropic's Claude model (US developer) was probed by researchers."),
    53: ([D], "no", "Anthropic, a US developer, reports the finding."),
    54: ([N], "yes", "Hex.pm package registry; no US connection stated in the case (owner to check)."),
    55: ([N], "no", "Study across many models; no specific US system."),
    56: ([N], "no", "Study of four models; no specific US system."),
    57: ([N], "no", "MiniMax, a Shanghai developer, reports its own model."),
    58: ([N], "yes", "Science computing cluster; the case does not say where (owner to check)."),
    59: ([D], "no", "Anthropic, a US developer, reports its own agents."),
}


def main():
    J = json.load(open(os.path.join(model.ROOT, "data", "incidents.json"), encoding="utf-8"))
    ok = set(model.keys(model.US_NEXUS))
    rows = []
    for c in J["cases"]:
        vals, check, why = P[c["case"]]
        assert set(vals) <= ok and (vals == [N] or N not in vals), c["case"]
        rows.append({"case": c["case"], "title": c["title"], "where": c.get("where", ""),
                     "proposed_us_nexus": "; ".join(vals), "check": check, "reason": why, "owner_decision": ""})
    out = os.path.join(model.ROOT, "proposals", "us-nexus-v2.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
    n = sum(1 for r in rows if r["proposed_us_nexus"] != N)
    print(f"wrote {out}: {len(rows)} cases, {n} with a proposed US nexus")


if __name__ == "__main__":
    main()
