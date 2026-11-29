# NOEMA-2026-055 — Georgia SDG 6: water services, wastewater and transboundary cooperation

- **ID:** NOEMA-2026-055
- **Parent stream:** NOEMA-2026-009 / Global WASH
- **Status:** preliminary
- **Snapshot date:** 2026-11-29
- **Evidence labels:** FACT / INFERENCE / HYPOTHESIS / UNTESTED IDEA

## Research question

What does Georgia's public SDG 6 profile show about safely managed drinking-water services, sanitation, domestic wastewater treatment, ambient water quality and transboundary water cooperation, and what additional evidence is needed before these indicators can guide local action?

## Human relevance and priority

Safe drinking water, safely managed sanitation and wastewater treatment affect health and environmental quality. The official country profile signals several distinct policy dimensions that deserve follow-up. The potential human benefit of better service and wastewater management is high, but this snapshot does not identify which communities, utilities or water bodies are underserved. It therefore supports a research priority, not a local risk ranking.

## FACT — official SDG 6 country page (accessed 2026-11-29)

The UN-Water SDG 6 Data Portal's Georgia page displays:

| Indicator | Value | Reference period | Denominator / unit |
|---|---:|---|---|
| 6.1.1 Safely managed drinking-water services | 71% | 2024 | Total population |
| 6.2.1a Safely managed sanitation services | 63% | 2024 | Total population |
| 6.3.1 Domestic wastewater safely treated | 50% | 2024 | Generated domestic wastewater flow |
| 6.3.2 Monitored water bodies with good ambient quality | 92% | 2023 | Assessed monitored water bodies |
| 6.5.2 Transboundary basin area with an operational cooperation arrangement | 0% | 2023 | Transboundary basin area within Georgia |

The page does not expose the exact numerators, denominators, basin-area rows, uncertainty intervals or a versioned raw data export. The industrial-wastewater component is shown as unavailable on the Georgia summary page. It also reports a 68% / 4.1% / 28% generated domestic-wastewater flow mix for sewers / septic tanks / other facilities; the source-specific treatment chart values were not extracted.

## FACT — domestic wastewater generation mix (2024)

The same Georgia country page states that generated domestic wastewater flow is sourced 68% from sewers, 4.1% from septic tanks and 28% from other sanitation facilities. These are shares of **generated domestic wastewater flow**, not shares of households or population. The displayed components sum to 100.1%, consistent with rounded source values; the snapshot preserves them and does not renormalise. The page separately presents a chart for delivery-to-treatment and safely-treated flow by facility source, but those chart values were not extracted in this run.

This mix identifies where a future flow-based treatment analysis should request facility-specific generated, delivered and safely-treated volumes. It does not establish that 68% of sewer-generated flow is treated, nor that the 28% “other” category is untreated.

## FACT — definitions are different

- **6.1.1:** an improved drinking-water source located on premises, available when needed and free from faecal and priority chemical contamination.
- **6.2.1a:** an improved sanitation facility not shared with other households, with excreta safely disposed in situ or removed and treated off-site.
- **6.3.1:** safely treated domestic wastewater flow divided by domestic wastewater generated. WHO's methodology estimates generated, collected, delivered-to-treatment and safely treated flows; it is not a count of household toilets or a water-body sample pass rate.
- **6.3.2:** share of assessed water bodies classified as having good ambient quality under national targets. The indicator applies the 80% measurement-compliance rule to each water body before computing the share of water bodies classified good.
- **6.5.2:** share of transboundary river, lake and aquifer basin area covered by an operational arrangement. UN-Water requires a joint body, at least annual formal communication, joint/coordinated management plans or objectives, and at least annual data exchange.

## Interpretation: what the snapshot does and does not say

The 71%, 63%, 50%, 92% and 0% figures are **not directly comparable**. They use different units, populations, denominators and reference periods. They must not be subtracted, averaged, summed or converted into a composite water-safety score.

In particular:

- 71% safely managed drinking-water service coverage is not a direct laboratory contamination rate. The remaining population is not thereby proven to have unsafe water.
- 63% safely managed sanitation is not the same as sewer connection; it includes qualifying on-site management pathways.
- 50% is the domestic wastewater component shown by the portal; no industrial percentage is displayed.
- 92% concerns assessed monitored ambient-water bodies, not household taps, bottled water, utility compliance or human exposure.
- 0% for 6.5.2 does not prove that no bilateral agreement or contact exists. It means the portal reports no transboundary basin area covered by an arrangement meeting all four operational criteria in this snapshot.

## Evidence status

