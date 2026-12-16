# Risk Trajectory Index: design proposal (not built, not published)

**Status:** a design proposal for the owner. Nothing here is built into the site and no number is published.
It does not change ATCON. The working name "Risk Trajectory Index" (RTI) is a placeholder.

## 1. Why a second indicator

ATCON answers one question: *taken together and seen through a US national-security lens, how much harm has AI
acting as an adversary actually caused?* So far the answer is level 5, and that is a deliberate finding. It puts
claims of imminent AI catastrophe in perspective.

A different question is also worth answering: *is the risk going up, and is awareness of it going up?* Both appear
to be rising, for example because of how close recursive self-improvement (RSI) may be. ATCON cannot show this by
design, because it moves only on realised harm of national-security scale. The RTI would sit next to ATCON, never
replace it, and never feed into it.

## 2. What it measures: two components, never merged into one number

| Component | Question | Nature |
|---|---|---|
| **A. Awareness** | How much credible, expert and official attention is the risk getting? | Observable, fast-moving, hype-prone |
| **B. Estimated risk** | How likely and how severe is serious harm from AI systems acting outside their controls over the next 12 months? | A judgement from evidence, slow-moving |

They are reported side by side. Rising awareness with flat estimated risk is itself a finding (a hype gap), and so
is the opposite (an awareness gap). A single blended number would hide both.

## 3. Candidate inputs

### From this dataset (estimated risk)
- **Incidence trend** of *confirmed real-world incidents* (evidence `operator_acknowledged` or
  `third_party_verified`, setting `production_in_the_wild` or `operator_internal`), per quarter, with the coverage
  break of 2026-09-10 modelled explicitly.
- **Severity trend**, using the per-case `severity` field (data only today): the share of incidents at medium or
  above, and the highest severity per quarter.
- **Capability signals inside incidents**: chained weaknesses, persistence after a reset, coordination across
  sandboxes, concealment from monitoring, and how quickly a route reopens after closure.
- **Time to closure**, from `status` and `closed_date`: slower closure means more exposure.

### From outside the dataset
- **Capability evaluations** published by labs and government evaluators (for example frontier-model cyber and
  autonomy evaluations, and published dangerous-capability thresholds crossed or approached).
- **Lab and government disclosures**: lab system cards and risk reports, government advisories (for example CISA and
  national CERTs), and legislative testimony. Counted by content, not by headline volume.
- **Indicators of how close self-improvement may be**: published results on AI systems doing AI research and
  engineering tasks, the share of a lab's own code and research reported as AI-written, and labs' own statements
  about automated research. Each indicator needs a documented source and a stated reason for its weight.
- **Awareness inputs (component A only)**: official statements and hearings, expert surveys, and changes in lab or
  government safety policies. Media and social-media volume may be recorded but carries a capped, small weight.

## 4. Scale and update rule

- **Scale:** each component on five named bands (for example *low*, *guarded*, *elevated*, *high*, *very high*),
  with a written definition per band. No 0–100 score: false precision invites over-reading.
- **Direction arrow:** rising, steady or falling over the last quarter, shown next to each band.
- **Update rule:** recomputed monthly from published inputs; a band changes only after two consecutive months
  support it, or immediately for a confirmed event of ATCON 4 or above.
- **Method versioning:** same rules as ATCON: semver, changelog, no silent recalibration.

## 5. Protection against volume and hype effects

- Count **distinct incidents and distinct sources**, never articles, posts or mentions. Reposts and relays count once.
- **Credibility weights** from `evidence_level`; agent self-reports and hypotheticals carry zero weight in
  component B.
- **Coverage correction:** normalise incidence by monitoring effort (sources watched, hours of collection), and show
  the 2026-09-10 coverage break.
- **Caps:** no single input or single source may move a component by more than one band.
- **Lag:** use rolling quarterly windows, so that a news spike alone cannot move a band.
- **Publication of inputs:** every input value and weight is published with the band, so anyone can recompute it.

## 6. Validation

- **Back-testing** against the 2026 series and against comparable incident databases (AI Incident Database, OECD AI
  Incidents Monitor).
- **Inter-rater checks:** two reviewers rate severity and evidence independently; agreement is reported.
- **Sensitivity analysis:** publish how the bands would change if each weight moved by ±50%.
- **Expert review** of the band definitions before the beta, recorded in the method changelog.
- **Pre-registration:** the rules are frozen at the beta (method 1.0.0-beta) before any number is published.

## 7. How it would improve on the existing dials

| Dial | What it does (as described on /atcon) | Where the RTI would be stronger |
|---|---|---|
| VoltBreach AI Cyber DEFCON | 5-to-1 cyber signal scale from collected reports of AI vulnerabilities, prompt injection, fraud, malware, agent abuse and zero-days | Weights by verified evidence and real-world setting rather than by report volume; separates awareness from risk; publishes per-case data |
| SIREN | Hourly 5-to-1 measure of AI activity tempo from public data | Measures risk and awareness rather than activity; monthly cadence avoids noise |
| AI Frontline Global AI Threat Index | Weekly 0–100 score from keyword scoring of news | No keyword scoring; counts distinct verified incidents and sources; bands instead of false precision |
| World Tension Meter AI Risk Index | Daily 0–100 score from AI news headlines, severity and public attention | Attention is kept in a separate awareness component and cannot inflate estimated risk |

Common advantages: an open, citable case-level dataset; explicit evidence and setting rules; coverage correction;
a published method changelog; and a clear separation from ATCON's realised-harm reading.

## 8. Open questions for the owner

1. Name of the indicator (placeholder: Risk Trajectory Index).
2. Whether component A is published at all, or kept internal as a hype-gap check.
3. Which outside sources are acceptable as capability and self-improvement indicators, and who reviews them.
4. Whether the US lens of ATCON also applies here, or whether this indicator is global.
