# NOEMA-2026-021 — AquaSignal: multiple reporting limits and estimated chemical results

- **ID:** NOEMA-2026-021
- **Date:** 2026-11-28
- **Status:** preliminary
- **Research stream:** AquaSignal / NOEMA-2026-006
- **Pillars:** DISCOVERY, RESEARCH, INNOVATION
- **Evidence status:** FACT, REPRODUCED RESULT (synthetic validation), INFERENCE, HYPOTHESIS, UNTESTED IDEA

## Research question

How should AquaSignal represent a chemical laboratory result when one method defines separate detection and reporting/quantitation limits, so that an estimated value between those limits is preserved without being treated as an exact quantified result or silently replaced by zero?

## Human benefit and priority

- **Beneficiaries:** water laboratories, environmental-water analysts, drinking-water operators and public-health decision-makers.
- **Potential benefit:** preserve information in low-concentration measurements, avoid false trends caused by collapsing distinct laboratory limits, and make method changes visible.
- **Priority:** high for data integrity, but no field benefit is demonstrated because no authorised Georgian sample-level dataset is available.

## FACT

1. USGS Open-File Report 99-193 documents a reporting convention in which the long-term method detection level (LT-MDL) and laboratory reporting level (LRL) are distinct. Concentrations between the two are reported as estimated; non-detections are censored to the LRL. The report also warns that reporting levels can change over time and that estimated values are less certain than results above the LRL.
2. Helsel and Cohn (1988) studied multiply censored water-quality data. Their paper reports that probability-plotting and maximum-likelihood approaches performed better than simple substitution in the settings evaluated; probability plotting was more robust to parent-distribution misspecification. This does not establish one universally correct estimator for every analyte or dataset.
3. EPA's 2025 WQX Detection Limits Best Practices Guide distinguishes detection, quantitation and reporting limits and recommends documenting censored results with explicit qualifier/limit metadata.

## REPRODUCED RESULT

Synthetic tests exercise the v2 contract:
- preserve both LT-MDL and LRL in one record;
- accept a method-declared estimated value only when it lies in the explicitly referenced half-open interval [lower, upper);
- require less-than/greater-than results to reference the exact limit that censors the result;
- reject duplicate limit kinds, missing references, reversed intervals, non-finite values, booleans, unapproved fields and non-null substituted values for censored results;
- compare the complete limit set before allowing a basic metadata-only series comparison.

These tests validate code behavior on synthetic fixtures. They do not reproduce the USGS laboratory procedure or estimate environmental concentrations.

## INFERENCE

A v1 record with one reporting-limit field cannot losslessly encode a method that reports both an LT-MDL and an LRL for an estimated result. The v2 contract removes that representational gap while retaining v1 unchanged for backward compatibility.

## HYPOTHESIS

Explicitly preserving all method-specific limits and the interval used to qualify an estimated result will reduce accidental misclassification and improve later censoring-aware analysis.

## UNTESTED IDEA

A future statistical analysis module could compare pre-specified probability-plotting, maximum-likelihood and nonparametric methods on a synthetic benchmark with multiple censoring levels before any authorised field dataset is considered. Method choice must be reviewed by a water-quality statistician and tied to analyte-specific distribution diagnostics.

## Method

- Add a closed JSON Schema Draft 2020-12 v2 record.
- Add a pure Python validator/classifier and metadata comparability gate.
- Preserve v1 records and APIs unchanged.
- Use synthetic unit and schema-mutation tests only.
- Do not perform substitution, unit conversion, censoring estimation, trend testing, potability assessment, legal-compliance decision or public alerting.

## Limitations

- No Georgian sample-level data, private coordinates or household identity was used.
- The half-open interval convention is a declared method-specific representation for the documented LT-MDL/LRL pattern; other laboratory conventions must be encoded explicitly rather than assumed.
- Metadata comparability does not prove analytical method equivalence.
- The module does not estimate censored values or calculate confidence intervals.
- Microbial enumeration and presence/absence are outside this chemical concentration contract.
- Independent water-chemistry/statistical review is required before ingestion or trend analysis.

## Sources

1. Childress, C. J. O., Foreman, W. T., Connor, B. F., & Maloney, T. J. (1999). *New reporting procedures based on long-term method detection levels and some considerations for interpretations of water-quality data provided by the USGS National Water Quality Laboratory*. USGS Open-File Report 99-193. https://doi.org/10.3133/ofr99193
2. Helsel, D. R., & Cohn, T. A. (1988). Estimation of descriptive statistics for multiply censored water quality data. *Water Resources Research, 24*(12), 1997–2004. https://doi.org/10.1029/WR024i012p01997
3. U.S. Environmental Protection Agency. (2025-09-09). *WQX Detection Limits Best Practices Guide*. https://www.epa.gov/waterdata/wqx-detection-limits-best-practices-guide

## Next step

Obtain an authorised laboratory data dictionary and de-identified sample export. Before any analysis, have a water-chemistry statistician review how each lab/method defines detection, quantitation and reporting limits, and pre-register the censoring-aware estimator and sensitivity analysis.
