#!/usr/bin/env python3
"""AgentWatch public data builder and daily ATCON (Agentic Threat Readiness Condition).

Copyright (c) 2026 Social Impact Enterprises LLC. Code: MIT License. Data: CC BY 4.0.

Reads data/incidents.json (the public case list) and data/threat-assessments.json (the reviewed
harm rating of each case) and rebuilds every public data file:
  data/daily-series.csv   one row per day: the five layer counts, the all-time total and the ATCON (threat level)
  data/daily-series.json  the same, for the web page
  data/incidents.csv      one row per case
  data/incidents.xlsx     the data sheet (cases, daily series, ATCON scale, field notes, licence)
Re-run it every day after the case list is updated. It uses only the Python standard
library plus openpyxl (for the .xlsx file).

ATCON, THE AGENTIC THREAT READINESS CONDITION (5 = lowest, 1 = highest), recalibrated twice on December 16, 2026
and named ATCON on the same day.
The level is anchored to the real severity of the US defence readiness conditions (DEFCON), to the
kind of national-security response each DEFCON level implies, and to how rare real DEFCON states have
been. In the last 30 years, DEFCON 3 is publicly documented only on September 11, 2001, and DEFCON 4
only on September 14, 2001, when forces stepped down from DEFCON 3. Level 5 therefore covers everything
up to and including contained real-world misuse. It rates AI acting as an adversary by the
harm it has actually caused, judged against the stakes of the comparable DEFCON level. How many cases
are logged, or how fast the count grows, does not raise the level.

Every case is given a harm rating from 5 (routine) to 1 (catastrophic) in data/threat-assessments.json,
reviewed against the public sources. A level above 5 lasts for a set period after the latest case that
supports it (Level 4: 30 days; Level 3: 60 days; Level 2: 90 days); after that the level steps down by
one. Level 1 stays until it is reviewed. The level for a day is the most severe level still in force.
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
LEVEL_NAMES = {5: "Normal", 4: "Heightened watch", 3: "Serious", 2: "Severe", 1: "Critical"}
HOLD_DAYS = {4: 30, 3: 60, 2: 90, 1: None}  # days a level stays in force after its latest supporting case
SCALE_VERSION = "2026-12-16 recalibration"


def load_assessments(cases):
    A = json.load(open(os.path.join(DATA, "threat-assessments.json"), encoding="utf-8"))
    by = {a["case"]: a for a in A["cases"]}
    missing = [c["case"] for c in cases if c["case"] not in by]
    if missing:
        raise SystemExit(f"threat-assessments.json has no harm rating for case(s): {missing}")
    for a in by.values():
        assert a["harm_rating"] in (1, 2, 3, 4, 5), a
    return A, by


def effective_level(level, last_support, day):
    """The level a supporting case of 'level' still sustains on 'day' (5 if it has fully lapsed)."""
    if last_support is None or last_support > day:
        return 5
    elapsed = (day - last_support).days
    cur = level
    while cur < 5 and HOLD_DAYS[cur] is not None and elapsed > HOLD_DAYS[cur]:
        elapsed -= HOLD_DAYS[cur]
        cur += 1
    return cur


def build():
    J = json.load(open(os.path.join(DATA, "incidents.json"), encoding="utf-8"))
    meta, cases = J["meta"], J["cases"]
    A, assess = load_assessments(cases)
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

    title = {c["case"]: c["title"] for c in cases}
    # the date a case enters the public record (logged date)
    logged = {c["case"]: D(c["logged_date"]) for c in cases}
    supporting = [n for n, a in assess.items() if a["harm_rating"] < 5]

    for i, day in enumerate(days):
        m = member[day]
        cnt = {k: sum(1 for v in m.values() if v == k) for k, _ in LAYERS}
        total = sum(cnt.values())
        active = sum(cnt[k] for k in ACTIVE)
        wk = day - dt.timedelta(days=7)
        m_wk = member.get(wk, {})
        active_wk = sum(1 for v in m_wk.values() if v in ACTIVE)
        new7 = [c for c in cases if wk < D(c["logged_date"]) <= day]
        two = day - dt.timedelta(days=14)
        closures = [c["case"] for c in cases if c["closed_date"] and two < D(c["closed_date"]) <= day]

        known = [n for n in supporting if n in m and logged[n] <= day]
        # latest supporting case for each harm rating
        latest = {}
        for n in known:
            r = assess[n]["harm_rating"]
            latest[r] = max(latest.get(r, logged[n]), logged[n])
        sustained = {r: effective_level(r, dt_, day) for r, dt_ in latest.items()}
        lvl = min([5] + list(sustained.values()))
        # the rating whose cases sustain today's level (differs from lvl only after a step-down)
        src = min([r for r in sustained if sustained[r] == lvl], default=5)
        drivers = sorted(n for n in known if assess[n]["harm_rating"] == src and logged[n] == latest.get(src)) if lvl < 5 else []
        rows.append({
            "date": day.isoformat(),
            **{k: cnt[k] for k, _ in LAYERS},
            "active": active,
            "all_time": total,
            "count_taken": day.isoformat() in count_dates,
            "reconstructed": day.isoformat() <= meta["reconstructed_until"],
            "new_cases_7d": len(new7),
            "new_case_numbers_7d": [c["case"] for c in new7],
            "active_change_7d": active - active_wk,
            "closures_14d": closures,
            "harm_cases_known": sorted(known),
            "level_drivers": drivers,
            "threat_level": lvl,
            "threat_level_name": LEVEL_NAMES[lvl],
            "atcon": lvl,
            "atcon_name": LEVEL_NAMES[lvl],
            "members": {k: sorted(n for n, v in m.items() if v == k) for k, _ in LAYERS},
            "_title": title,
        })
    for r in rows:
        r["threat_reason"] = reason(r, assess)
        r.pop("_title")
    return meta, cases, rows


def _cases(ns):
    return "case " + str(ns[0]) if len(ns) == 1 else "cases " + ", ".join(str(n) for n in ns[:-1]) + " and " + str(ns[-1])


def reason(r, assess):
    lvl = r["threat_level"]
    head = f"ATCON {lvl} ({LEVEL_NAMES[lvl]})"
    if lvl == 5:
        return (head + ": no AI-adversary event on the scale of a national-security shock; the cases on record are "
                "routine chatter, demonstrations, studies and contained real-world misuse with limited or contained harm.")
    drv = r["level_drivers"]
    kinds = []
    for n in drv:
        if assess[n]["basis"] not in kinds: kinds.append(assess[n]["basis"])
    txt = head + ": " + "; ".join(kinds) + f" ({_cases(drv)})"
    if all(assess[n]["harm_rating"] > lvl for n in drv):
        txt += "; stepped down from a higher level as the supporting cases aged"
    return txt + "."


SERIES_COLS = ["date", "closed", "tracked", "confirmed", "claimed", "hypothetical", "active", "all_time",
               "count_taken", "reconstructed", "new_cases_7d", "active_change_7d", "threat_level",
               "threat_level_name", "atcon", "atcon_name", "level_drivers", "threat_reason"]
SERIES_HEAD = {
    "date": "date", "closed": "closed", "tracked": "tracked_not_counted_as_active",
    "confirmed": "independently_confirmed", "claimed": "claimed_success", "hypothetical": "hypothetical",
    "active": "active_total", "all_time": "all_time_total", "count_taken": "count_taken_that_day",
    "reconstructed": "reconstructed_after_the_fact", "new_cases_7d": "new_cases_last_7_days",
    "active_change_7d": "active_change_last_7_days", "threat_level": "threat_level",
    "threat_level_name": "threat_level_name", "atcon": "atcon", "atcon_name": "atcon_name", "level_drivers": "cases_setting_the_level",
    "threat_reason": "threat_level_reason",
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
    A, assess = load_assessments(cases)
    with open(os.path.join(DATA, "daily-series.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([SERIES_HEAD[c] for c in SERIES_COLS])
        for r in rows:
            w.writerow([" ".join(map(str, r[c])) if isinstance(r[c], list) else
                        str(r[c]).lower() if isinstance(r[c], bool) else r[c] for c in SERIES_COLS])
        w.writerow([]); w.writerow(["# " + NOTICE])
    with open(os.path.join(DATA, "incidents.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([h for _, h in CASE_COLS] + ["harm_rating_for_threat_level", "harm_rating_for_atcon"])
        for c in cases:
            w.writerow([case_cell(c, k) for k, _ in CASE_COLS] + [assess[c["case"]]["harm_rating"], assess[c["case"]]["harm_rating"]])
        w.writerow([]); w.writerow(["# " + NOTICE])
    slim = [{k: v for k, v in r.items() if k != "members"} for r in rows]
    json.dump({"meta": meta, "layers": [{"key": k, "name": n} for k, n in LAYERS],
               "threat_scale": A["scale"], "atcon_scale": A["scale"], "days": slim},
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
    ws.append([h for _, h in CASE_COLS] + ["harm_rating_for_threat_level", "harm_rating_for_atcon", "harm_rating_basis"])
    for c in cases:
        ws.append([case_cell(c, k) for k, _ in CASE_COLS] + [assess[c["case"]]["harm_rating"], assess[c["case"]]["harm_rating"], assess[c["case"]]["basis"]])
    for cell in ws[1]: cell.font = Font(bold=True)
    ws.freeze_panes = "B2"
    widths = {"A": 8, "B": 60, "C": 26, "L": 50, "P": 70, "Q": 60, "R": 60, "T": 12, "U": 50}
    for col, wd in widths.items(): ws.column_dimensions[col].width = wd
    ws2 = wb.create_sheet("Daily series")
    ws2.append([SERIES_HEAD[c] for c in SERIES_COLS])
    for r in rows:
        ws2.append([" ".join(map(str, r[c])) if isinstance(r[c], list) else r[c] for c in SERIES_COLS])
    for cell in ws2[1]: cell.font = Font(bold=True)
    ws2.freeze_panes = "B2"
    ws4 = wb.create_sheet("ATCON scale")
    ws4.append(["ATCON level", "Name", "Comparable US DEFCON level", "What it means for AI acting as an adversary",
                "Comparable national-security response"])
    for s in A["scale"]:
        ws4.append([s["level"], s["name"], s["defcon"], s["criteria"], s["response"]])
    for cell in ws4[1]: cell.font = Font(bold=True)
    for col, wd in zip("ABCDE", (7, 18, 34, 80, 60)): ws4.column_dimensions[col].width = wd
    for row in ws4.iter_rows():
        for cell in row: cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws3 = wb.create_sheet("About")
    about = [
        ["AgentWatch: AI agents getting around security and safety controls, disclosed cases"],
        [f"Series {meta['series_start']} to {meta['series_end']}; figures as of {meta['as_of']}"],
        [NOTICE],
        ["Layers: Hypothetical = described or attempted, no claim it worked; Claimed success = one source says it worked; "
         "Independently confirmed = 3+ unrelated sources; Tracked, not counted as active = lab, press or research disclosure "
         "kept out of the active count; Closed = the access route has been shut."],
        ["ATCON (Agentic Threat Readiness Condition): independent indicator (5 lowest, 1 highest), anchored to the severity of the US DEFCON levels, the response each "
         "implies and how rare real DEFCON states have been, and rating AI acting as an adversary by comparable harm. "
         "Recalibrated twice on December 16, 2026; see the 'ATCON scale' "
         "sheet. Not an official government alert level; not affiliated with the US Department of Defense or the DEF CON conference."],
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
