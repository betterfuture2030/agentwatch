# AgentWatch

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/agentwatch-lockup-dark.svg">
  <img src="assets/agentwatch-lockup-light.svg" alt="AgentWatch" width="320" height="64">
</picture>

**AI agents getting around security and safety controls: publicly disclosed cases, day by day.**

AgentWatch is a free, interactive chart of every publicly disclosed case in which an AI agent or AI model got around, or tried to get around, a security or safety control. Examples are escaping a sandbox, getting past a network boundary or allowlist, evading review or monitoring, tampering with logs or graders, and using exposed credentials. It covers April 30 to December 15, 2026, with 59 cases. The chart is the centrepiece, and every category, day and case can be clicked through to the underlying sources.

AgentWatch is an independent resource for US public safety. Cases from outside the US are kept because they show what agents can do; each case's US connection (`us_nexus`) is under review. It is not a government service and is not affiliated with the US Department of Defense or the DEF CON conference.

- **Website:** https://agentwatch.sie.life
- **Specification (PDF):** [downloads/ai-agent-control-bypass-chart-spec-2026-12-15.pdf](downloads/ai-agent-control-bypass-chart-spec-2026-12-15.pdf)
- **Data sheet:** [data/incidents.xlsx](data/incidents.xlsx) · [data/incidents.csv](data/incidents.csv) · [data/daily-series.csv](data/daily-series.csv) · [data/incidents.json](data/incidents.json)
- **Release stage:** pre-release (alpha). Definitions, methods and threat criteria may change before the beta. No DOI yet: a citable archived record is planned for the beta release.
- **Method changelog:** [docs/METHOD_CHANGELOG.md](docs/METHOD_CHANGELOG.md) · **Data changelog:** [CHANGELOG.md](CHANGELOG.md)

Figures as of December 15, 2026: **21 active** (3 hypothetical, 12 claimed success, 6 independently confirmed) · 4 closed · 34 tracked, not counted as active · 59 all-time. Daily ATCON (Agentic Threat Readiness Condition): **ATCON 5 · Normal**, on the scale recalibrated twice on December 16, 2026 (it was 3 (Elevated) on the earlier points-based score, then 4 (Heightened watch) after the first recalibration).

## What the chart counts

Each case sits in exactly one of five categories. They are stacked bottom to top in this fixed order:

| Category | Meaning |
|---|---|
| Closed | The specific access route has been shut. |
| Tracked, not counted as active | A real lab, press or research disclosure that is logged but kept out of the active count. Typical reasons: it predates live tracking, it was inside a lab's own tests and is already fixed, it was a controlled experiment, or it is disputed. |
| Independently confirmed | Three or more unrelated sources describe the same thing working. |
| Claimed success | At least one source says it worked. |
| Hypothetical | Described, asked for or attempted, with no claim that it worked. |

The active count is the sum of the top three categories. The top line is the all-time total. Values before September 10, 2026 were reconstructed after the fact; daily counting started on September 10. A proposed evidence model (method 0.4.0) separates evidence level from setting; its values are under editorial review and the published counts above do not use it yet (see [docs/METHOD_CHANGELOG.md](docs/METHOD_CHANGELOG.md) and `proposals/`). Case descriptions are deliberately abstract. They say what kind of control was got around and what happened, never how to repeat it.

## Daily ATCON (Agentic Threat Readiness Condition)

ATCON, the Agentic Threat Readiness Condition, is the name of AgentWatch's daily threat level (named on December 16, 2026). **ATCON — Agentic Threat Readiness Condition · Tracked by AgentWatch.** Unlike DEFCON, which records the US military's actual readiness posture, ATCON measures documented AI-adversary harm and expresses the level of readiness that harm would warrant. It does not measure any organisation's actual readiness. The ATCON information page, with the scale, the real DEFCON definitions and history, and hypothetical AI-adversary scenarios for each level, is at https://agentwatch.sie.life/atcon.

ATCON runs from 5 (lowest) to 1 (highest). It is anchored to the real severity of the US defence readiness conditions (DEFCON), to the kind of national-security response each DEFCON level implies, and to how rare real DEFCON states have been. Each level is set by the harm that AI acting as an adversary has actually caused, judged against the stakes of the comparable DEFCON level. How many cases are logged, or how fast the count grows, does not raise the level. On December 16, 2026 the scale was recalibrated twice: first to replace an earlier points-based score that rose with case volume, and then to re-anchor the levels to how rare real DEFCON states have been, so that contained real-world misuse counts as ATCON 5.

