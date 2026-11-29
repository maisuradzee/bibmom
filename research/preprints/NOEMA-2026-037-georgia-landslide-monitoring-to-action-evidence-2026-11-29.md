# NOEMA-007 — Georgia landslide monitoring-to-action evidence crosswalk

- **ID:** NOEMA-2026-037
- **Status:** preliminary
- **Evidence status:** FACT, INFERENCE, HYPOTHESIS, UNTESTED IDEA
- **Date / last updated:** 2026-11-29
- **Scope:** Georgia; landslide monitoring, multi-hazard warning infrastructure and public risk-data access
- **Research stream:** NOEMA-2026-007

## Research question

What do current official Georgian sources actually establish about landslide monitoring assets, telemetry integration, warning dissemination capability, public risk-data access and the last-mile warning-to-action chain? Which counts can be compared, and which claims remain unestablished?

## Human benefit and priority

- **Who benefits:** communities exposed to landslides and floods, local first responders, emergency managers, hydrometeorological services and public researchers.
- **Potential human benefit:** high because timely, trusted warning and feasible protective action can reduce exposure to severe hazards. UNDP describes the FP068 project as aiming to benefit up to 1.7 million people; this is a project target/aim, not an independently measured impact.
- **Urgency:** high, but no event-specific warning or casualty dataset was retrieved in this documentary review.
- **Success measure:** every public claim is tied to a source, unit, definition and period; monitoring assets are never treated as proof of warning delivery, human action or impact reduction.

## Findings

### FACT — National Environmental Agency

The NEA page dated 14 July 2026 reports:
- 278 hydrometeorological stations already installed across Georgia;
- 298 as a target by the end of 2026;
- monitoring systems installed on 28 landslide bodies;
- 22 of those systems integrated into one server platform;
- an ICT system described as supporting operational data collection/analysis and timely dissemination of relevant warnings.

The page describes capability and infrastructure. It does not publish per-event warning issuance, delivery, receipt or protective-action denominators.

### FACT — UNDP FP068 project page

The current UNDP project page reports:
- 150 of 154 planned mixed observation stations in place: 94 meteorological, 43 hydrometeorological and 13 agrometeorological;
- geological monitoring stations at 11 landslide-prone locations;
- MHDRIS developed and deployed at the Emergency Management Service (EMS), with a data-sharing protocol still to be agreed to enable public access;
- the project status as Ongoing and the page end date as January 2028.

