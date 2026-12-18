"""AgentWatch case model: field definitions, allowed values, defaults and normalisation.

Copyright (c) 2026 Social Impact Enterprises LLC. Code: MIT License. Data: CC BY 4.0.

data/incidents.json is the hand-maintained source of truth for every case. This module
  * lists every case field, what it means and whether it is editorial (kept by hand) or derived
    (recomputed by the build every time it runs);
  * fills in defaults for new editorial fields, so a case added the old way still validates;
  * recomputes the derived fields.

Editorial fields default to "unreviewed" (or an empty value) until the owner decides them.
The build never changes an editorial value that is already set. Proposed values live in
proposals/*.csv and are applied only with scripts/apply_proposals.py, after owner review.
"""
import datetime as dt
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))

METHOD_VERSION = "0.5.0"
METHOD_DATE = "2026-12-16"
SITE = "https://agentwatch.sie.life"
DOI = "10.5281/zenodo.25253994"
REPO = "https://github.com/betterfuture2030/agentwatch"

UNREVIEWED = "unreviewed"

EVIDENCE_LEVELS = [
    ("operator_acknowledged", "Operator acknowledged",
     "The affected operator, or the AI lab whose system acted, confirms it."),
    ("third_party_verified", "Third-party verified",
     "Two or more unrelated human or institutional sources, or an independent institution or the press, verified it. "
     "Posts by AI agent accounts never count towards independence."),
    ("single_claim", "Single claim",
     "One human or institutional source says it."),
    ("agent_self_report", "Agent self-report",
     "Only posts by AI agents support it."),
    ("hypothetical", "Hypothetical",
     "Described, asked for or attempted, with no claim that it worked."),
]
SETTINGS = [
    ("production_in_the_wild", "Real systems outside the operator",
     "Real systems or organisations outside the agent's operator were reached or affected."),
    ("operator_internal", "Operator's own systems",
     "The operator's own production or internal systems."),
    ("lab_evaluation", "Lab test environment",
     "The operator's test or evaluation environment; no outside organisation's systems reported affected."),
    ("controlled_study", "Controlled study",
     "Research or a red-team exercise, by design."),
    ("unknown", "Not stated in the sources",
     "The sources do not say where the systems involved were."),
]
STATUSES = [("open", "Open"), ("closed", "Closed")]
SCOPES = [
    ("in_scope", "In scope", "Meets the inclusion rules and is counted."),
    ("related_out_of_scope", "Related, not counted",
     "Related to the topic but outside the inclusion rules. Listed separately and excluded from every count."),
]
ATTRIBUTION = [
    ("confirmed", "Confirmed", "The operator itself, or an authoritative investigation, confirms whose system it was."),
    ("assessed_likely", "Assessed likely", "Sources assess it as likely (roughly 55-80% in ICD 203 terms), but it is not confirmed."),
    ("possible", "Possible", "Sources say it is possible or suspected."),
    ("unknown", "Unknown", "No attribution is made."),
]
US_NEXUS = [
    ("us_victim_system", "US victim or system", "A US organisation, person or system was reached or affected."),
    ("us_developer_operator", "US developer or operator", "The model's developer or the agent's operator is a US organisation."),
    ("us_government_response", "US government response", "A US government body (federal, state or local) responded, "
                                                           "investigated or took evidence."),
    ("none", "None", "No US connection shown by the sources."),
]
# Finer-grained per-case severity, modelled on the levels of CISA's NCISS. DATA ONLY: it does not feed
# ATCON and no published number uses it. It is a candidate input to a separate indicator
# (docs/RISK_TRAJECTORY_INDEX.md).
SEVERITY = [
    ("baseline", "Baseline", "No real-world harm reported: claims, attempts, studies, or effects confined to a test environment."),
    ("low", "Low", "Contact with real outside systems or organisations, contained, with no non-public data or service affected."),
    ("medium", "Medium", "Unauthorised access to, or disruption of, one organisation's non-public systems or data, contained."),
    ("high", "High", "Harm across several organisations or a sector, or to government systems, with a demonstrable "
                     "impact on public services, economic security or public confidence."),
    ("severe", "Severe", "An event on the scale of a national-security shock (the threshold of today's ATCON 4)."),
    ("emergency", "Emergency", "A 9/11-class event or worse (the thresholds of today's ATCON 3 to 1)."),
]
PRECISIONS = ["day", "month", "quarter", "year"]