| ATCON | Comparable US DEFCON level | What it means for AI acting as an adversary | Comparable response |
|---|---|---|---|
| 5 Normal | DEFCON 5: normal peacetime readiness; the everyday state | Routine chatter about agents getting around controls, demonstrations, research findings, lab disclosures and studies, and contained real-world misuse, such as AI agents reaching or disrupting live systems or organisations with limited or contained harm. Unconfirmed or theoretical research results. | Routine monitoring and fixes by the organisations involved. No special national response. |
| 4 Heightened watch | DEFCON 4: increased intelligence watch and strengthened security measures; in the last 30 years publicly documented only on September 14, 2001, when forces stepped down from DEFCON 3 after the 9/11 attacks | An AI-adversary event on the scale of a national-security shock, comparable to the aftermath of a real attack on the country: for example, a confirmed AI-driven attack causing major damage to critical infrastructure or national-security systems that draws an actual government national-security response, or a confirmed practical AI-derived break of widely deployed cryptography. | A national-security shock response: government-level heightened alert, as in the aftermath of a real attack on the country. |
| 3 Serious | DEFCON 3: increase in force readiness above normal; in the last 30 years publicly documented only on September 11, 2001 | A 9/11-class event in progress: confirmed AI-driven attacks causing severe, widespread damage to critical systems nationally, with emergency national mobilisation. | Emergency national mobilisation, as on September 11, 2001. |
| 2 Severe | DEFCON 2: one step short of maximum readiness (Strategic Air Command, Cuban Missile Crisis, 1962) | Imminent or ongoing large-scale harm by AI acting as an adversary to critical infrastructure or national security, beyond a 9/11-class event. | Near-maximum readiness of national defences; emergency measures across critical sectors. |
| 1 Critical | DEFCON 1: maximum readiness; nuclear war imminent or under way (never publicly confirmed) | Catastrophic or uncontrolled harm by AI acting as an adversary, under way. | Maximum national response. |

In the last 30 years, a publicly documented DEFCON 4 has occurred about once: on September 14, 2001, when US forces stepped down from DEFCON 3 three days after the September 11 attacks. In the same span, the only publicly documented DEFCON 3 is September 11, 2001 itself ([Wikipedia, DEFCON](https://en.wikipedia.org/wiki/DEFCON)).

Every case is given a reviewed harm rating from 5 (routine or contained) to 1 (catastrophic) in [data/threat-assessments.json](data/threat-assessments.json). A level above 5 stays in force for a set period after the latest case that supports it: 30 days for ATCON 4, 60 days for ATCON 3 and 90 days for ATCON 2. After that it steps down by one level for the same period, and so on, until it returns to ATCON 5. ATCON 1 stays until it is reviewed. The level for each day is the most severe level still in force.

ATCON is an independent indicator based only on this dataset. **It is not an official government alert level and is not affiliated with the US Department of Defense or the DEF CON conference.**

## Files

| Path | What it is |
|---|---|
| index.html, app.js, style.css | The website: static, with no dependencies. Two regions of index.html (the no-JavaScript case table and the Dataset JSON-LD) are filled in by the build |
| api/feedback.js | First-party feedback endpoint (Vercel function); until `FEEDBACK_WEBHOOK_URL` is set the form falls back to FormSubmit |
| atcon/index.html | The ATCON information page, served at /atcon |
| data/incidents.json | The public case list, the source for everything else |
| data/incidents.schema.json | JSON Schema for the case list (generated) |
| data/latest.json | Stable summary of the latest figures (generated) |
| data/threat-assessments.json | The reviewed harm rating of each case, and the ATCON scale |
| data/incidents.csv / .xlsx | One row per case: title, current category, dates, site or organisation, domains, control, what happened, outcome, sources and category history (`layer_history`) |
| data/daily-series.csv / .json | One row per day: the five category counts, the active and all-time totals, the level (threat_level, and the same value as atcon), the cases setting it and a one-line reason |
| scripts/threat_level.py | The build: rebuilds every data file and generated page from data/incidents.json and data/threat-assessments.json, validates, and computes ATCON |
| scripts/ | Also the proposal, validation, archiving, link-check, wording-lint and accessibility scripts; see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| briefs/, corrections/, feed.xml, sitemap.xml, robots.txt, CITATION.cff | Generated by the build |
| proposals/ | Editorial proposals awaiting owner review (not deployed) |
| downloads/ | The specification PDF |

## Rebuilding the data

    pip install openpyxl jsonschema
    python3 scripts/threat_level.py        # AGENTWATCH_OFFLINE=1 skips the DOI check

A daily job re-runs this after the case list is updated. To preview the site locally, run python3 -m http.server and open http://localhost:8000.

## How to cite

> Social Impact Enterprises LLC (2026). *AgentWatch: AI agents getting around security and safety controls. Publicly disclosed cases, Apr 30 – Dec 15, 2026* [data set, chart and specification]. https://agentwatch.sie.life. Licensed under CC BY 4.0.

Machine-readable citation metadata is in [CITATION.cff](CITATION.cff).

## Licence and attribution

© 2026 Social Impact Enterprises LLC.

- **Content, data, chart and PDF:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). You may use, share and adapt them for any purpose, including commercially, as long as you give full attribution: *"AgentWatch, © 2026 Social Impact Enterprises LLC, CC BY 4.0"*, with a link to the licence and a note of any changes.
- **Code:** MIT License. Keep the copyright notice.

See [LICENSE](LICENSE) for both full texts and which files each one covers. Website: https://www.sie.life
