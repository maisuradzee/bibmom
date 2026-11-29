# NOEMA-2026-049 — Global WASH: service inequality and monitoring-to-action gap

- **ID:** NOEMA-2026-049
- **Status:** preliminary
- **Date:** 2026-11-29
- **Research stream:** NOEMA-2026-009 / Global WASH
- **Evidence labels:** FACT / INFERENCE / HYPOTHESIS / UNTESTED IDEA; engineering validation is reported separately

## Research question

Can public country-year WASH indicators reveal where safely managed drinking-water access, water-quality monitoring coverage and operational follow-up diverge, without conflating service access, contamination, health outcomes and administrative reporting counts?

## Human benefit and priority

The potential benefit is high because the WHO reports 2.1 billion people lacked safely managed drinking-water services in 2024 and estimates 505,000 diarrhoeal deaths each year from microbiologically contaminated drinking water. This is a global burden, not a Georgia estimate. A careful monitoring-to-action analysis could help identify where underserved populations are not reached by surveillance or corrective services.

## Discovery and source findings

### FACT — WHO drinking-water fact sheet, 19 November 2026

- 74% of the global population (approximately 6 billion people) used safely managed drinking-water services in 2024.
- 2.1 billion people lacked safely managed services in 2024; 106 million collected untreated surface water. The 106 million is a subset of the 2.1 billion, not an additional group.
- At least 1.7 billion people used a drinking-water source contaminated with faeces in 2022.
- Microbiologically contaminated drinking water is estimated to cause approximately 505,000 diarrhoeal deaths each year.

These are different constructs and reference periods. They must not be summed or presented as one contemporaneous count.

### FACT — WHO/UNICEF JMP 2000–2024 report

The WHO/UNICEF JMP overview reports that 2.2 billion people gained access to safely managed drinking water between 2000 and 2024. It also reports that, since 2015, the number of people without safely managed drinking-water services increased in urban areas and low-income countries. Separately, the UN SDG 6 2026 report reports 961 million people gained access between 2015 and 2024, global coverage rose from 68% to 74%, rural coverage from 50% to 60%, and urban coverage remained at 83%. The 2015-2024 gain is nested within the 2000-2024 gain and is not additive.

### FACT — UN SDG 6 reporting

The 2026 Goal 6 progress page reports that countries reporting SDG indicator 6.3.2 on ambient water quality increased from 72 in 2017 to 124 in 2023, while data gaps persist in poorer regions. This is a country reporting count, not population coverage, monitoring quality, or proof that monitoring findings led to corrective action. The same UN report says around half of monitored water bodies showed good ambient quality, 85% of countries reported insufficient revenue to implement water-management plans, around 70% lacked adequate local/basin funding, and only 20-30% reported high community engagement. These are country-reported management/monitoring indicators, not household exposure estimates.

### FACT — peer-reviewed evidence

Greenwood et al. (Nature Water, 2026) analysed Multiple Indicator Cluster Survey data from 24 low- and middle-income countries collected during 2016–2020. The paper reports protective associations between safely managed drinking-water service use and diarrhoea in children under five; availability when needed and absence of faecal contamination at point of use showed consistent protective associations. This is observational evidence, not a causal intervention trial and not a Georgia estimate.

Greenwood et al. (Science, 2024) used geospatial modelling for 135 low- and middle-income countries in 2020 and estimated that roughly one in three people in those countries used safely managed drinking water. This estimate is not directly comparable with WHO's 74% global 2024 figure because the population, reference year and estimation method differ.

The WHO WASH strategy 2026–2035 states at least 1.4 million preventable deaths each year from unsafe water, sanitation and hygiene combined. This broader WASH estimate is not drinking-water-only and must not be added to the 505,000 estimate.

## Evidence status

