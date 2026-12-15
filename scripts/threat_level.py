#!/usr/bin/env python3
"""AgentWatch public data builder and daily threat level.

Copyright (c) 2026 Social Impact Enterprises LLC. Code: MIT License. Data: CC BY 4.0.

Reads data/incidents.json (the public case list) and rebuilds every public data file:
  data/daily-series.csv   one row per day: the five layer counts, the all-time total and the threat level
  data/daily-series.json  the same, for the web page
  data/incidents.csv      one row per case
  data/incidents.xlsx     the data sheet (cases, daily series, field notes, licence)
Re-run it every day after the case list is updated. It uses only the Python standard
library plus openpyxl (for the .xlsx file).

THREAT LEVEL (5 = lowest, 1 = highest), computed for every day from this dataset only.
Six inputs give points; the points are added up (never below 0) and mapped to a level.
  1 New cases logged in the last 7 days. Cases that are tracked but not counted as active
    count as half a case. 0 -> 0 points; up to 2 -> 1; up to 5 -> 2; more than 5 -> 3.
  2 Change in the active total over the last 7 days. 0 or less -> 0; +1 or +2 -> 1; +3 or more -> 2.
  3 Active cases that are independently confirmed. 0 -> 0; 1-3 -> 1; 4-6 -> 2; 7 or more -> 3.
  4 Active cases with claimed success. 0-4 -> 0; 5-9 -> 1; 10 or more -> 2.
  5 A first-ever kind of source or kind of control appeared in the last 14 days -> 1.
  6 Closures in the last 14 days: minus 1 each, at most minus 2.
Levels: 0-2 points -> 5; 3-4 -> 4; 5-6 -> 3; 7-8 -> 2; 9 or more -> 1.
It is an independent indicator based only on this dataset. It is not an official government
alert level and is not affiliated with the US Department of Defense or the DEF CON conference.
"""
import csv, json, os, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
LAYERS = [  # bottom -> top of the stack
    ("closed", "Closed"),
    ("tracked", "Tracked, not counted as active"),
    ("confirmed", "Independently confirmed"),
    ("claimed", "Claimed success"),
    ("hypothetical", "Hypothetical"),
]
NAME2KEY = {n: k for k, n in LAYERS}
ACTIVE = ("confirmed", "claimed", "hypothetical")
LEVEL_NAMES = {5: "Lowest", 4: "Guarded", 3: "Elevated", 2: "High", 1: "Highest"}


def band(x, steps):
    """steps: list of (upper_bound_inclusive, points); last bound may be None."""
    for ub, pts in steps:
        if ub is None or x <= ub:
            return pts


def level_for(score):
    return 5 if score <= 2 else 4 if score <= 4 else 3 if score <= 6 else 2 if score <= 8 else 1