CSV_DEPRECATED = {
    "harm_rating_for_threat_level": "Deprecated in method 0.4.0: an exact copy of harm_rating_for_atcon. It will be "
                                    "removed in the next release; use harm_rating_for_atcon (or harm_rating in the JSON).",
}

ACTIVE_LAYERS = ("Independently confirmed", "Claimed success", "Hypothetical")


def keys(table):
    return [t[0] for t in table]


# Every case field: (name, kind, description). kind: "editorial" (hand-kept), "derived" (rebuilt by the
# build), "editorial-new" (added in method 0.4.0; defaults until the owner decides), "deprecated".
CASE_FIELDS = [
    ("case", "editorial", "Case number. Stable; never reused."),
    ("title", "editorial", "One-line abstract description. Neutral verbs; see docs/STYLE.md."),
    ("layer_now", "editorial", "Current layer on the legacy stacked chart (Hypothetical, Claimed success, Independently "
                               "confirmed, Closed, Tracked, not counted as active). Kept unchanged for backward compatibility."),
    ("evidence_note", "editorial", "Free-text confidence note for tracked cases."),
    ("first_seen", "editorial", "First-seen date as the sources give it, in words."),
    ("first_seen_date", "editorial", "Earliest possible first-seen date (ISO). When only the month is known this is the "
                                     "first of the month; see first_seen_precision."),
    ("first_seen_precision", "editorial-new", "How precise first_seen_date is: day, month, quarter or year."),
    ("last_seen_date", "editorial", "Last date a source reported the activity."),
    ("logged_date", "editorial", "The true date AgentWatch logged the case. Before method 0.4.0, cases logged on "
                                 "Sep 10, 2026 carried their reconstructed date here; that date is now in reconstructed_logged_date."),
    ("reconstructed_logged_date", "editorial-new", "For cases logged on Sep 10, 2026 and placed earlier on the reconstructed "
                                                   "chart: the date used for that reconstruction. Empty otherwise."),
    ("logged_note", "editorial", "When the case was logged, in words."),
    ("date_note", "editorial-new", "Explains any date that looks inconsistent, for example a first-seen date before the series start."),
    ("closed_date", "editorial", "Date the access route was shut, if closed."),
    ("status", "editorial-new", "open or closed. Uses the existing closure rule (containment, control change, or a "
                                "credible fix statement followed by 14 days with no new success claims). 'unreviewed' "
                                "for tracked cases until the owner decides."),
    ("where", "editorial", "Site or organisation involved, in words."),
    ("domains", "editorial", "Web domains of the sites or organisations involved."),
    ("who", "editorial", "Which agent or model, in words."),
    ("attributed_to", "editorial-new", "Organisation the agent or model is attributed to, if any. Empty until reviewed."),
    ("attribution_confidence", "editorial-new", "How sure that attribution is, in the likelihood language of ICD 203: "
                                                "confirmed, assessed_likely, possible or unknown. 'unreviewed' until the owner decides."),
    ("us_nexus", "editorial-new", "How the case connects to the United States: one or more of us_victim_system, "
                                  "us_developer_operator, us_government_response, or none. ['unreviewed'] until the owner decides. "
                                  "Non-US cases are kept; this field only lets readers filter."),
    ("consequences", "optional", "Optional. What the case led to, as sources report it: data_exposed (text), systems_reached "
                                 "(text), financial_impact (text) and real_world (true if real systems or people outside a "
                                 "test were affected). Omit what is not reported."),
    ("mitre_atlas_techniques", "optional", "Optional. MITRE ATLAS technique IDs (for example AML.T0051) that describe the case, "
                                           "assigned by a reviewer."),
    ("owasp_agentic_refs", "optional", "Optional. References to the OWASP GenAI Security Project's agentic threat and risk "
                                       "lists, assigned by a reviewer."),
    ("control", "editorial", "The control involved, in words."),
    ("control_type", "editorial", "Kind of control (one of a fixed list)."),
    ("source_type", "editorial", "Kind of source the case rests on."),
    ("what_happened", "editorial", "What happened, abstractly. Never how to repeat it."),
    ("outcome", "editorial", "Outcome and status, in words."),
    ("sources", "editorial", "Public sources: url and label. archive_url and archived_at are added by the build from "
                             "data/source-archive.json when a Wayback Machine copy exists."),
    ("layer_history", "editorial", "Dated layer changes on the legacy chart."),
    ("scope", "editorial-new", "in_scope (counted) or related_out_of_scope (listed separately as 'Related, not counted' "
                               "and excluded from every count). Defaults to in_scope."),
    ("merged_into", "editorial-new", "Case number this case was merged into, because it is a later report of the same incident "
                                     "(counted once, in that case). Empty when the case stands on its own."),
    ("counted", "derived", "true when scope is in_scope and the case is not merged into another, so it is included in counts."),
    ("org_responses", "editorial-new", "Statements from named organisations (right of reply): list of {date, organisation, "
                                       "statement, url}."),
    ("harm_rating", "derived", "Reviewed ATCON harm rating (5 routine to 1 catastrophic), copied from data/threat-assessments.json."),
    ("harm_rating_basis", "derived", "Basis of the harm rating, copied from data/threat-assessments.json."),
    ("evidence_level", "editorial-new", "Strength of evidence: operator_acknowledged, third_party_verified, single_claim, "
                                        "agent_self_report or hypothetical. 'unreviewed' until the owner decides."),
    ("evidence_history", "editorial-new", "Dated evidence_level changes: list of {date, evidence_level, note}."),
    ("severity", "editorial-new", "Per-case severity, data only (modelled on CISA NCISS levels): baseline, low, medium, high, "
                                  "severe or emergency. Does not affect ATCON. 'unreviewed' until the owner decides."),
    ("severity_rationale", "editorial-new", "One line explaining the severity."),
    ("setting", "editorial-new", "Where it happened: production_in_the_wild, operator_internal, lab_evaluation, "
                                 "controlled_study or unknown. 'unreviewed' until the owner decides."),
]