- **FACT:** source-reported values and study scopes above; exact references are stored in `data/noema-009/global-wash-evidence.json`.
- **ENGINEERING VALIDATION (not a research result):** JSON Schema validation and cross-indicator non-comparability assertions are deterministic software checks only; no underlying WHO/JMP microdata were re-analysed in this run.
- **INFERENCE:** global monitoring expansion does not, by itself, establish improved service safety or timely remediation. The gap between reporting and action is a valid research question, not a measured global effect size.
- **HYPOTHESIS:** harmonising country-year service, water-quality and response indicators with explicit denominators and uncertainty can identify actionable monitoring-to-service gaps.
- **UNTESTED IDEA:** a public, provenance-preserving WASH evidence dashboard that highlights missing country-year links and corrective-action reporting without producing a composite safety score.

## Methodology

1. Reviewed the WHO drinking-water fact sheet dated 2026-11-19, the WHO/UNICEF JMP report dated 2025-08-26, the UN SDG 6 2026 progress page, the WHO WASH strategy 2026–2035 and two peer-reviewed studies.
2. Extracted only short source-reported aggregate values and methodological scope; no raw microdata or copyrighted tables were copied.
3. Recorded every indicator with its own source, reference period, unit, population scope and denominator definition.
4. Explicitly marked four incompatible or non-additive comparisons: global versus LMIC modelled estimates; service-level versus contamination measures; drinking-water versus combined WASH mortality; and country reporting counts versus population coverage.
5. Did not compute a cross-country composite, causal estimate or Georgia-specific result.
6. Added a closed JSON Schema and tests for source traceability, period separation, scope separation and non-additivity.

## Innovation concept — WASH Monitoring-to-Action Evidence Bridge

The proposed bridge has five independently versioned layers:

1. **Service access:** safely managed/basic/limited service estimates with country, year, rural/urban scope and denominator.
2. **Water quality:** ambient-water and drinking-water contamination indicators, each with matrix, analyte, method, sample frame and reporting limit.
3. **Health outcomes:** attributable estimates or survey outcomes with population, age group, period and uncertainty.
4. **Monitoring capacity:** country reporting status, sampling coverage, laboratory capability and update cadence.
5. **Operational response:** risk assessment, responsible authority, corrective action, closure time and verification.

A metric can be joined only when geography, time period, population, indicator definition and denominator are compatible. Missing data remain missing; no composite “water safety score” is produced until a preregistered and independently reviewed method exists.

## Limitations and risks

- WHO, JMP, UN SDG 6 and peer-reviewed studies use different years, populations and estimation methods.
- Country reporting counts do not measure population coverage or the quality of monitoring.
- Global and LMIC modelled estimates are not directly comparable; neither can be assigned to Georgia.
- The Nature Water study is observational and covers 24 LMICs; transferability to Georgia is untested.
- The Science geospatial estimate is a model for 135 LMICs in 2020, not a replacement for the WHO/JMP 2024 global estimate.
- The WHO 1.4 million figure covers unsafe WASH combined; the 505,000 figure is drinking-water and microbial-contamination specific.
- Missing country-year data may be non-random and can bias rankings or apparent trends.
- No national or subnational Georgia dataset, utility response log or independent field validation was obtained.

## Data needed next

- WHO/UNICEF JMP country-year CSVs and uncertainty/methodology metadata for 6.1.1.
- SDG 6.3.2 country-year water-quality records with matrix, parameter, method and reporting denominator.
- GLAAS country data on regulation, water-safety plans, surveillance and corrective action.
- Comparable operational response data: alert date, responsible actor, corrective action, closure time and independent verification.
- Country-year population and urban/rural disaggregation with documented revisions.

## Next steps

1. Acquire the official machine-readable JMP and SDG 6.3.2 data exports and record their hashes, release dates and reuse terms.
2. Build a country-year coverage matrix before any cross-country analysis.
3. Reproduce selected country estimates from source data and compare against published values.
4. Quantify missingness by income group and urban/rural scope; do not rank countries where coverage is incomplete.
5. Pilot the monitoring-to-action contract only with public or explicitly authorised aggregate data.
6. Seek independent review of indicator compatibility and the proposed response metrics.

## Sources

