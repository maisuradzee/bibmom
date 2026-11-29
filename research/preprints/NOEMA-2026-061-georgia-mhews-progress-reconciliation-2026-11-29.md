# NOEMA-2026-061 — Georgia MHEWS station and community progress: source reconciliation

- **ID:** NOEMA-2026-061
- **Date:** 2026-11-29
- **Status:** preliminary
- **Research stream:** NOEMA-2026-007
- **Evidence labels:** FACT / REPRODUCED RESULT / INFERENCE / HYPOTHESIS / UNTESTED IDEA

## Research question

Do official UNDP progress pages provide a temporally and definitionally comparable account of Georgia's hydrometeorological station installation and community-based risk-management progress, and what can safely be inferred about current operational readiness?

## Human benefit and urgency

UNDP describes up to 1.7 million people (40% of Georgia's population) as intended direct beneficiaries of the national climate-risk programme. That is a projected reach statement, not a measured count of people already reached or protected. The programme's monitoring and community-readiness evidence affects whether flood, landslide, drought and other hazard information can be converted into timely protective action.

## Method

Reviewed four official UNDP Georgia pages on 2026-11-29 and preserved each page's own publication date or explicit undated status:

1. *No Longer Afraid of Rain*, dated 2025-11-04, lines 155–166.
2. *Reducing the risk of climate-driven disasters in Georgia*, undated project page, lines 54–70.
3. *Scaling-up Multi-Hazard Early Warning System and the Use of Climate Information in Georgia*, undated project page, lines 35–38 and 54–65.
4. *Georgia Scales Up Climate Resilience in 100 Communities*, dated 2026-05-11, lines 38–50.

Transcribed only source-reported counts and wording. Recomputed the station category sums and each source-specific share of the common planned total (154) with `scripts/reproduce_noema007_mhews_progress.py --check`. No station identifiers, exact coordinates, community names, private risk scores or individual data were collected.

## Findings

### FACT

- The dated 2025-11-04 story reports **143 of 154** planned monitoring stations installed, described as **130 hydrometeorological + 13 agrometeorological**.
- The undated project page accessed on 2026-11-29 reports **150 of 154** stations “in place”, split into **94 meteorological + 43 hydrometeorological + 13 agrometeorological**.
- The undated page reports 100 vulnerable communities identified, planning carried out in 45 Western communities, and non-structural measures ongoing in 15 of those communities.
- The dated 2026-05-11 press release states a prospective target of 50 Western communities with completed plans and started measures by the end of May 2026; it schedules similar work in 50 Eastern communities for completion by the end of 2027.
- The MHEWS project page describes up to 1.7 million people (40% of the population) as intended direct beneficiaries. It does not report a verified outcome count.

### REPRODUCED RESULT

The stored script reproduces the arithmetic from the source snapshots:

- 130 + 13 = 143; 143 / 154 = **92.857143%**.
- 94 + 43 + 13 = 150; 150 / 154 = **97.402597%**.
- The source-reported count difference is 7.

These percentages describe only the ratio of source-reported installed/in-place counts to the planned station count. They are not commissioning, uptime, telemetry, data-quality, forecast-skill or warning-effectiveness rates.

### INFERENCE

- The 7-station difference cannot be treated as a verified installation increase: the dated story and undated project page use different category taxonomies, and the latter exposes no page-level update date or station inventory.
- The 50-Western-community figure in the May 2026 press release is a prospective target. No dated post-2026-05-31 completion evidence was located in this review.
- A station being installed or “in place” does not prove that it is commissioned, transmitting, quality-controlled or used by a validated forecast workflow.

### HYPOTHESIS

A versioned station registry, with stable station identifiers and explicit states for installation, commissioning, uptime, telemetry freshness and quality control, would materially improve independent MHEWS readiness assessment.

### UNTESTED IDEA

A privacy-preserving public readiness dashboard could expose aggregate station and community milestone states without publishing vulnerable-site coordinates or nonpublic operational details.

## Engineering contribution

Added a closed JSON evidence snapshot and schema, plus a deterministic arithmetic reproducer and six tests. The model keeps station snapshots separate by source, preserves the undated status of project pages, and blocks a “current operational readiness” value when commissioning, uptime, telemetry and forecast-skill evidence is absent.

The same record distinguishes a prospective community target from verified completion and projected programme beneficiaries from realized reach.

## Limitations

- All four sources are UNDP/project reporting, not independent external audits.
- The two station taxonomies are not harmonized; station-level IDs, definitions and revision history are unavailable.
- The undated project pages cannot be ordered precisely by publication time.
- No post-deadline proof of the May 2026 Western-community target was found; absence of a located document is not proof that the target was missed.
- No station-by-station commissioning, uptime, telemetry, data-quality or forecast-skill records were obtained.
- No event-level warning delivery, human receipt, comprehension, protective-action or outcome denominators were obtained.
- The projected 1.7 million beneficiary figure is not a measured impact result.

## Sources

1. United Nations Development Programme, Georgia. (2025-11-04). *No Longer Afraid of Rain*. https://www.undp.org/georgia/stories/flood-protection
2. United Nations Development Programme, Georgia. (undated; accessed 2026-11-29). *Reducing the risk of climate-driven disasters in Georgia*. https://www.undp.org/georgia/projects/climate-change-disasters
3. United Nations Development Programme, Georgia. (undated; accessed 2026-11-29). *Scaling-up Multi-Hazard Early Warning System and the Use of Climate Information in Georgia*. https://www.undp.org/georgia/projects/early-warning-climate-information
4. United Nations Development Programme, Georgia. (2026-05-11). *Georgia Scales Up Climate Resilience in 100 Communities*. https://www.undp.org/georgia/press-releases/climate-resilience

## Publication decision

Preliminary only. The evidence is sufficient for a source-reconciliation note and deterministic arithmetic reproduction, but not for a current operational-readiness score, a verified station installation trend, a community completion claim or an impact estimate. Independent external review has not been performed.
