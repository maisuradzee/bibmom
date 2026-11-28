# NOEMA-2026-020 — NOEMA-007: survey estimand and weighting provenance

- **ID:** NOEMA-2026-020
- **Date:** 2026-11-28
- **Status:** preliminary
- **Research stream:** NOEMA-2026-007
- **Pillars:** DISCOVERY, RESEARCH, INNOVATION

## Research question

How can NOEMA prevent raw event-pilot respondent counts, endpoint delivery counts and population-weighted cross-country survey estimates from being combined or described as the same measure of warning reach or action readiness?

## Human benefit

Better measurement labels can prevent decision-makers from mistaking endpoint delivery for people reached, or an unweighted pilot fraction for a population estimate. This matters when allocating warning-system improvements, accessibility support and preparedness resources.

## FACT

- The current event-level prototype stores raw counts and a caller-declared sampling-method label. It does not include weights, strata, PSU, replicate weights, nonresponse adjustments, calibration evidence or design-based variance.
- AAPOR survey guidance treats sampling frame and probability/nonprobability design as central to interpretation.
- The Lloyd's Register Foundation World Risk Poll repository states that PROJWT is used by default for population-weighted global/regional analysis and WGT for within-country analysis. Its reporting convention keeps don't-know/refused responses in the denominator unless a report says otherwise.
- The WRP Data Explorer labels 2025 results as population-weighted and identifies the wave as 143,459 respondents across 140 countries.

## REPRODUCED RESULT

Synthetic tests verify that:
- probability/stratified labels do not permit population inference without the required weight/design metadata;
- convenience-sample fractions remain descriptive;
- endpoint delivery rates are not labeled as people reached;
- absent survey data remains unknown/null rather than zero.

No real respondent-level, warning-event or private data was used.

## INFERENCE

The raw-count prototype supports descriptive fractions of the observed respondent subsets only. Population inference requires a separate design/weighting/variance contract and review. WRP weights are source-specific and cannot be reused for a different event pilot.

## HYPOTHESIS

Machine-readable estimand and weighting boundaries will reduce denominator mixing and unsupported claims about population warning coverage.

## UNTESTED IDEA

A future weight-aware survey contract should bind the target population, question-specific base, weight variable/version, strata/PSU or replicate weights, nonresponse/calibration, DK/refused handling, variance method and source digest. This requires independent survey-methodology review.

## Prototype

- Updated noema_core/action_readiness.py to label all current survey ratios as unweighted observed-sample fractions.
- Added survey-design interpretation blockers and explicit endpoint-to-person inference prohibition.
- Added five synthetic regression tests.
- Documented the measurement boundary in docs/NOEMA007_SURVEY_ESTIMAND_BOUNDARY.md.

## Limitations

No weighted estimate, confidence interval, nonresponse adjustment, population inference or causal effect is calculated. The sampling-method label remains caller-declared. No Georgian operational warning dataset has been obtained.

## Sources

1. AAPOR. Best Practices for Survey Research. https://aapor.org/standards-and-ethics/best-practices/ (accessed 2026-11-28).
2. Lloyd's Register Foundation. World Risk Poll Data repository and reproduction conventions. https://github.com/lrfoundation/world_risk_poll_data (accessed 2026-11-28).
3. Lloyd's Register Foundation. World Risk Poll 2024 Report Methodology. https://wrp.lrfoundation.org.uk/sites/default/files/2024-06/World%20Risk%20Poll%202024%20Report%20Methodology.pdf (accessed 2026-11-28).
4. Lloyd's Register Foundation Global Safety Evidence Centre. World Risk Poll Data Explorer, 2025 wave. https://tools.gsec.org.uk/wrp-explorer.html (accessed 2026-11-28).

## Next step

Specify an event-pilot target population and question-specific bases before collecting data. Obtain an independent survey-methodology review and only then design a separate weighted-estimate contract.
