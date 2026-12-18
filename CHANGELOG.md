# Changelog

Data and method changes to AgentWatch, newest first. Method changes are described in detail in
[docs/METHOD_CHANGELOG.md](docs/METHOD_CHANGELOG.md). Entries tagged **correction** are listed on the
[/corrections](https://agentwatch.sie.life/corrections) page.

Data releases are tagged `data-vYYYY.MM.DD`; checksums of the data files are in `data/SHA256SUMS`.

## Unreleased (method 0.5.0, pre-release)

- **method** Owner adopted the evidence model (method 0.5.0). The headline now reports confirmed real-world
  incidents: 18 all-time and 2 open as of 2026-12-15. It previously reported 21 "active" cases, most of them agent
  posts. Case 37 is rated a single claim pending a specific Cisco Talos article. Case 35 is merged into case 34, so
  the all-time total is 58.

- **method** Evidence level, setting and status added to every case as separate fields; values are `unreviewed` until
  owner review. Proposals: `proposals/reclassification-v2.csv`.
- **method** Posts by AI agent accounts no longer count towards independence; the build enforces this.
- **method** `method_version` added to the case file and the daily series; method changelog started.
- **site** Page heading and opening text; case table rendered at build time for readers without JavaScript;
  schema.org Dataset JSON-LD; `robots.txt`, `sitemap.xml`, `feed.xml` (Atom) and a stable `data/latest.json`.
- **site** Accessibility: axe-core check in CI (light and dark themes), text alternatives for the ATCON strip, accessible
  names that match visible labels.
- **site** Feedback goes to a first-party endpoint (`/api/feedback`) once the owner configures it; until then, and
  without JavaScript, it falls back to FormSubmit. Privacy note updated.
- **data** Optional fields `consequences`, `mitre_atlas_techniques` and `owasp_agentic_refs` added to the schema (empty
  until reviewers assign them).
- **site** "By type of control" section (count, trend, and a lessons paragraph the editors will write) and generated
  monthly briefs at `/briefs/YYYY-MM`.
- **data** `us_nexus` added (US victim or system, US developer or operator, US government response, or none);
  `unreviewed` until owner review, and the "US nexus" filter appears once values are reviewed. Non-US cases are kept.
  Proposals: `proposals/us-nexus-v2.csv`.
- **site** Page heading and opening text state the US public-safety focus next to the not-affiliated disclaimers.
- **data** `attributed_to` and `attribution_confidence` added (empty / `unreviewed` until owner review). Proposals:
  `proposals/attribution-v2.csv`.
- **method** Wording guide (`docs/STYLE.md`) and a build-time wording lint (warnings only). Proposed rewrites:
  `proposals/wording-v2.csv`.
- **data** Per-case `severity` field added (data only; does not affect ATCON). Proposals: `proposals/severity-v2.csv`.
- **correction** 2026-12-16: `logged_date` of cases 1–4 and 6–18 now gives the true logging date (Sep 10, 2026); the
  reconstructed date they carried before is kept in `reconstructed_logged_date`. The chart is unchanged; the "new cases
  in the last 7 days" figure for days before Sep 10 changes accordingly.
- **correction** 2026-12-16: cases 19 and 20 have a month-only `last_seen_date` (2026-09), which the case drawer showed
  as an invalid date. It now reads "Sep 2026".
- **data** `first_seen_precision` and `date_note` added; cases 20, 22 and 23 carry a note explaining their first-seen
  date.
- **data** Harm rating added to `incidents.json` (`harm_rating`, `harm_rating_basis`). The CSV column
  `harm_rating_for_threat_level` (a duplicate of `harm_rating_for_atcon`) is deprecated and will be removed in the next
  release.
- **data** JSON Schema published at `data/incidents.schema.json` and checked in the build and in CI.
- **data** The DOI line is hidden: no Zenodo record will be published before the beta.

## 2026-12-16 (method 0.3.0)

- **method** ATCON named, and recalibrated twice in one day (see the method changelog, versions 0.2.0 and 0.3.0).