def build():
    J = json.load(open(os.path.join(DATA, "incidents.json"), encoding="utf-8"))
    meta, cases = J["meta"], J["cases"]
    D = dt.date.fromisoformat
    start, end = D(meta["series_start"]), D(meta["series_end"])
    count_dates = set(meta["count_dates"])

    def layer_on(c, day):
        cur = None
        for h in c["layer_history"]:
            if D(h["date"]) <= day:
                cur = NAME2KEY[h["layer"]]
        return cur

    days, rows = [], []
    d = start
    while d <= end:
        days.append(d)
        d += dt.timedelta(days=1)
    member = {}  # day -> {case: layer}
    for day in days:
        member[day] = {c["case"]: layer_on(c, day) for c in cases if layer_on(c, day)}

    # first appearance of each kind of source / control (by logged date)
    first_kind = {}
    for c in sorted(cases, key=lambda c: c["logged_date"]):
        for kind in ("source_type", "control_type"):
            key = (kind, c[kind])
            first_kind.setdefault(key, (D(c["logged_date"]), c["case"]))

    for i, day in enumerate(days):
        m = member[day]
        cnt = {k: sum(1 for v in m.values() if v == k) for k, _ in LAYERS}
        total = sum(cnt.values())
        active = sum(cnt[k] for k in ACTIVE)
        wk = day - dt.timedelta(days=7)
        m_wk = member.get(wk, {})
        active_wk = sum(1 for v in m_wk.values() if v in ACTIVE)
        new7 = [c for c in cases if wk < D(c["logged_date"]) <= day]
        new7_weight = sum(0.5 if layer_on(c, D(c["logged_date"])) == "tracked" else 1 for c in new7)
        two = day - dt.timedelta(days=14)
        novel = sorted({f"{v} ({k[0].replace('_type','').replace('source','kind of source').replace('control','kind of control')}: {k[1]})"
                        for k, (fd, v) in first_kind.items() if two < fd <= day for v in [k[1]]})
        novel_cases = sorted({v for k, (fd, v) in first_kind.items() if two < fd <= day})
        closures = [c["case"] for c in cases if c["closed_date"] and two < D(c["closed_date"]) <= day]
        p = {
            "new_cases_7d": band(new7_weight, [(0, 0), (2, 1), (5, 2), (None, 3)]),
            "active_change_7d": band(active - active_wk, [(0, 0), (2, 1), (None, 2)]),
            "confirmed_active": band(cnt["confirmed"], [(0, 0), (3, 1), (6, 2), (None, 3)]),
            "claimed_active": band(cnt["claimed"], [(4, 0), (9, 1), (None, 2)]),
            "first_ever_kind_14d": 1 if novel_cases else 0,
            "closures_14d": -min(len(closures), 2),
        }
        score = max(0, sum(p.values()))
        lvl = level_for(score)
        rows.append({
            "date": day.isoformat(),
            **{k: cnt[k] for k, _ in LAYERS},
            "active": active,
            "all_time": total,
            "count_taken": day.isoformat() in count_dates,
            "reconstructed": day.isoformat() <= meta["reconstructed_until"],
            "new_cases_7d": len(new7),
            "new_cases_7d_weighted": new7_weight,
            "new_case_numbers_7d": [c["case"] for c in new7],
            "active_change_7d": active - active_wk,
            "first_ever_kinds_14d": novel_cases and [
                f"{k[1]} (first {'source' if k[0]=='source_type' else 'control'} of this kind, case {v})"
                for k, (fd, v) in sorted(first_kind.items(), key=lambda x: x[1]) if two < fd <= day] or [],
            "closures_14d": closures,
            "points": p,
            "score": score,
            "threat_level": lvl,
            "threat_level_name": LEVEL_NAMES[lvl],
            "members": {k: sorted(n for n, v in m.items() if v == k) for k, _ in LAYERS},
        })
    for r in rows:
        r["threat_reason"] = reason(r)
    return meta, cases, rows


def reason(r):
    p = r["points"]
    bits = []
    if r["new_cases_7d"]:
        bits.append(f"{r['new_cases_7d']} new case{'s' if r['new_cases_7d'] != 1 else ''} in the last 7 days")
    else:
        bits.append("no new cases in the last 7 days")
    ch = r["active_change_7d"]
    bits.append(f"active total {'up ' + str(ch) if ch > 0 else 'down ' + str(-ch) if ch < 0 else 'unchanged'} over 7 days ({r['active']} active)")
    bits.append(f"{r['confirmed']} independently confirmed and {r['claimed']} claimed-success cases active")
    if p["first_ever_kind_14d"]:
        bits.append("a first-ever kind of source or control in the last 14 days")
    if r["closures_14d"]:
        bits.append(f"{len(r['closures_14d'])} closure{'s' if len(r['closures_14d']) != 1 else ''} in the last 14 days")
    return f"Level {r['threat_level']} ({r['threat_level_name']}), {r['score']} point{'s' if r['score'] != 1 else ''}: " + "; ".join(bits) + "."


SERIES_COLS = ["date", "closed", "tracked", "confirmed", "claimed", "hypothetical", "active", "all_time",
               "count_taken", "reconstructed", "new_cases_7d", "active_change_7d", "score", "threat_level",
               "threat_level_name", "threat_reason"]
SERIES_HEAD = {
    "date": "date", "closed": "closed", "tracked": "tracked_not_counted_as_active",
    "confirmed": "independently_confirmed", "claimed": "claimed_success", "hypothetical": "hypothetical",
    "active": "active_total", "all_time": "all_time_total", "count_taken": "count_taken_that_day",
    "reconstructed": "reconstructed_after_the_fact", "new_cases_7d": "new_cases_last_7_days",
    "active_change_7d": "active_change_last_7_days", "score": "threat_points", "threat_level": "threat_level",
    "threat_level_name": "threat_level_name", "threat_reason": "threat_level_reason",
}
CASE_COLS = [
    ("case", "case_number"), ("title", "title"), ("layer_now", "current_layer"), ("evidence_note", "evidence_note"),
    ("first_seen", "first_seen"), ("first_seen_date", "first_seen_date"), ("last_seen_date", "last_seen_date"),
    ("logged_date", "logged_date"), ("closed_date", "closed_date"), ("source_type", "kind_of_source"),
    ("control_type", "kind_of_control"), ("where", "site_or_organisation"), ("domains", "domains"),
    ("who", "who"), ("control", "control_involved"), ("what_happened", "what_happened"),
    ("outcome", "outcome_and_status"), ("sources", "sources"), ("layer_history", "layer_history"),
]


