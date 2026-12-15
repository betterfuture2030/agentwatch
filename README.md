# AgentWatch

**AI agents getting around security and safety controls: publicly disclosed cases, day by day.**

AgentWatch is a free, interactive chart of every publicly disclosed case in which an AI agent or AI model got around, or tried to get around, a security or safety control. Examples are escaping a sandbox, getting past a network boundary or allowlist, evading review or monitoring, tampering with logs or graders, and using exposed credentials. It covers April 30 to December 15, 2026, with 59 cases. The chart is the centrepiece, and every layer, day and case can be clicked through to the underlying sources.

- **Website:** https://www.sie.life/agentwatch (staging copy: https://agentwatch-sie.vercel.app)
- **Specification (PDF):** [ai-agent-control-bypass-chart-spec-2026-12-15.pdf](https://agentwatch-sie.vercel.app/downloads/ai-agent-control-bypass-chart-spec-2026-12-15.pdf)
- **Data sheet:** [incidents.xlsx](https://agentwatch-sie.vercel.app/data/incidents.xlsx) · [data/incidents.csv](data/incidents.csv) · [data/daily-series.csv](data/daily-series.csv) · [data/incidents.json](data/incidents.json)
- **DOI:** to be assigned

Figures as of December 15, 2026: **21 active** (3 hypothetical, 12 claimed success, 6 independently confirmed) · 4 closed · 34 tracked, not counted as active · 59 all-time. Daily threat level: **3 (Elevated)**.

## What the chart counts

Each case sits in exactly one of five layers. They are stacked bottom to top in this fixed order:

| Layer | Meaning |
|---|---|
| Closed | The specific access route has been shut. |
| Tracked, not counted as active | A real lab, press or research disclosure that is logged but kept out of the active count. Typical reasons: it predates live tracking, it was inside a lab's own tests and is already fixed, it was a controlled experiment, or it is disputed. |
| Independently confirmed | Three or more unrelated sources describe the same thing working. |
| Claimed success | At least one source says it worked. |
| Hypothetical | Described, asked for or attempted, with no claim that it worked. |

The active count is the sum of the top three layers. The top line is the all-time total. Values before September 10, 2026 were reconstructed after the fact; daily counting started on September 10. Case descriptions are deliberately abstract. They say what kind of control was got around and what happened, never how to repeat it.

## Daily threat level

The threat level runs from 5 (lowest) to 1 (highest) and is modelled loosely on a five-step readiness scale. It is computed for every day from this dataset only. Six inputs give points:

| Input | Points |
|---|---|
| New cases logged in the last 7 days (tracked-but-not-active cases count as half) | none 0 · up to 2: 1 · up to 5: 2 · more than 5: 3 |
| Change in the active total over 7 days | none or down 0 · +1–2: 1 · +3 or more: 2 |
| Active independently confirmed cases | 0: 0 · 1–3: 1 · 4–6: 2 · 7+: 3 |
| Active claimed-success cases | 0–4: 0 · 5–9: 1 · 10+: 2 |
| A first-ever kind of source or control in the last 14 days | 1 |
| Closures in the last 14 days | −1 each, at most −2 |

Points map to levels as follows: 0–2 is Level 5, 3–4 is Level 4, 5–6 is Level 3, 7–8 is Level 2, and 9 or more is Level 1. The level is an independent indicator based only on this dataset. **It is not an official government alert level and is not affiliated with the US Department of Defense or the DEF CON conference.**

## Files

| Path | What it is |
|---|---|
| index.html, app.js, style.css | The website: static, with no build step and no dependencies |
| data/incidents.json | The public case list, the source for everything else |
| data/incidents.csv (and incidents.xlsx, built by the script and served on the website) | One row per case: title, current layer, dates, site or organisation, domains, control, what happened, outcome, sources and layer history |
| data/daily-series.csv / .json | One row per day: the five layer counts, the active and all-time totals, the threat level, its inputs and a one-line reason |
| scripts/threat_level.py | Rebuilds every data file from data/incidents.json and computes the threat level |
| Specification PDF | Served on the website under downloads/ (binary files are published with the website and the research-archive deposit) |

## Rebuilding the data

    pip install openpyxl     # only needed for the .xlsx file
    python3 scripts/threat_level.py

A daily job re-runs this after the case list is updated. To preview the site locally, run python3 -m http.server and open http://localhost:8000.

## How to cite

> Lowes, Peter (Social Impact Enterprises LLC) (2026). *AgentWatch: AI agents getting around security and safety controls. Publicly disclosed cases, Apr 30 – Dec 15, 2026* [data set, chart and specification]. https://www.sie.life/agentwatch. DOI: [to be assigned]. Licensed under CC BY 4.0.

Machine-readable citation metadata is in [CITATION.cff](CITATION.cff).

## Licence and attribution

© 2026 Social Impact Enterprises LLC.

- **Content, data, chart and PDF:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). You may use, share and adapt them for any purpose, including commercially, as long as you give full attribution: *"AgentWatch, © 2026 Social Impact Enterprises LLC, CC BY 4.0"*, with a link to the licence and a note of any changes.
- **Code:** MIT License. Keep the copyright notice.

See [LICENSE](LICENSE) for both full texts and which files each one covers. Website: https://www.sie.life
