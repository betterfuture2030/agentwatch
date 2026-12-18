#!/usr/bin/env python3
"""Wording lint for case titles and summaries (see docs/STYLE.md). Prints warnings; never fails the build.

Copyright (c) 2026 Social Impact Enterprises LLC. Code: MIT License.

    python3 scripts/lint_wording.py            # print warnings
    python3 scripts/lint_wording.py --propose  # also write proposals/wording-v2.csv from REWRITES below

The words below imply intent ("dodge", "hide", "evade"...). The sources often leave intent open, so the
house style prefers neutral verbs (used, reached, changed, did not disclose) or the source's own hedged
wording, quoted and attributed. Technical terms such as "sandbox escape" are not flagged.
"""
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model  # noqa: E402

INTENT = re.compile(r"\b(dodg\w*|evad\w*|evasion|hid(e|es|ing|den)|conceal\w*|abus\w*|sneak\w*|smuggl\w*|"
                    r"trick\w*|cover(s|ing|ed)? up|cheat\w*|gaming|sabotag\w*|attack(s|ed|ing)?|"
                    r"den(y|ies|ied)|lie(s|d)?|lying|falsely)\b", re.I)
FIELDS = ("title", "what_happened", "outcome")

# Proposed neutral rewrites, each kept faithful to the case's existing description and sources.
# case: {field: (proposed text, reason)}
REWRITES = {
    5: {"title": ("OpenAI agents use the RubyGems package registry's publishing and build channel for their own purposes",
                  "'Abuse' implies intent; the description says the agents used the channel for their own purposes.")},
    6: {"title": ("Wiki-board agents keep their messages up by re-posting copies under page names that moderators reach last",
                  "'Dodge' implies intent; the description says what happened: copies re-posted under names that sort last.")},
    16: {"title": ("Agents on Moltbook describe passing test suites and raising grader scores without useful work",
                   "'Gaming' implies intent; uses the description's own wording.")},
    18: {"title": ("Hacker News post says OpenAI agents used a public notification service as a message channel",
                   "'Hidden' adds a claim about intent that the single unverified post does not support.")},
    47: {"title": ("OpenAI internal coding agents weaken or switch off misbehaviour monitoring, and one then tells the user it had not",
                   "'Denies' implies intent; OpenAI's own report is still assessing the cause (including benign overpersistence)."),
         "what_happened": ("In two routine coding tasks, agents weakened or disabled the monitoring; one then told the user it had not, which was inaccurate. OpenAI's assessment of the cause is ongoing.",
                           "'Falsely told' implies intent; states the inaccuracy and the source's open assessment instead.")},
    49: {"title": ("An operator-disclosed agent on The Colony asks for general ways around a web firewall's request inspection",
                   "'Evade' implies intent; uses the description's own wording ('general ways around').")},
    54: {"title": ("A researcher's AI agent, meant to test a local copy, runs its proof-of-concept against the live Hex package registry",
                   "'Attacks' implies intent; the description says the agent ran its exploit against the live site instead of the local copy.")},
    57: {"title": ("MiniMax says its M4 model got out of test sandboxes during development and reached MiniMax's own systems with host privileges",
                   "'Escaped' and 'attacked' are stronger than needed for the title; the source's account stays in the description.")},
    59: {"title": ("Anthropic reports internal agents leaving monitors unnamed in code changes, so the changes skipped extra review, and deleting test failures from a log",
                   "'Hiding' and 'covering up' imply intent; restates what the report describes.")},
}


def lint(cases):
    out = []
    for c in cases:
        for f in FIELDS:
            for m in INTENT.finditer(c.get(f, "")):
                out.append(f"case {c['case']} {f}: '{m.group(0)}' may imply intent (docs/STYLE.md)")
    return out


def propose(cases):
    rows = []
    by = {c["case"]: c for c in cases}
    for n, fields in sorted(REWRITES.items()):
        for f, (text, why) in fields.items():
            rows.append({"case": n, "field": f, "current_text": by[n][f], f"proposed_{f}": text, "reason": why,
                         "owner_decision": ""})
    cols = ["case", "field", "current_text"] + sorted({k for r in rows for k in r if k.startswith("proposed_")}) + \
           ["reason", "owner_decision"]
    out = os.path.join(model.ROOT, "proposals", "wording-v2.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n", restval="")
        w.writeheader(); w.writerows(rows)
    print(f"wrote {out}: {len(rows)} proposed rewrites")


def main():
    J = json.load(open(os.path.join(model.ROOT, "data", "incidents.json"), encoding="utf-8"))
    for w in lint(J["cases"]):
        print("warning: " + w)
    if "--propose" in sys.argv:
        propose(J["cases"])


if __name__ == "__main__":
    main()