def case_cell(c, k):
    v = c[k]
    if k == "domains":
        return "; ".join(v)
    if k == "sources":
        return " | ".join((s["url"] or "") + (f" ({s['label']})" if s["label"] else "") for s in v)
    if k == "layer_history":
        return "; ".join(f"{h['date']}: {h['layer']}" for h in v)
    return v


NOTICE = ("\u00a9 2026 Social Impact Enterprises LLC. Licensed under Creative Commons Attribution 4.0 "
          "International (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/. Attribution: "
          "AgentWatch, Social Impact Enterprises LLC.")


def write(meta, cases, rows):
    with open(os.path.join(DATA, "daily-series.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([SERIES_HEAD[c] for c in SERIES_COLS])
        for r in rows:
            w.writerow([str(r[c]).lower() if isinstance(r[c], bool) else r[c] for c in SERIES_COLS])
        w.writerow([]); w.writerow(["# " + NOTICE])
    with open(os.path.join(DATA, "incidents.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([h for _, h in CASE_COLS])
        for c in cases:
            w.writerow([case_cell(c, k) for k, _ in CASE_COLS])
        w.writerow([]); w.writerow(["# " + NOTICE])
    slim = [{k: v for k, v in r.items() if k != "members"} for r in rows]
    json.dump({"meta": meta, "layers": [{"key": k, "name": n} for k, n in LAYERS], "days": slim},
              open(os.path.join(DATA, "daily-series.json"), "w", encoding="utf-8"), ensure_ascii=False,
              separators=(",", ":"))
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment
    except ImportError:
        print("openpyxl not installed; skipped incidents.xlsx")
        return
    wb = Workbook()
    ws = wb.active; ws.title = "Cases"
    ws.append([h for _, h in CASE_COLS])
    for c in cases:
        ws.append([case_cell(c, k) for k, _ in CASE_COLS])
    for cell in ws[1]: cell.font = Font(bold=True)
    ws.freeze_panes = "B2"
    widths = {"A": 8, "B": 60, "C": 26, "L": 50, "P": 70, "Q": 60, "R": 60}
    for col, wd in widths.items(): ws.column_dimensions[col].width = wd
    ws2 = wb.create_sheet("Daily series")
    ws2.append([SERIES_HEAD[c] for c in SERIES_COLS])
    for r in rows:
        ws2.append([r[c] for c in SERIES_COLS])
    for cell in ws2[1]: cell.font = Font(bold=True)
    ws2.freeze_panes = "B2"
    ws3 = wb.create_sheet("About")
    about = [
        ["AgentWatch: AI agents getting around security and safety controls, disclosed cases"],
        [f"Series {meta['series_start']} to {meta['series_end']}; figures as of {meta['as_of']}"],
        [NOTICE],
        ["Layers: Hypothetical = described or attempted, no claim it worked; Claimed success = one source says it worked; "
         "Independently confirmed = 3+ unrelated sources; Tracked, not counted as active = lab, press or research disclosure "
         "kept out of the active count; Closed = the access route has been shut."],
        ["Threat level: independent indicator computed only from this dataset (5 lowest, 1 highest); not an official "
         "government alert level; not affiliated with the US Department of Defense or the DEF CON conference."],
        ["Descriptions are deliberately abstract: they say what kind of control was got around and what happened, never how to repeat it."],
    ]
    for a in about: ws3.append(a)
    ws3.column_dimensions["A"].width = 140
    for row in ws3.iter_rows():
        for cell in row: cell.alignment = Alignment(wrap_text=True)
    wb.properties.creator = "Social Impact Enterprises LLC"
    wb.properties.title = "AgentWatch data sheet"
    wb.save(os.path.join(DATA, "incidents.xlsx"))


if __name__ == "__main__":
    meta, cases, rows = build()
    write(meta, cases, rows)
    last = rows[-1]
    print(f"{len(cases)} cases, {len(rows)} days; today {last['date']}: {last['active']} active "
          f"({last['hypothetical']}/{last['claimed']}/{last['confirmed']}), {last['closed']} closed, "
          f"{last['tracked']} tracked, {last['all_time']} all-time")
    print(last["threat_reason"])