- **FACT:** the five source-reported values and their reference periods appear on the official country page; definitions are supported by WHO/UNICEF JMP, WHO and UN-Water methodology pages.
- **REPRODUCED RESULT:** none. This run transcribed the displayed headline values and validated a frozen metadata record; it did not download or reanalyse the underlying JMP/UN-Water data.
- **INFERENCE:** the indicators describe separate layers of the water system. A high ambient-water classification can coexist with lower household service or wastewater-treatment coverage without contradiction.
- **HYPOTHESIS:** linking subnational service coverage, wastewater flows, monitored water-body status and basin-cooperation evidence with explicit denominators can identify where investment or corrective action may have the greatest benefit.
- **UNTESTED IDEA:** a public WASH evidence bridge that displays the five layers separately, highlights missing denominators and links each value to its official source without generating a composite safety score.

## Methodology

1. Opened the official UN-Water SDG 6 Georgia country page on 2026-11-29 and transcribed only the five displayed headline values and reference years.
2. Reviewed official UNICEF/JMP definitions for safely managed drinking-water and sanitation services.
3. Reviewed WHO/UN-Water indicator 6.3.1 methodology and UN-Water's operational criteria for indicator 6.5.2.
4. Stored each indicator with its own unit, population/scope, denominator definition, reference period and source.
5. Added explicit NOT_COMPARABLE decisions for unlike indicators.
6. Added a closed JSON Schema and deterministic tests. These validate the transcription contract; they do not independently reproduce the underlying statistical estimates.
7. Did not download microdata, infer missing denominators, calculate a composite, rank municipalities or make causal claims.

## Innovation concept — Georgia WASH Evidence Bridge

The proposed evidence bridge has five independent layers:

1. Household drinking-water service coverage (6.1.1).
2. Safely managed sanitation (6.2.1a).
3. Domestic wastewater treatment flows (6.3.1).
4. Ambient-water body status (6.3.2).
5. Transboundary basin cooperation (6.5.2).

A join should be allowed only after the geography, reference period, water matrix, unit, denominator, source revision and uncertainty metadata are aligned. For operational use, the bridge also needs station/sample provenance, utility service areas, wastewater catchments, basin-area records and verified corrective-action logs.

## Data needed next

- Versioned WHO/UNICEF JMP 6.1.1 and 6.2.1a country-year exports with source revisions, numerator/denominator and uncertainty metadata.
- WHO/UN-Habitat/UNSD 6.3.1 domestic and industrial flow volumes, collection/treatment split and methodology flags.
- UN-Water 6.3.2 country/component numerator, denominator, site frame and national thresholds.
- UN-Water/UNECE 6.5.2 basin-level area table and the four operational-criteria assessments.
- Georgian subnational/utility service coverage, wastewater-treatment plant performance, water-body station/sample results and basin cooperation documents, all with authorised access and reuse terms.

## Limitations and safety

- The country page is live HTML; no raw page bytes, revision ID or SHA-256 were obtained.
- The page does not expose exact numerators, denominators or uncertainty intervals for these headline values.
- Different indicator periods (2024 and 2023) and constructs prohibit direct subtraction or aggregation.
- The 6.3.1 domestic figure must not be described as total domestic-plus-industrial treatment.
- The 6.3.2 ambient-water figure must not be described as drinking-water potability.
- The 6.5.2 zero must not be interpreted as proof that no bilateral agreements exist.
- No private household, utility, laboratory or basin-level operational records were used.
- No legal-compliance, contamination, health-outcome or causal-effect conclusion is made.

## Next steps

1. Obtain versioned country-year exports and exact denominators for 6.1.1, 6.2.1a, 6.3.1, 6.3.2 and 6.5.2.
2. Retrieve basin-level 6.5.2 records and inspect the four operational criteria for each shared basin.
3. Reconcile official national water-monitoring records with household service and wastewater-flow evidence only at compatible geographic and temporal levels.
4. Prioritise subnational gaps using population coverage, risk, service continuity, treatment performance and verified corrective-action data.
5. Commission independent WASH/statistical review before any publication beyond Preliminary.

## Sources

- UN-Water SDG 6 Data Portal, Georgia country page: https://www.sdg6data.org/en/country-or-area/Georgia
- UNICEF Data, SDG Goal 6 safely managed drinking-water definition: https://data.unicef.org/sdgs/goal-6-clean-water-sanitation/
- WHO/UNICEF JMP, Sanitation service ladder: https://washdata.org/topics/sanitation
- WHO, SDG indicator 6.3.1 metadata: https://www.who.int/data/gho/indicator-metadata-registry/imr-details/5750
- UN-Water, Indicator 6.3.1 methodology: https://www.unwater.org/our-work/sdg-6-integrated-monitoring-initiative/indicator-631-proportion-domestic-and-industrial
- UN-Water, Indicator 6.5.2 methodology: https://www.unwater.org/our-work/sdg-6-integrated-monitoring-initiative/indicator-652-proportion-transboundary-basin-area
