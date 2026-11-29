# NOEMA-2026-029 — AquaSignal: WiseGeorgia C11 nitrate-basis conflict and provenance-preserving conversion

- **ID:** NOEMA-2026-029
- **Status:** preliminary
- **Date / last updated:** 2026-11-29
- **Research stream:** NOEMA-2026-006 (AquaSignal)
- **Pillars:** DISCOVERY, RESEARCH, INNOVATION
- **Evidence labels:** FACT / INFERENCE / HYPOTHESIS / UNTESTED IDEA

## Research question

How should AquaSignal handle a public water-quality indicator when its groundwater nitrate chart/threshold and its general unit specification state different reporting bases, while preserving the original measurement and the exact conversion operation?

## Human benefit and priority

- **Beneficiaries:** water-quality analysts, laboratories, monitoring agencies and public-health reviewers.
- **Potential benefit:** reduce silent unit-basis errors and preserve enough provenance for a reviewer to reconstruct any normalization.
- **Urgency:** medium-high for data integrity; no current exposure or contamination estimate is made.
- **Success measure:** source-native basis conflict is represented explicitly as unresolved; conversions preserve the immutable source value/basis, converted value/basis, factor, operation and factor-source identifier.

## Findings and evidence labels

### FACT — WiseGeorgia C11 contains an internal groundwater-basis conflict

The official WiseGeorgia C11 page states:
1. The groundwater chart title and table use **mg NO3/L**.
2. The groundwater threshold paragraph also uses **50 mg NO3/L**.
3. The indicator specification's general “Unit” section says nitrate is expressed as **mg NO3-N/L** for rivers, lakes and groundwater.

These statements are on the same public C11 page and refer to groundwater. The conflict is recorded in `data/noema-006/wisgeorgia-c11-nitrate-basis-conflict-2026-11-29.json`. No one of the statements is silently selected as authoritative.

The same page says groundwater analysis covers 2016–2017, uses 34 of 45 listed monitoring points, and samples twice per year. These are historical, aggregated indicator metadata; they are not a current network inventory or 2026 exposure estimate.

### FACT — WHO publishes a rounded nitrate conversion factor

The WHO consolidated *Guidelines for Drinking-water Quality*, fourth edition incorporating the first, second and third addenda, published 2026-06-17, retains the conversion:
- 1 mg/L as nitrate ion = 0.226 mg/L as nitrate-nitrogen.
- The nitrate/nitrite fact sheet's assessment date is 2016; the 2026 consolidated edition date is not a new nitrate/nitrite reassessment.

The factor is rounded. Preserve source-native values and do not use converted rounded values alone for near-threshold legal classification.

### FACT — Georgian drinking-water law is a separate regime

Government Decree №58/2014 lists, for water within its scope, nitrate at 50 mg/L as NO3- and nitrite at 0.2 mg/L as NO2-. Its scope contains exclusions. The WHO combined nitrate-plus-nitrite ratio must not be silently imported as a Georgian legal pass/fail rule; legal interpretation remains separate.

### SOFTWARE VALIDATION — synthetic unit tests (not a standalone research reproduction)

A deterministic software regression test uses a synthetic groundwater value of 45 mg/L as NO3:
- source measurement remains 45 mg/L, basis NO3;
- converted measurement is 10.170 mg/L, basis NO3-N;
- factor is 0.226;
- operation is multiply;
- factor source ID is WHO-GDWQ-2026-NITRATE-FACTOR-0.226.

The returned immutable conversion result retains both source and converted measurements. The test checks the arithmetic and provenance contract only. Because this run does not commit a separately hashed frozen input/output bundle or an independent-device rerun, this software test is **not** labelled REPRODUCED RESULT under the NOEMA research standard; it is not a Georgian sample result or independent laboratory replication.

### INFERENCE

Because the C11 page contains conflicting source statements, the chart basis cannot be promoted to an authoritative machine-readable data dictionary without confirmation from NEA. A conversion helper can preserve a caller-declared basis, but it cannot determine which contradictory source statement is correct.

### HYPOTHESIS

A provenance object that preserves both source and converted measurements, factor and operation will reduce silent basis loss in downstream analysis and review.

### UNTESTED IDEA

Request an official, versioned C11 data dictionary or written NEA clarification specifying groundwater nitrate basis, threshold basis, method/version and whether the historical chart data were already converted.

## Method

