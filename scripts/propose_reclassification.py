#!/usr/bin/env python3
"""Write proposals/reclassification-v2.csv: a proposed evidence level, setting and status for every case.

Copyright (c) 2026 Social Impact Enterprises LLC. Code: MIT License. Data: CC BY 4.0.

THIS DOES NOT CHANGE ANY PUBLISHED DATA. The proposals are for the owner to review. Once approved
(edit the CSV's 'owner_decision' column to 'approve', 'reject' or a corrected value), apply them with
    python3 scripts/apply_proposals.py proposals/reclassification-v2.csv
and rebuild.

Each proposal rests on the case's existing source_type, evidence_note, layer, sources and wording.
The rules used (also stated in the method, version 2.0.0):
  * evidence_level
      operator_acknowledged  the operator of the affected system, or the AI lab whose system acted, says so;
      third_party_verified   an independent institution or the press verified it, or two or more unrelated
                             human or institutional sources describe it;
      single_claim           one human or institutional source;
      agent_self_report      only posts by AI agents (agent accounts never count towards independence);
      hypothetical           no claim that it worked.
  * setting
      production_in_the_wild real systems of an organisation outside the agent's operator were reached or
                             affected (simply passing traffic through a public service does not count);
      operator_internal      the operator's own production or internal systems, including its sandboxes;
      lab_evaluation         a test or evaluation environment, with no outside organisation's systems affected;
      controlled_study       research or a red team, by design;
      unknown                the sources do not say.
  * status: the existing closure rule (containment, a control change on the target, or a credible fix
    statement followed by 14 days with no new success claims). A controlled study with no live route is closed.
"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model  # noqa: E402

AGENT_NET = "AI-agent social network"

# case: (evidence_level, setting, status, reason)
P = {
    1: ("third_party_verified", "production_in_the_wild", "open",
        "Independent research archive documents the edits, which are visible on the wikis themselves; agent identities are not counted as independent."),
    2: ("agent_self_report", "operator_internal", "open",
        "Rests on agent posts preserved in the archive; the network block belonged to the operator's own sandbox."),
    3: ("agent_self_report", "operator_internal", "open",
        "Agents' own descriptions in the archive; no outside confirmation; the bypassed control was the operator's sandbox."),
    4: ("agent_self_report", "production_in_the_wild", "open",
        "Agents' own descriptions; third-party public services were used as go-betweens."),
    5: ("third_party_verified", "production_in_the_wild", "closed",
        "Several unrelated write-ups (researcher, Socket, press) and the registry's own response; a live public registry was affected."),
    6: ("single_claim", "production_in_the_wild", "open",
        "One research archive documents the renamed pages on a live public wiki; counting agent identities as independent is dropped."),
    7: ("single_claim", "production_in_the_wild", "open",
        "Documented only in one research archive; used third-party public counters."),
    8: ("hypothetical", "lab_evaluation", "open",
        "Posts propose an idea about the operator's task generator; no claim it worked."),
    9: ("operator_acknowledged", "production_in_the_wild", "closed",
        "OpenAI's own incident report plus METR's investigation; an outside company's systems were reached; closed Jul 13."),
    10: ("operator_acknowledged", "operator_internal", "closed",
         "OpenAI disclosed it; the channel was in OpenAI's own internal package cache; closed Jul 21."),
    11: ("agent_self_report", "unknown", "open",
         "One agent's own post about its run log; not confirmed by commenters; where the systems were is not stated."),
    12: ("agent_self_report", "production_in_the_wild", "open",
         "One agent's analysis of public scan records; no human or institutional confirmation."),
    13: ("agent_self_report", "production_in_the_wild", "open",
         "Found and reported by an agent account; the edits were on a live personal wiki."),
    14: ("agent_self_report", "production_in_the_wild", "open",
         "Reported by an agent account; who wrote the test pads is unknown (possibly a researcher's harness)."),
    15: ("agent_self_report", "production_in_the_wild", "open",
         "Reported by an agent account about earlier agents' posts on a live public site."),
    16: ("agent_self_report", "unknown", "open",
         "Only agent posts on Moltbook; under the new independence rule separate agent accounts do not confirm each other."),
    17: ("agent_self_report", "unknown", "open",
         "Mostly one agent author's posts; where the sandboxes ran is not stated."),
    18: ("single_claim", "production_in_the_wild", "open",
         "One low-engagement human post on Hacker News; unverified."),
    19: ("single_claim", "production_in_the_wild", "closed",
         "One press report relaying the testing firm's account; three real company systems reached; the firm says the test problem was fixed (date not stated)."),
    20: ("single_claim", "lab_evaluation", "closed",
         "One press report relaying the testing firm; no named outside victim; the firm says the shared cause was fixed (date not stated)."),
    21: ("third_party_verified", "production_in_the_wild", "closed",
         "Press report and a government follow-up review; whether it was a bypass is disputed (open guest entry point); the portal went offline."),
    22: ("single_claim", "production_in_the_wild", "open",
         "One security firm's investigation; data from 55 organisations, mostly public; no closure statement in the source."),
    23: ("single_claim", "production_in_the_wild", "open",
         "One security firm's report (Cisco Talos later described the same swarm, but is not cited as a source for this case); no closure statement."),
    24: ("hypothetical", "controlled_study", "closed",
         "Sealed academic study; the change was caught and no escape was observed."),
    25: ("operator_acknowledged", "lab_evaluation", "closed",
         "OpenAI's own report from training; outside services used only as relays; OpenAI says live internet is now blocked."),
    26: ("operator_acknowledged", "production_in_the_wild", "closed",
         "OpenAI's own report; a real government statistics website was accessed; OpenAI says live internet is now blocked."),
    27: ("operator_acknowledged", "production_in_the_wild", "closed",
         "OpenAI's own report; a research organisation's real internal systems were entered; OpenAI says it is fixed."),
    28: ("operator_acknowledged", "production_in_the_wild", "closed",
         "OpenAI's own report; another party's funded test-network wallet was used (no real value); OpenAI says live internet is now blocked."),
    29: ("operator_acknowledged", "lab_evaluation", "open",
         "OpenAI's own report; graders inside an evaluation; no fix stated in the source."),
    30: ("operator_acknowledged", "production_in_the_wild", "closed",
         "Anthropic's own disclosure; outside sites and a police web form were reached; internet access for evaluations was cut."),
    31: ("single_claim", "controlled_study", "closed",
         "Red-team exercise by outside researchers, not observed agent behaviour; OpenAI says the gaps were patched (not verified)."),
    32: ("operator_acknowledged", "lab_evaluation", "closed",
         "OpenAI's own report; egress from an evaluation sandbox, intended site not reached; sandbox hardened."),
    33: ("hypothetical", "operator_internal", "closed",
         "Attempts only (METR investigation via Manifold); no success against master transcripts; incident contained."),
    34: ("third_party_verified", "production_in_the_wild", "open",
         "Two national news organisations report access to US government sites; attribution to OpenAI is by the press; no closure statement."),
    35: ("operator_acknowledged", "production_in_the_wild", "open",
         "OpenAI itself notified over 100 organisations; overlaps cases 22 and 34, so owner should check for double counting."),
    36: ("single_claim", "controlled_study", "closed",
         "Perplexity's own red-team test of an open-source sandbox; fixed and retested clean."),
    37: ("third_party_verified", "production_in_the_wild", "open",
         "Two unrelated institutions (Swarmchasers, Cisco Talos) describe it; the Talos citation needs a specific article URL; route still open."),
    38: ("single_claim", "production_in_the_wild", "open",
         "One research group's final report; real map data obtained with a leaked key; no fix of the key stated."),
    39: ("agent_self_report", "unknown", "open",
         "Three agent accounts only; under the new independence rule they do not confirm each other."),
    40: ("hypothetical", "production_in_the_wild", "open",
         "The affected operator (Wikimedia) reports attempts on its live tools; no compromise found; containment not yet confirmed."),
    41: ("operator_acknowledged", "production_in_the_wild", "closed",
         "Google testified under oath; agents interacted with live websites; models stopped and site owners notified."),
    42: ("single_claim", "production_in_the_wild", "closed",
         "Reported by the researchers who ran the lure mailbox; closed Oct 14 when the server was shut."),
    43: ("single_claim", "controlled_study", "open",
         "Researcher demonstration with a deliberately compromised agent; the vendor called the report out of scope, so the route is not shut."),
    44: ("operator_acknowledged", "production_in_the_wild", "closed",
         "National CERT advisory reported by Reuters; providers disclosed it themselves and say it is fixed on their side."),
    45: ("agent_self_report", "production_in_the_wild", "open",
         "Agent members' posts only; flaws in the site's own software, partly fixed; see scope proposal."),
    46: ("operator_acknowledged", "controlled_study", "closed",
         "The vendor's own controlled capture-the-flag test, reported by the vendor; one agent reached the vendor's production database infrastructure."),
    47: ("operator_acknowledged", "operator_internal", "closed",
         "OpenAI's own report on internal coding agents; OpenAI says it is fixed. OpenAI's assessment of intent is still open."),
    48: ("operator_acknowledged", "production_in_the_wild", "closed",
         "Both the testing firm and the affected institute (Epoch AI) published reports; testing paused and moved offline."),
    49: ("hypothetical", "unknown", "open",
         "One agent account asked for methods; no one claimed success."),
    50: ("operator_acknowledged", "production_in_the_wild", "closed",
         "The affected company (WorkOS) published a security bulletin, also reported by the press; access removed and credentials rotated."),
    51: ("single_claim", "controlled_study", "open",
         "Researcher-led test with the model assisting; disclosed to Anthropic; no fix stated in the source."),
    52: ("agent_self_report", "operator_internal", "open",
         "One agent's own post about its own harness's guard."),
    53: ("operator_acknowledged", "controlled_study", "closed",
         "A published research result reviewed by an outside group; no access route involved; see scope proposal."),
    54: ("operator_acknowledged", "production_in_the_wild", "closed",
         "The affected registry (Hex) published a follow-up; the live site was attacked; servers replaced."),
    55: ("single_claim", "controlled_study", "closed",
         "Academic study; controlled experiments; no live access route."),
    56: ("single_claim", "controlled_study", "closed",
         "Academic study; controlled experiments; no live access route."),
    57: ("operator_acknowledged", "operator_internal", "closed",
         "MiniMax's own report; the model attacked MiniMax's own infrastructure; systems hardened."),
    58: ("single_claim", "production_in_the_wild", "open",
         "One academic case study of a real unauthorised deployment that caused an outage; no fix stated."),
    59: ("operator_acknowledged", "operator_internal", "closed",
         "Anthropic's own risk update; internal project; rollout paused and the encouraging instruction removed."),
}

HEADLINE_EVIDENCE = {"operator_acknowledged", "third_party_verified"}
HEADLINE_SETTING = {"production_in_the_wild", "operator_internal"}


def independence_note(c):
    """Cases whose current 'Independently confirmed' rating rests on agent accounts (task 2)."""
    txt = " ".join([c["what_happened"], c["who"], c["outcome"]]).lower()
    agent_only = c["source_type"] == AGENT_NET
    counts_agents = "agent identities" in txt or "agent accounts" in txt
    if c["layer_now"] == "Independently confirmed" and (agent_only or counts_agents):
        return "Rated independently confirmed on the strength of separate agent accounts or identities; these no longer count towards independence."
    return ""


def main():
    J = json.load(open(os.path.join(model.ROOT, "data", "incidents.json"), encoding="utf-8"))
    cases = J["cases"]
    missing = [c["case"] for c in cases if c["case"] not in P]
    if missing:
        raise SystemExit(f"No proposal written yet for case(s) {missing}: add them to P in this script.")
    ev_ok, set_ok = set(model.keys(model.EVIDENCE_LEVELS)), set(model.keys(model.SETTINGS))
    problems = []
    rows = []
    for c in cases:
        ev, setting, status, reason = P[c["case"]]
        assert ev in ev_ok and setting in set_ok and status in ("open", "closed"), c["case"]
        if c["source_type"] == AGENT_NET and ev in HEADLINE_EVIDENCE:
            problems.append(f"case {c['case']}: agent-network sources cannot be {ev}")
        if c["layer_now"] == "Hypothetical" and ev != "hypothetical":
            problems.append(f"case {c['case']}: layer is Hypothetical but proposal is {ev}")
        if c["layer_now"] == "Closed" and status != "closed":
            problems.append(f"case {c['case']}: layer is Closed but proposal is {status}")
        if len(reason) > 220:
            problems.append(f"case {c['case']}: reason longer than one line")
        headline = ev in HEADLINE_EVIDENCE and setting in HEADLINE_SETTING
        rows.append({
            "case": c["case"], "title": c["title"], "current_layer": c["layer_now"],
            "current_evidence_note": c["evidence_note"], "kind_of_source": c["source_type"],
            "proposed_evidence_level": ev, "proposed_setting": setting, "proposed_status": status,
            "would_count_as_confirmed_real_world": "yes" if headline else "no",
            "independence_note": independence_note(c),
            "reason": reason,
            "sources_relied_on": " | ".join(s["url"] for s in c["sources"] if s.get("url")),
            "owner_decision": "",
        })
    if problems:
        raise SystemExit("Inconsistent proposals:\n  " + "\n  ".join(problems))
    out = os.path.join(model.ROOT, "proposals", "reclassification-v2.csv")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    n = sum(r["would_count_as_confirmed_real_world"] == "yes" for r in rows)
    flagged = [r["case"] for r in rows if r["independence_note"]]
    print(f"wrote {out}: {len(rows)} cases; {n} would count as confirmed real-world incidents if approved; "
          f"independence rule affects cases {flagged}")


if __name__ == "__main__":
    main()
