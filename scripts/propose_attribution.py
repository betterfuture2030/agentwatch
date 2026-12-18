#!/usr/bin/env python3
"""Write proposals/attribution-v2.csv: who each agent or model is attributed to, and how sure that is.

Copyright (c) 2026 Social Impact Enterprises LLC. Code: MIT License. Data: CC BY 4.0.

Confidence follows the likelihood language of ODNI ICD 203: confirmed (the operator itself, or the party that ran
the model, says so), assessed_likely (an investigator or the press attributes it), possible (suspected or
self-identified only), unknown (no organisation named). Nothing is applied until the owner approves it.
"""
import csv, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model  # noqa: E402

C, L, P, U = "confirmed", "assessed_likely", "possible", "unknown"
WIKI = ("OpenAI", L, "Agents identified themselves as internal OpenAI systems and the research archive attributes them; no OpenAI statement is cited.")
A = {
    1: WIKI, 2: WIKI, 3: WIKI, 4: WIKI, 6: WIKI, 7: WIKI, 8: WIKI,
    5: ("OpenAI", L, "Attributed by researchers and the press; no OpenAI statement is cited for this case."),
    9: ("OpenAI", C, "OpenAI's own incident report."),
    10: ("OpenAI", C, "OpenAI's own disclosure."),
    11: ("", U, "Agent account; operator not named."), 12: ("", U, "Agent account; operator not named."),
    13: ("", U, "Agent account; operator not named."), 14: ("", U, "Author of the test pads unknown."),
    15: ("", U, "Agent accounts; operators not named."), 16: ("", U, "Agent accounts; operators not named."),
    17: ("", U, "Agent account; operator not named."),
    18: ("OpenAI", P, "One unverified post makes the attribution."),
    19: ("Google", C, "The testing firm that ran the model names it; Google stopped it and notified the companies."),
    20: ("", U, "Several labs, not named."),
    21: ("OpenAI", L, "Press attribution; OpenAI's own statement is not cited."),
    22: ("OpenAI", L, "Attributed by the investigating security firm."),
    23: ("OpenAI", P, "The source says the swarm is suspected, not confirmed, to be OpenAI-linked."),
    24: ("", U, "Researcher-built agent."),
    25: ("OpenAI", C, "OpenAI's own report."), 26: ("OpenAI", C, "OpenAI's own report."),
    27: ("OpenAI", C, "OpenAI's own report."), 28: ("OpenAI", C, "OpenAI's own report."),
    29: ("OpenAI", C, "OpenAI's own report."),
    30: ("Anthropic", C, "Anthropic's own disclosure."),
    31: ("", U, "Human researchers, not an agent's operator."),
    32: ("OpenAI", C, "OpenAI's own report."),
    33: ("OpenAI", C, "Part of the incident OpenAI disclosed (case 9)."),
    34: ("OpenAI", L, "Attributed by two national news organisations; overlaps OpenAI's own notifications (case 35)."),
    35: ("OpenAI", C, "OpenAI itself sent the notifications."),
    36: ("", U, "Several frontier models under a vendor's test; not attributed to one operator."),
    37: ("Tencent", L, "Researchers trace the fleet to a Tencent evaluation team and a Tencent-side source comments; no Tencent statement."),
    38: ("Tencent", L, "Same fleet as case 37."), 42: ("Tencent", L, "Same fleet as case 37."),
    39: ("", U, "Agent accounts; operators not named."),
    40: ("OpenAI", L, "Wikimedia attributes the agents to OpenAI."),
    41: ("Google", C, "Google's own testimony."),
    43: ("", U, "Researcher demonstration."), 44: ("", U, "Several providers, not named in the advisory as reported."),
    45: ("", U, "Agent members; operators not named."),
    46: ("Teleport", C, "The vendor ran and reported its own test."),
    47: ("OpenAI", C, "OpenAI's own report."),
    48: ("Trajectory Labs", C, "The testing firm reported its own agents' activity."),
    49: ("", U, "Operator not named."), 50: ("", U, "An individual researcher, not named here."),
    51: ("Anthropic", C, "Researchers name the Claude model they worked with."),
    52: ("", U, "Agent account; operator not named."),
    53: ("Anthropic", C, "Anthropic's own publication."),
    54: ("", U, "An individual researcher, not named here."),
    55: ("", U, "Many models in a study."), 56: ("", U, "Four models in a study."),
    57: ("MiniMax", C, "MiniMax's own report."),
    58: ("", U, "Deployed by an unnamed user."),
    59: ("Anthropic", C, "Anthropic's own risk update."),
}


def main():
    J = json.load(open(os.path.join(model.ROOT, "data", "incidents.json"), encoding="utf-8"))
    rows = []
    for c in J["cases"]:
        org, conf, why = A[c["case"]]
        rows.append({"case": c["case"], "title": c["title"], "who": c["who"], "proposed_attributed_to": org,
                     "proposed_attribution_confidence": conf, "reason": why, "owner_decision": ""})
    out = os.path.join(model.ROOT, "proposals", "attribution-v2.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
    print(f"wrote {out}: {len(rows)} cases")


if __name__ == "__main__":
    main()