1. World Health Organization. (2026-11-19). *Drinking-water*. https://www.who.int/news-room/fact-sheets/detail/drinking-water/
2. WHO & UNICEF. (2025-08-26). *Progress on household drinking-water, sanitation and hygiene 2000–2024: Special focus on inequalities*. https://www.who.int/publications/i/item/9789240115149
3. United Nations Statistics Division. (2026). *SDG 6 — Clean water and sanitation*. https://unstats.un.org/sdgs/report/2026/Goal-06
4. World Health Organization. (2026-02-20). *WHO water, sanitation, hygiene and waste strategy 2026–2035*. https://www.who.int/publications/i/item/B09661
5. Greenwood, E. E., et al. (2026-06-02). *Safely managed drinking water service use and child diarrhoea based on evidence from 24 countries*. Nature Water, 4, 764–775. https://doi.org/10.1038/s44221-026-00647-4
6. Greenwood, E. E., et al. (2024-08-15). *Mapping safe drinking water use in low- and middle-income countries*. Science, 385(6710), 784–790. https://doi.org/10.1126/science.adh9578

## Verification status

- Official source pages opened and relevant scope/figures reviewed: PASS.
- Source metadata and indicator separation schema: added; CI pending.
- Underlying country-year dataset reproduction: NOT RUN / data exports not yet acquired.
- Georgia-specific inference and causal claims: NOT MADE.
- Publication status: Preliminary; not Published.


## Run89 supplement — SDG 6.3.2 Georgia portal row

**FACT:** The UN-Water SDG 6.3.2 portal page, accessed 2026-11-29, reports 56% of monitored water bodies with good ambient quality globally in 2023 and 123 countries/areas reporting in the rolling last-five-years window. Its rendered Georgia row is 2023, overall 92, groundwater 92; river and open-water-body cells are blank. The page does not expose numerator, denominator, monitored-site count, sampling frame or a revision identifier.

**FACT:** The WHO/UNICEF JMP API documentation describes free JSON/CSV country-year WASH estimates with country/year/service filters. The UN-Water API documentation describes JSON/XML indicator endpoints and pagination.

**REPRODUCED RESULT:** No live JMP or SDG 6 API payload was retrieved or hashed in Run89. The page values are a metadata-only transcription, not an independent reanalysis of country rows. The web reader timed out and the execution environment could not resolve the external API host.

**INFERENCE:** Georgia's 92% is a direct source-reported ambient-water indicator, not a NOEMA-derived estimate. It is not drinking-water potability, household service access, population exposure or utility compliance. The missing river/open-water cells and undisclosed denominator prevent extrapolation to all Georgian water bodies. The portal's 56%/123 rolling-window snapshot is kept separate from the UN SDG 6 report's approximate 'around half'/124 fixed 2017-2023 values.

**Next:** obtain exact country-year API response bytes, parameters, pagination, source revision, numerator/denominator, component values and licence terms; compare with NEA only after water-matrix, station, period, threshold and denominator alignment. Study remains Preliminary.


Run89 component extraction note: the portal's World 2023 row also lists rivers 49.7, open water bodies 52.2 and groundwater 79.9. The same page reports that its 123-country/area reporting set covers 80% of world population, 88% of world economy and 81% of world land area. These are reporting coverage measures, not drinking-water service outcomes. The Georgia groundwater 92 and World groundwater 79.9 values are retained as descriptive-only because their denominators and monitored-site frames are not exposed in the rendered table.


### FACT — official 6.3.2 classification rule

UNEP identifies five Level 1 core parameter groups: oxygen, salinity, nitrogen, phosphorus and acidification. UN-Water states that an individual water body is classified as good when at least 80% of its monitoring values meet the applicable target values. The overall indicator is then the proportion of assessed water bodies classified good. Therefore Georgia's 92% portal row must not be described as 92% of water samples passing or 92% of households receiving safe drinking water. Level 2 may include additional national parameters and alternative monitoring approaches, so parameter coverage must be checked before country-to-country comparisons.