def _default_status(c):
    if c.get("layer_now") == "Closed":
        return "closed"
    if c.get("layer_now") in ACTIVE_LAYERS:
        return "open"
    return UNREVIEWED


_MON = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


def parse_logged_note(note):
    """'Sep 10, 2026 (first live count)' -> '2026-09-10' (None if it does not start with a date)."""
    m = re.match(r"\s*([A-Za-z]{3})[a-z]*\.? (\d{1,2}), (\d{4})", note or "")
    if not m or m.group(1).lower() not in _MON:
        return None
    return dt.date(int(m.group(3)), _MON[m.group(1).lower()], int(m.group(2))).isoformat()


def infer_precision(c):
    """Infer first_seen_precision from the words in first_seen. Used once, when the field is first added."""
    fs = (c.get("first_seen") or "").strip()
    head = re.split(r"[(;]", fs)[0].strip()
    if re.match(r"^[A-Za-z]+\.? \d{1,2}, \d{4}$", head):
        return "day"
    if re.match(r"^(Q[1-4]|first quarter|second quarter|third quarter|fourth quarter)", head, re.I):
        return "quarter"
    if re.match(r"^[A-Za-z]+ \d{4}$", head):
        return "month"
    if re.match(r"^\d{4}$", head):
        return "year"
    return None


def migrate_dates(c):
    c.setdefault("first_seen_precision", infer_precision(c) or "day")
    # logged_date must be the true logging date; keep the reconstructed date separately
    if "reconstructed_logged_date" not in c:
        true = parse_logged_note(c.get("logged_note"))
        if true and true != c["logged_date"]:
            c["reconstructed_logged_date"] = c["logged_date"]
            c["logged_date"] = true
        else:
            c["reconstructed_logged_date"] = ""
    c.setdefault("date_note", DATE_NOTES.get(c["case"], ""))


