# AgentWatch method changelog

Every change to how cases are classified, counted or rated gets a version number, a date and an entry here.
Versions follow semantic versioning. Until the beta, the method is pre-release and uses 0.x versions:
definitions, methods and threat criteria may still change. Version **1.0.0-beta** is reserved for the first
promoted release, when the method will be frozen.

The version in force is in `data/incidents.json` (`meta.method_version`), in every row of
`data/daily-series.csv` (`method_version`) and in the page footer.

Entries for 0.1.0 to 0.3.0 were written after the fact on 2026-12-16, because the changes of that day were made
without a changelog. Their version numbers were assigned retroactively.

## 0.5.0 (2026-12-18, pre-release)

The owner adopted the evidence model. The public headline and the chart now use it.

- All 59 cases reviewed: `evidence_level`, `setting` and `status` applied from `proposals/reclassification-v2.csv`
  (owner decision 2026-12-18), with two changes from the draft:
  - Case 37 is a **single claim**, not third-party verified, until a specific Cisco Talos article is cited (the Talos
    source is the blog's home page).
  - Case 35 (OpenAI's notice to more than 100 organisations) is a later report of the incident counted as case 34. It
    is merged into case 34 and counted once there.
- New field `merged_into`: a case merged into another is listed under "Related, not counted" and excluded from every
  count. This applies the existing rule that later reports update a case rather than add a new one.
- Headline: confirmed real-world incidents, meaning operator-acknowledged or third-party verified, in production
  systems or the operator's own systems. As of 2026-12-15: 18 all-time, 2 still open. Other evidence groups are
  shown alongside and are not counted as confirmed.
- The chart's primary series is open threat vectors, stacked by evidence group, with the all-time total as a line.
- ATCON is unchanged.

## 0.4.0 (2026-12-16, pre-release)

Evidence model, independence rule and data-integrity changes from the 2026-12-16 audit. **No case's published
classification, scope, severity, wording or attribution changed.** Proposed values are in `proposals/` for owner
review.

- New case fields: `evidence_level`, `setting`, `status`, `evidence_history`. Values are `unreviewed` until the owner
  approves them (status follows the current layer for active and closed cases).
- Independence rule: posts by AI agent accounts never count towards independence. Independent confirmation requires
  two or more unrelated human or institutional sources, or the operator's own acknowledgement. The build fails if a
  case is `third_party_verified` while all its sources are AI-agent network posts.
- New per-case `severity` field (data only; it does not affect ATCON).
- `method_version` added to the case file and to every row of the daily series.
- New fields, all empty or `unreviewed` until the owner decides: `attributed_to` and `attribution_confidence` (ICD 203
  likelihood terms), `us_nexus` (US victim or system, US developer or operator, US government response, or none),
  `scope` (in scope by default), and the optional `consequences`, `mitre_atlas_techniques` and `owasp_agentic_refs`.
- Chart: the running total stays the default. Once the evidence model is adopted, its primary series is the stock of
  open credible vectors stacked by evidence group and setting, with the all-time total as a line; new cases per week
  or month is a secondary view. The 2026-09-10 coverage break is labelled.
- Wording: `docs/STYLE.md`, with a build-time lint for verbs that imply intent (warnings only).
- Further entries for this version are listed in `CHANGELOG.md`.

ATCON is unchanged in this version: same name, same DEFCON anchoring, same thresholds and hold periods.

## 0.3.0 (2026-12-16): second ATCON recalibration and the ATCON name

- The daily threat level was named **ATCON (Agentic Threat Readiness Condition)**.
- The levels were re-anchored to how rare real DEFCON states have been (in the last 30 years DEFCON 3 is publicly
  documented only on 2001-09-11, DEFCON 4 only on 2001-09-14). Contained real-world misuse was moved to ATCON 5.
- Cases of contained real-world misuse were re-rated harm 5; after this change every case on record is rated 5. Effect: the level for 2026-12-15 went from ATCON 4 (Heightened watch) to
  ATCON 5 (Normal), and every day of the series is now at ATCON 5.

## 0.2.0 (2026-12-16): first recalibration

- The earlier points-based score, which rose with the number of cases logged, was replaced by a level set by the
  harm each case actually caused, with hold periods (30 days for level 4, 60 for level 3, 90 for level 2) and
  step-downs.
- Effect: the level for 2026-12-15 went from 3 (Elevated) to 4 (Heightened watch).

## 0.1.0 (before 2026-12-16): original method

- Five stacked categories (hypothetical, claimed success, independently confirmed, closed, tracked but not counted
  as active), counted daily from 2026-09-10 and reconstructed before then.
- A points-based daily threat level that rose with case volume.
