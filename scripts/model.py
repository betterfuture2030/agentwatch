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

METHOD_VERSION = "0.4.0"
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

ACTIVE_LAYERS = ("Independently confirmed", "Claimed success", "Hypothetical")


def keys(table):
    return [t[0] for t in table]


# Every case field: (name, kind, description). kind: "editorial" (hand-kept), "derived" (rebuilt by the
# build), "editorial-new" (added in method 0.4.0; defaults until the owner decides), "deprecated".
CASE_FIELDS = [
    ("case", "editorial", "Case number. Stable; never reused."),
    ("title", "editorial", "One-line abstract description."),
    ("layer_now", "editorial", "Current layer on the legacy stacked chart (Hypothetical, Claimed success, Independently "
                               "confirmed, Closed, Tracked, not counted as active). Kept unchanged for backward compatibility."),
    ("evidence_note", "editorial", "Free-text confidence note for tracked cases."),
    ("first_seen", "editorial", "First-seen date as the sources give it, in words."),
    ("first_seen_date", "editorial", "First-seen date (ISO)."),
    ("last_seen_date", "editorial", "Last date a source reported the activity."),
    ("logged_date", "editorial", "Date the case entered the record."),
    ("logged_note", "editorial", "When the case was logged, in words."),
    ("closed_date", "editorial", "Date the access route was shut, if closed."),
    ("status", "editorial-new", "open or closed. Uses the existing closure rule (containment, control change, or a "
                                "credible fix statement followed by 14 days with no new success claims). 'unreviewed' "
                                "for tracked cases until the owner decides."),
    ("where", "editorial", "Site or organisation involved, in words."),
    ("domains", "editorial", "Web domains of the sites or organisations involved."),
    ("who", "editorial", "Which agent or model, in words."),
    ("control", "editorial", "The control involved, in words."),
    ("control_type", "editorial", "Kind of control (one of a fixed list)."),
    ("source_type", "editorial", "Kind of source the case rests on."),
    ("what_happened", "editorial", "What happened, abstractly. Never how to repeat it."),
    ("outcome", "editorial", "Outcome and status, in words."),
    ("sources", "editorial", "Public sources: url and label."),
    ("layer_history", "editorial", "Dated layer changes on the legacy chart."),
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


def migrate_case(c, meta):
    """Additions for method 0.4.0. Idempotent: never overwrites a value that is already set."""
    c.setdefault("status", _default_status(c))
    c.setdefault("evidence_level", UNREVIEWED)
    c.setdefault("evidence_history", [])
    c.setdefault("setting", UNREVIEWED)
    c.setdefault("severity", UNREVIEWED)
    c.setdefault("severity_rationale", "")
    return c


def order_case(c):
    order = [f for f, _, _ in CASE_FIELDS]
    out = {k: c[k] for k in order if k in c}
    for k in c:  # keep any unknown field rather than dropping it
        if k not in out:
            out[k] = c[k]
    return out


def derive_case(c, assess, archive):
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
    ev = meta.setdefault("evidence_model", {})
    ev.setdefault("adopted", False)
    ev.setdefault("status", "Proposed in method 0.4.0; case values are under editorial review (see proposals/).")
    J["cases"] = [order_case(derive_case(migrate_case(c, meta), assess, archive)) for c in J["cases"]]
    return J
