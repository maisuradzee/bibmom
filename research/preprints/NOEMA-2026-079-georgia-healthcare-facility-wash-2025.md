# NOEMA-2026-079 — Georgia health-care-facility WASH estimates (JMP 2025)

**Status:** Preliminary  
**Date:** 2026-11-30  
**Portfolio:** NOEMA-2026-095 (global WASH inequality and monitoring-to-action)  
**Raw country workbook:** Not retrieved

## Abstract

The WHO/UNICEF Joint Monitoring Programme's 2026 report publishes 2025 reference-year estimates for water, sanitation, hygiene, environmental cleaning and health-care waste management in Georgia's health-care facilities. The national estimates are 85%, 23%, 80%, 42% and 44% respectively. Rural estimates are 59%, 3%, 50%, 6% and 6%, compared with urban estimates of 96%, 18%, 91%, 51% and 57%.

The largest published rural–urban basic-service gaps are 51 percentage points for waste management, 45 for environmental cleaning and 41 for hygiene. These are modelled service estimates, not a facility census, patient-outcome dataset or proof of causal infection risk. The Georgia country workbook, underlying national sources, denominators and unrounded values remain uninspected.

## Research question

What do the latest WHO/UNICEF JMP estimates indicate about basic WASH service gaps in Georgian health-care facilities, especially rural facilities, and what additional evidence is needed before the estimates can guide local investment or infection-prevention decisions?

## Discovery

### Global source-coverage metadata (2025)

| Service | Countries with estimates | SDG regions with regional estimates | Global population represented by source data |
|---|---:|---:|---:|
| Water | 84 | 3 | 52% |
| Sanitation | 70 | 3 | 48% |
| Hygiene | 67 | 3 | 46% |
| Environmental cleaning | 54 | 2 | 40% of global population (JMP 2026 report, Table 1, p.4) |
| Health-care waste management | 79 | 4 | 52% |

JMP states that regional/global estimates are produced when available country data represent at least 30% of the relevant regional/global population. This threshold is an estimate-production rule, not a guarantee of full representativeness or low uncertainty. The two SDG regions in the environmental-cleaning metadata are regions with regional estimates meeting that threshold; they are not the count of regions with any country-level data. The full JMP 2026 report, Table 1 p.4, states that environmental-cleaning estimates cover 54 countries representing 40% of the world's population. This is source-data population coverage, not a service-coverage estimate. Table 1's regional rows show country-level estimates in seven of eight SDG regions; only Australia and New Zealand has zero country estimates.

**Source correction (2026-11-30, verified against the full report PDF):** the earlier withdrawal of “54/40%” was too cautious because it relied only on the UNICEF topic page, which omits the population-coverage field. JMP 2026 Table 1, p.4 explicitly reports that environmental-cleaning estimates are available for 54 countries representing 40% of the world's population. Here 40% means population represented by source data, not the share of facilities receiving environmental-cleaning service. The separate 40% global basic-sanitation service estimate is a different metric. The two-SDG-region count refers to regional estimates; Table 1 shows country-level data in seven of eight regions.

The 2026 JMP report provides a Georgia row for all five health-care-facility service ladders in Annex 3. The 2025 global estimates are 85% basic water, 40% basic sanitation, 72% basic hygiene, 59% basic environmental cleaning and 71% basic health-care waste management. Source-data coverage differs by service: water 84 countries, three SDG regions and 52% of the global population; sanitation 70, three and 48%; hygiene 67, three and 46%; environmental cleaning 54 countries and two SDG regions with regional estimates, representing 40% of the global population according to the full report PDF; Table 1's regional rows show country-level estimates in seven of eight regions. The two-region count and seven-region country-data count are different measures. Waste management is 79, four and 52%. These population percentages describe the population represented by source data, not the share of facilities receiving a service. Service-specific denominators must remain separate.

### Georgia — 2025 reference-year estimates

All values are percentages of health-care facilities, not percentages of people or households.

| Service | Total basic | Urban basic | Rural basic | Urban–rural gap |
|---|---:|---:|---:|---:|
| Water | 85 | 96 | 59 | 37 pp |
| Sanitation | 23 | 18 | 3 | 15 pp |
| Hygiene | 80 | 91 | 50 | 41 pp |
| Environmental cleaning | 42 | 51 | 6 | 45 pp |
| Waste management | 44 | 57 | 6 | 51 pp |

## Definitions that materially change interpretation

- **Water:** an improved source must be available on the premises for general facility purposes. The global indicator does not cover medical uses such as dialysis.
- **Sanitation:** “basic” is a strict composite. Toilets must be improved and usable, with staff-dedicated facilities, sex separation and menstrual-hygiene facilities, and accessibility for people with limited mobility. Therefore, 23% basic sanitation does **not** mean that only 23% of facilities have toilets.
- **Hygiene:** functional hand-hygiene facilities must be available at points of care and water with soap must be available at toilets.
- **Environmental cleaning:** cleaning protocols must exist and all staff with cleaning responsibilities must have been trained. A “no service” classification is not proof that no cleaning ever occurs.
- **Waste management:** the basic level requires safe segregation and safe treatment/disposal of sharps and infectious waste; the presence of bins alone is insufficient.

## Method

1. Transcribed only the Georgia 2025 basic-service percentages for Total, Urban and Rural from the report's Annex 3 tables: water p.65, sanitation p.75, hygiene p.83, environmental cleaning p.89 and waste management p.97.
2. Preserved the published whole-number values without normalizing or replacing rounded estimates.
3. Calculated each urban–rural gap as `urban basic percentage − rural basic percentage`.
4. Checked the five subtractions in automated tests and stored the values in a closed JSON Schema record.
5. Read the 2025 JMP methodology: the programme combines available sources using linear regression and can project up to four years beyond the latest observation, or up to six years when multiple observations support trend analysis.
6. Located the official Georgia Healthcare Country file download link. The workbook could not be retrieved in this run, so the Data Summary, source years, sample sizes, raw observations, model inputs and country-specific consultation feedback remain unverified.