The same page describes a potential direct-beneficiary target of up to 1.7 million people (40% of Georgia's population) currently at risk from hydrometeorological hazards. This is an intended reach, not a measured number of people already protected.\n\nThe GCF project catalogue separately lists 3.7 million as the anticipated number of people with increased resilience and an estimated completion date of 12 April 2027. The GCF page body returned HTTP 403 to the browser reader in Run79, so these are search-indexed catalogue metadata only. The 1.7-million UNDP direct-benefit aim and 3.7-million GCF anticipated-resilience figure have different wording/indicator definitions; they are not directly comparable, additive or evidence of a target conflict without the approved indicator framework.

### FACT — peer-reviewed global review

Salam et al. (2026), *Natural Hazards and Earth System Sciences*, reviewed 45 rainfall-induced landslide warning/forecasting systems. The review classified 27 as operational (26 landslide early-warning systems and one forecast-focused system) across 19 countries. It discusses local-system scalability and resource constraints, sensor maintenance costs, data scarcity, limited forecast verification and community-engagement gaps.

These are global literature-review findings; they are not a direct evaluation of Georgia.

### INFERENCE — the key evidence gap

The official pages support claims about monitoring assets, server integration and stated warning-dissemination capability. They do not, in the reviewed material, establish a complete event-level chain from forecast/threshold through warning issuance, delivery, human receipt, feasible protective action and measured impact.

This is a public-evidence gap, not proof that the capabilities or records do not exist inside authorised agencies.

### HYPOTHESIS

A stage-based evidence crosswalk, with explicit units and reporting periods, can prevent inflated claims and identify which aggregate operational records are needed for independent evaluation.

### UNTESTED IDEA

A public-safe, coarse-grained status dashboard could publish only aggregate commissioning, uptime, warning and action indicators after the responsible agencies approve the data-sharing protocol. It must not expose exact slope coordinates, sensor telemetry, vulnerable household locations or personal records.

## Software validation (not a research evidence class)

Synthetic unit tests validate the source crosswalk, unit/period comparability guard and evidence-stage claim gate. They validate implementation behaviour only; they do not reproduce a landslide event or measure warning effectiveness, and are not a REPRODUCED RESULT under `docs/RESEARCH_STANDARD.md`.

## Method

1. Retrieve the NEA's 14 July 2026 public statement and the current UNDP FP068 project page.
2. Retrieve a peer-reviewed 2026 review of rainfall-induced landslide warning systems.
3. Record each number with its own metric, unit, geography, reference period, source and evidence stage.
4. Compare counts only when metric, unit, geographic scope, reference period and definition all match.
5. Distinguish monitoring installed, telemetry integrated, dissemination capability, warning issued, delivery verified, human receipt, protective action and impact evaluation.
6. Implement the crosswalk in `noema_core/georgia_landslide_evidence.py` and validate it with synthetic regression tests.

## Innovation

The prototype is:
- `data/noema-007/georgia-landslide-evidence-2026-11-29.json`
- `data/noema-007/georgia-landslide-evidence-2026-11-29.schema.json`
- `noema_core/georgia_landslide_evidence.py`
- `tests/test_noema007_georgia_landslide_evidence.py`

It provides:
- `validate_georgia_landslide_evidence_record()` — closed source/observation and privacy validation;
- `compare_observations()` — rejects comparisons when metric, unit, scope, period or definition differ or are unknown;
- `assess_claim()` — returns `not_established_by_snapshot` when the required evidence stages are absent, rather than asserting that the underlying capability does not exist.

## Results

- NEA's 28 landslide bodies and UNDP's 11 landslide-prone locations are **not directly comparable**: units, definitions and dates differ.
- NEA's 278 hydrometeorological-only stations and UNDP's 150 mixed observation stations are **not directly comparable**.
- Monitoring assets and server integration are supported by the cited snapshots.
- NEA reports a warning-dissemination capability, but event-specific issuance and delivery are not established by these pages.
- Operational warning, human protective action, public MHDRIS access and impact reduction remain **not established by the reviewed snapshot**.
- Synthetic tests validate the crosswalk logic; they do not reproduce a landslide event or measure warning effectiveness.

## Sources

1. National Environmental Agency of Georgia. “Nino Tandilashvili on the expansion of the hydrometeorological observation network of the National Environmental Agency.” 14 July 2026. https://nea.gov.ge/En/News/2419 . Accessed 2026-11-29. Primary agency source.
2. Green Climate Fund. *FP068: Scaling-up Multi-Hazard Early Warning System and the Use of Climate Information in Georgia*. Project catalogue metadata, accessed 2026-11-29. https://www.greenclimate.fund/portfolio/projects/fp068 . Search-indexed metadata reports estimated completion 12 April 2027 and 3.7 million anticipated people with increased resilience; direct page body returned HTTP 403 to the reader, so no full body review is claimed.\n3. United Nations Development Programme Georgia. “Scaling-up Multi-Hazard Early Warning System and the Use of Climate Information in Georgia.” Undated project page; accessed 2026-11-29. https://www.undp.org/georgia/projects/early-warning-climate-information . Primary implementing-entity source.
4. Salam, et al. (2026). “Review article: rainfall-induced landslide early warning systems through the lens of the early warnings for all framework – advances, gaps, and perspectives.” *Natural Hazards and Earth System Sciences*, 26, 5469–5505. Published 2 November 2026. https://doi.org/10.5194/nhess-26-5469-2026 . Peer-reviewed review.

## Limitations

- No raw sensor telemetry, site-level commissioning or uptime logs, rainfall thresholds, forecast-verification data or event warning timestamps were retrieved.
- No warning delivery receipts, human-receipt measures, protective-action records or independently evaluated impact outcomes were retrieved.
- NEA and UNDP use different station/location/body units and different reporting dates; their counts must not be treated as a time series.
- The UNDP page is undated and is an implementer report, not an independent evaluation.\n- The GCF project-page values were available only as search-indexed metadata in this run; no indicator codebook or signed amendment was inspected.\n- The 1.7-million and 3.7-million figures must not be combined or compared as if they shared a denominator.
- The global review does not establish Georgia-specific performance.
- No exact site coordinates, personal data, community participant records or raw telemetry are stored.
- Independent operational and community-level review is required before any effectiveness or impact claim.

## Conclusion

The current public evidence establishes a meaningful monitoring and ICT foundation, but it does not yet quantify the end-to-end warning-to-action chain. The next research step is to obtain authorised, aggregate commissioning, uptime, event-warning, delivery, receipt and protective-action records, while keeping sensitive site and community data out of the public repository.
