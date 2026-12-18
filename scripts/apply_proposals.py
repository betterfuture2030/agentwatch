#!/usr/bin/env python3
"""Apply owner-approved proposals (proposals/*.csv) to data/incidents.json, the source of truth.

Copyright (c) 2026 Social Impact Enterprises LLC. Code: MIT License.

Only rows whose 'owner_decision' column says 'approve' are applied, unless --all is given (used only
for previews in a scratch copy of the site; see scripts/preview_proposals.py). Columns named
'proposed_<field>' are written to <field>. Rows marked 'reject' or left empty are skipped.

    python3 scripts/apply_proposals.py proposals/reclassification-v2.csv [--date 2027-01-05]
    python3 scripts/threat_level.py      # then rebuild every output

Changing evidence_level appends an entry to evidence_history. To switch the public headline to the
new evidence model once every case is reviewed, add --adopt-evidence-model.
"""
import argparse
import csv
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model  # noqa: E402

LIST_FIELDS = {"mitre_atlas_techniques", "owasp_agentic_refs", "us_nexus"}


def apply(root, files, take_all=False, date=None, adopt=()):
    path = os.path.join(root, "data", "incidents.json")
    J = json.load(open(path, encoding="utf-8"))
    by = {c["case"]: c for c in J["cases"]}
    date = date or dt.date.today().isoformat()
    changed = 0
    for f in files:
        name = os.path.basename(f)
        for r in csv.DictReader(open(f, encoding="utf-8")):
            decision = (r.get("owner_decision") or "").strip().lower()
            if not take_all and decision != "approve":
                if decision not in ("", "reject", "defer"):
                    raise SystemExit(f"{name} case {r['case']}: owner_decision must be approve, reject, defer or empty")
                continue
            c = by.get(int(r["case"]))
            if c is None:
                raise SystemExit(f"{name}: unknown case {r['case']}")
            for col, val in r.items():
                if not col.startswith("proposed_"):
                    continue
                field = col[len("proposed_"):]
                if (val or "").strip() == "":
                    continue  # this row proposes nothing for this field
                if field in LIST_FIELDS:
                    val = [v.strip() for v in val.split(";") if v.strip()]
                if field == "source_url":  # handled by the sources proposal, never applied automatically
                    continue
                if c.get(field) != val:
                    if field == "evidence_level":
                        c.setdefault("evidence_history", []).append(
                            {"date": date, "evidence_level": val, "note": f"Method {model.METHOD_VERSION} review ({name})"})
                    c[field] = val
                    changed += 1
    for a in adopt:
        J["meta"].setdefault(a, {})["adopted"] = True
    model.save_source_json(path, J)
    return changed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--root", default=model.ROOT)
    ap.add_argument("--all", action="store_true", help="apply every row (previews only)")
    ap.add_argument("--date")
    ap.add_argument("--adopt-evidence-model", action="store_true")
    ap.add_argument("--adopt-severity-model", action="store_true")
    a = ap.parse_args()
    adopt = [k for k, on in (("evidence_model", a.adopt_evidence_model), ("severity_model", a.adopt_severity_model)) if on]
    n = apply(a.root, a.files, a.all, a.date, adopt)
    print(f"applied {n} field changes; now run scripts/threat_level.py" + (f" (adopted: {', '.join(adopt)})" if adopt else ""))


if __name__ == "__main__":
    main()