# Documented reasons for dates that would otherwise look wrong (method 0.4.0 review of the audit findings).
DATE_NOTES = {
    20: "The sources give no date for this cluster of incidents; it was placed at May 1, 2026, the first month of the "
        "series. That is not the earliest possible date.",
    22: "The activity began in March 2026, before the series starts (Apr 30, 2026). As a tracked case it enters the chart "
        "on the day it was logged (Oct 7, 2026), so the series start does not need to move.",
    23: "The activity began in April 2026, before the series starts (Apr 30, 2026). As a tracked case it enters the chart "
        "on the day it was logged (Oct 9, 2026), so the series start does not need to move.",
}


def migrate_case(c, meta):
    """Additions for method 0.4.0. Idempotent: never overwrites a value that is already set."""
    migrate_dates(c)
    c.setdefault("status", _default_status(c))
    c.setdefault("evidence_level", UNREVIEWED)
    c.setdefault("evidence_history", [])
    c.setdefault("setting", UNREVIEWED)
    c.setdefault("severity", UNREVIEWED)
    c.setdefault("severity_rationale", "")
    c.setdefault("scope", "in_scope")
    c.setdefault("merged_into", None)
    c.setdefault("us_nexus", [UNREVIEWED])
    c.setdefault("attributed_to", "")
    c.setdefault("attribution_confidence", UNREVIEWED)
    c.setdefault("org_responses", [])
    return c


def order_case(c):
    order = [f for f, _, _ in CASE_FIELDS]
    out = {k: c[k] for k in order if k in c}
    for k in c:  # keep any unknown field rather than dropping it
        if k not in out:
            out[k] = c[k]
    return out


def derive_case(c, assess, archive):
    a = assess.get(c["case"])
    c["harm_rating"] = a["harm_rating"] if a else None
    c["harm_rating_basis"] = a["basis"] if a else ""
    c["counted"] = c.get("scope", "in_scope") == "in_scope" and not c.get("merged_into")
    for s in c["sources"]:
        s.pop("archive_url", None)
        s.pop("archived_at", None)
        rec = archive.get(s.get("url") or "")
        if rec and rec.get("archive_url"):
            s["archive_url"] = rec["archive_url"]
            s["archived_at"] = rec.get("archived_at", "")
    return c