The report's annex also lists population context of 3,807 thousand and 61% urban. Those are population descriptors, **not** the denominator for the facility-service percentages.

## Evidence classification

- **FACT:** The WHO/UNICEF JMP 2026 report publishes the Georgia 2025 estimates recorded above.
- **REPRODUCED RESULT:** The five urban–rural gaps reproduce from the rounded published values: 37, 15, 41, 45 and 51 percentage points.
- **INFERENCE:** Rural sanitation, environmental cleaning and waste management are priority domains for source-level validation and targeted facility assessment. This is a prioritization inference, not an allocation formula.
- **HYPOTHESIS:** Rural service gaps may increase infection-prevention, dignity and continuity-of-care risks. This has not been tested against Georgian patient outcomes.
- **UNTESTED IDEA:** A privacy-preserving facility evidence register could connect service-specific observations, source hashes, coarse geography, corrective actions and verified closure evidence.

## Peer-reviewed context

Watson et al. (2019) systematically reviewed WASH interventions and healthcare-associated infections in low- and middle-income countries. Only three studies met the systematic-review criteria; all concerned hygiene interventions and were assessed at medium-to-high risk of bias. The review therefore supports the importance of the topic while also showing that direct causal evidence for water and sanitation interventions was sparse. It does not establish a Georgia-specific effect.

## Innovation prototype — NOEMA WASH Facility Evidence Contract v0.1

Added a JSON Schema for future authorized facility-level observations. It requires:
- a pseudonymous HMAC facility reference rather than a facility name or raw identifier;
- coarse region/municipality and urban/rural classification, not exact coordinates;
- one service domain and one indicator per observation;
- numerator, denominator, measurement date and a reproducible percentage;
- source URI, source SHA-256, methodology version and rights status for observed records;
- reviewer role and review status;
- explicit prohibitions on patient-level data, direct identifiers, facility names and exact coordinates.

The schema was tested only with an in-memory synthetic example and negative privacy cases. No real facility records were created, uploaded or processed. It is a prototype contract, not a deployed system or an assessment of any named facility.

## Limitations and safety

1. The 2025 reference year is not proof of 2025 data collection; source years must be read from the country workbook.
2. WHO/UNICEF state that JMP estimates are not necessarily the official statistics of the country.
3. The country workbook was not retrieved. No source inventory, denominator count, missingness analysis, confidence interval, unrounded estimate or model diagnostic is available.
4. The annex's 3.807 million population and 61% urban share are not a facility denominator.
5. The service ladders have different definitions and cannot be collapsed into a single “WASH score” without a separately justified model.
6. The global data-coverage population differs by service, so global comparisons are descriptive and incomplete.
7. No Georgian healthcare-associated infection, patient safety, mortality or clinical outcome data were joined to these estimates.
8. The peer-reviewed intervention evidence remains limited and does not support a causal Georgia-specific claim.
9. The report is licensed CC BY-NC-SA 3.0 IGO. This note stores only a compact factual summary and original arithmetic; no report PDF, figure, image, full table or country workbook is copied. Commercial reuse rights are not assessed.

## Next steps

1. Retrieve the official Georgia Healthcare Country file through an authorized route; record file size, SHA-256, workbook version and licence before inspection.
2. Inspect the Data Summary and all five source-data tabs; map every estimate to source, observation year, facility denominator, missingness and definition.
3. Verify whether the country file records a Georgia-specific consultation response and any national corrections.
4. Obtain compatible national HMIS, HHFA/SARA, facility registry and infection-prevention outcome data with approved reuse terms.
5. Only after source validation, design a rural facility-level assessment and corrective-action pilot; do not publish named-facility rankings or patient data.

## Sources

1. WHO/UNICEF JMP (2026), *Progress on water, sanitation, hygiene, environmental cleaning and waste management in health care facilities 2015–2025*, Annex 3 pp.65, 75, 83, 89 and 97; global estimates pp.3–4. [Report PDF](https://cdn.who.int/media/docs/default-source/wash-documents/jmp/jmp-2026-wash-hcf-launch-version.pdf?download=true&sfvrsn=ac3fe34d_3). Licence: CC BY-NC-SA 3.0 IGO.
2. WHO/UNICEF JMP (2025), *Methodology for global monitoring of WASH in health care facilities*, Annex 1 pp.31–35. [Methodology](https://washdata.org/report/jmp-2025-methodology-wash-hcf).
3. Watson J, D’Mello-Guyett L, Flynn E, et al. (2019). *Interventions to improve water supply and quality, sanitation and handwashing facilities in healthcare facilities, and their effect on healthcare-associated infections in low-income and middle-income countries: a systematic review and supplementary scoping review.* BMJ Global Health 4(4):e001632. [DOI](https://doi.org/10.1136/bmjgh-2019-001632).
4. [JMP downloads index](https://washdata.org/data/downloads) and [Georgia Healthcare Country file endpoint](https://washdata.org/data/country/GEO/healthcare/download). The workbook was not retrieved.
5. UNICEF Data, [WASH in health care facilities](https://data.unicef.org/topic/water-and-sanitation/wash-in-health-care-facilities/), accessed 2026-11-30; service-specific country, SDG-region and represented-population coverage; estimate-availability threshold. The page content carries a general CC BY-NC 3.0 IGO notice; the linked country dataset has its own CC BY 3.0 IGO notice.
