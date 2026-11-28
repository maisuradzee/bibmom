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
- The source reproduction notes for the 2026 report From alert to agency specify that the warning-channel base is 24,249 impacted adults who named a disaster type; 995 impacted adults who did not name a type were not asked. The ability-to-act question was asked of 16,996 warned respondents. These are distinct conditional bases, not interchangeable denominators.
- The same report notes that including the 995 not-asked respondents as unwarned would change the reported global warning-coverage figure from 80% to 75%; this is a base-definition sensitivity, not a new independent estimate. It also states that DK/refused remain in the denominator for asked respondents, while people not asked are excluded.
- The WRP 2025 wave notes that the China sample used an opt-in web panel, unlike the probability samples used elsewhere; country-level interpretation must retain that limitation.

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
3. Lloyd's Register Foundation. World Risk Poll Reports 2026: Methodology (2025 wave). DOI: https://doi.org/10.60743/p021-zg62. https://github.com/lrfoundation/world_risk_poll_data/blob/main/lrf_wrp_2025_methods.pdf (accessed 2026-11-28).
4. Lloyd's Register Foundation Global Safety Evidence Centre. World Risk Poll Data Explorer, 2025 wave. https://tools.gsec.org.uk/wrp-explorer.html (accessed 2026-11-28).
5. Lloyd's Register Foundation. From alert to agency: What turns warnings into action? World Risk Poll 2026, published 2026-10-13, DOI: https://doi.org/10.60743/yx1k-t541. Source reproduction notes: https://github.com/lrfoundation/world_risk_poll_data/tree/main/reports/WRP_2025/core_from_alert_to_agency (accessed 2026-11-28).
6. Lloyd's Register Foundation. WRP_2025 wave README and weighting/base notes. https://github.com/lrfoundation/world_risk_poll_data/tree/main/WRP_2025 (accessed 2026-11-28).

## Next step

Specify an event-pilot target population and question-specific bases before collecting data. For every warning funnel, keep the all-impacted, named-disaster, warned-only, and ability-assessed bases distinct. Obtain an independent survey-methodology review and only then design a separate weighted-estimate contract.