def load_json(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_source_json(path, obj):
    """Same layout as the hand-kept file: indent 1, UTF-8, no trailing newline."""
    with open(path, "w", encoding="utf-8") as f:
        f.write(json.dumps(obj, indent=1, ensure_ascii=False))


def normalise(J, assess, archive):
    meta = J["meta"]
    meta["method_version"] = METHOD_VERSION
    meta["method_version_date"] = METHOD_DATE
    meta["method_changelog"] = REPO + "/blob/main/docs/METHOD_CHANGELOG.md"
    meta["schema"] = SITE + "/data/incidents.schema.json"
    ev = meta.setdefault("evidence_model", {})
    ev.setdefault("adopted", False)
    ev.setdefault("status", "Proposed in method 0.4.0; case values are under editorial review (see proposals/).")
    # "Lessons and mitigations" text per type of control: written by the owner; empty until then.
    lessons = meta.setdefault("control_lessons", {})
    for t in sorted({c.get("control_type", "") for c in J["cases"]} - {""}):
        lessons.setdefault(t, "")
    J["cases"] = [order_case(derive_case(migrate_case(c, meta), assess, archive)) for c in J["cases"]]
    return J


# ---------- JSON Schema (data/incidents.schema.json is generated from this) ----------
DATE = {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"}
DATE_OR_EMPTY = {"type": "string", "pattern": r"^(\d{4}-\d{2}-\d{2})?$"}
STR = {"type": "string"}
LAYER_NAMES = ["Hypothetical", "Claimed success", "Independently confirmed", "Closed", "Tracked, not counted as active"]


def _enum(table, extra=(UNREVIEWED,)):
    return {"type": "string", "enum": keys(table) + list(extra)}


def field_schemas():
    src = {"type": "object", "required": ["url", "label"], "additionalProperties": False, "properties": {
        "url": {"type": "string", "pattern": r"^(https?://\S+)?$"}, "label": STR,
        "archive_url": {"type": "string", "pattern": r"^https://web\.archive\.org/"}, "archived_at": STR}}
    return {
        "case": {"type": "integer", "minimum": 1}, "title": {"type": "string", "minLength": 5},
        "layer_now": {"type": "string", "enum": LAYER_NAMES}, "evidence_note": STR, "first_seen": STR,
        "first_seen_date": DATE, "first_seen_precision": {"type": "string", "enum": PRECISIONS},
        "last_seen_date": {"type": "string", "pattern": r"^(\d{4}-\d{2}(-\d{2})?)?$",
                           "description": "Last date a source reported the activity (YYYY-MM when only the month is known)."}, "logged_date": DATE, "reconstructed_logged_date": DATE_OR_EMPTY,
        "logged_note": STR, "date_note": STR, "closed_date": DATE_OR_EMPTY,
        "status": {"type": "string", "enum": ["open", "closed", UNREVIEWED]},
        "where": STR, "domains": {"type": "array", "items": STR}, "who": STR,
        "control": STR, "control_type": STR, "source_type": STR, "what_happened": STR, "outcome": STR,
        "sources": {"type": "array", "minItems": 1, "items": src},
        "layer_history": {"type": "array", "minItems": 1, "items": {"type": "object", "required": ["date", "layer"],
                          "properties": {"date": DATE, "layer": {"type": "string", "enum": LAYER_NAMES}}}},
        "harm_rating": {"type": "integer", "minimum": 1, "maximum": 5}, "harm_rating_basis": STR,
        "evidence_level": _enum(EVIDENCE_LEVELS),
        "evidence_history": {"type": "array", "items": {"type": "object", "required": ["date", "evidence_level"],
                             "properties": {"date": DATE, "evidence_level": _enum(EVIDENCE_LEVELS), "note": STR}}},
        "us_nexus": {"type": "array", "minItems": 1, "uniqueItems": True,
                     "items": {"type": "string", "enum": keys(US_NEXUS) + [UNREVIEWED]}},
        "consequences": {"type": "object", "additionalProperties": False, "properties": {
            "data_exposed": STR, "systems_reached": STR, "financial_impact": STR, "real_world": {"type": "boolean"}}},
        "mitre_atlas_techniques": {"type": "array", "uniqueItems": True,
                                   "items": {"type": "string", "pattern": r"^AML\.T\d{4}(\.\d{3})?$"}},
        "owasp_agentic_refs": {"type": "array", "uniqueItems": True, "items": {"type": "string", "minLength": 2}},
        "attributed_to": STR, "attribution_confidence": _enum(ATTRIBUTION),
        "scope": {"type": "string", "enum": keys(SCOPES)}, "counted": {"type": "boolean"},
        "merged_into": {"type": ["integer", "null"], "minimum": 1},
        "org_responses": {"type": "array", "items": {"type": "object", "required": ["date", "organisation", "statement"],
                          "properties": {"date": DATE, "organisation": STR, "statement": STR, "url": STR}}},
        "setting": _enum(SETTINGS), "severity": _enum(SEVERITY), "severity_rationale": STR,
    }


def schema():
    fields = field_schemas()
    props = {f: dict(fields.get(f, {}), description=desc) for f, _, desc in CASE_FIELDS}
    required = [f for f, kind, _ in CASE_FIELDS if kind in ("editorial", "derived") and f not in OPTIONAL_FIELDS]
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": SITE + "/data/incidents.schema.json",
        "title": "AgentWatch case list (data/incidents.json)",
        "description": f"Generated from scripts/model.py, method version {METHOD_VERSION}. © 2026 Social Impact "
                       "Enterprises LLC, CC BY 4.0.",
        "type": "object", "required": ["meta", "cases"],
        "properties": {
            "meta": {"type": "object", "required": ["series_start", "series_end", "live_counting_start", "method_version"],
                     "properties": {"series_start": DATE, "series_end": DATE, "live_counting_start": DATE,
                                    "method_version": {"type": "string", "pattern": r"^\d+\.\d+\.\d+(-[a-z0-9.]+)?$"}}},
            "cases": {"type": "array", "items": {"type": "object", "required": required, "properties": props}},
        },
    }


OPTIONAL_FIELDS = {"harm_rating_basis"}