- **Source review:** read the official C11 page sections for groundwater chart/table, threshold paragraph, general unit specification, period and sampling metadata.
- **Code:** `noema_core/water_chemistry.py`.
- **Tests:** `tests/test_aquasignal_nitrate_unit_crosswalk.py`; focused command: `python -m unittest discover -s tests -p test_aquasignal_nitrate_unit_crosswalk.py`.
- **Evidence boundary:** CI confirms regression-test execution; no separate frozen-result digest or independent replication is claimed.
- **Conversion:** Decimal arithmetic using the WHO-published rounded factor 0.226.
- **No raw samples:** no station-level values, coordinates or private records were used.
- **No threshold classification:** no potability, exposure, legal-compliance or operational alert is produced.

## Limitations and safety

- The WHO factor is rounded and is suitable for explicit unit conversion, not increasing measurement precision.
- Source-basis selection remains a caller-supplied assertion; the new conversion result preserves it but does not authenticate it.
- Do not convert or compare the disputed C11 groundwater data until the source conflict is resolved.
- Do not mix groundwater, surface-water ecology and drinking-water compliance regimes.
- The historical 2016–2017 aggregate cannot support a current exposure estimate.
- No personal, household, well-coordinate or sample-level data are included.

## Sources

1. **Primary official source:** WiseGeorgia / Ministry of Environmental Protection and Agriculture of Georgia, C11 — Nutrient concentrations in Georgia's freshwaters. Published June 2020; last updated June 2020; accessed 2026-11-29. https://wis.mepa.gov.ge/Wis/C11?Id=2122
2. **Primary international guidance:** World Health Organization (2026-06-17). *Guidelines for drinking-water quality: fourth edition incorporating the first, second and third addenda — chemical fact sheets*, nitrate and nitrite, printed pp. 466–472; assessment date 2016. https://cdn.who.int/media/docs/default-source/wash-documents/water-safety-and-quality/dwq-guidelines-4/gdwq_4ed_with_third-addenda_chemical-fact-sheets.pdf
3. **Primary Georgian legal source:** Government of Georgia, Decree №58, 2014-01-15, Drinking Water Technical Regulation, Article 1 and Article 2/Table 4. https://www.matsne.gov.ge/ka/document/view/2196792

## Change history

- 2026-11-29: recorded the internal C11 groundwater unit conflict and added a provenance-preserving conversion result.


## Cross-source check — ENI SEIS II East / EEA C11 (2026-11-29)

### FACT — the parallel official presentation states matrix-specific units

The ENI SEIS II East / European Environment Agency page for **C11 — Nutrients in freshwater of Georgia** states in its indicator specification that nitrate is expressed as **mg NO3-N/L for rivers and lakes** and **mg NO3/L for groundwater**. The page says the underlying data were provided by Georgia's National Environmental Agency. It records publication on 20 January 2020 and last modification on 7 February 2020. The groundwater section covers 2016–2017, lists 45 monitoring sites, says data were available for 34 sites, and states a sampling frequency of twice per year.

Source: https://eni-seis.eionet.europa.eu/east/indicators/c11-nutrients-in-freshwater-of-georgia/ (accessed 2026-11-29; indicator specification, methodology and dates sections).

### Evidence boundary

This is a **separate official presentation based on NEA-provided data**, not an independent measurement dataset. It corroborates the matrix-specific unit convention on that EEA/ENI page. It does not establish that the WiseGeorgia page and the EEA page are the same version or that the WiseGeorgia general-unit statement has been corrected. Therefore the WiseGeorgia page-level conflict remains **unresolved** until NEA supplies a versioned data dictionary or written clarification.

### Additional scope ambiguity — not a proven contradiction

The EEA/ENI groundwater narrative says all but one monitoring site had an average above 10 mg NO3/L, and also says western Georgia sites were below 1 mg NO3/L. The page text does not provide the regional site denominators alongside those two statements. Without the underlying chart/table values and regional counts, NOEMA does not infer a numerical contradiction, a regional prevalence estimate or a current exposure level. The 34/45 denominator and twice-yearly sampling statement remain historical metadata for 2016–2017.

### Updated safe action

- Preserve source-native units and page/version identifiers.
- Do not normalize the WiseGeorgia groundwater table from the EEA page alone.
- Request the NEA data dictionary, source-version lineage and regional denominators/raw public table.
- Keep groundwater, surface-water ecological and drinking-water compliance thresholds separate.

