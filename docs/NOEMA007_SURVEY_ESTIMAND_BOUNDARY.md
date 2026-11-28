# NOEMA-007 — Survey estimand and weighting boundary

- **Date:** 2026-11-28
- **Status:** prototype measurement contract; synthetic tests only
- **Related code:** noema_core/action_readiness.py
- **Related tests:** tests/test_noema007_action_readiness.py

## Problem

The event-level action-readiness prototype receives integer counts and a declared sampling-method label. It does not receive sampling weights, strata, primary sampling units, replicate weights, nonresponse adjustments, calibration targets or design-based variance estimates.

A raw numerator/denominator ratio is therefore an unweighted fraction of the observed respondent subset. A label such as probability or stratified_probability does not by itself turn that fraction into a population estimate. The sampling-method label is caller-declared and is not independently authenticated.

Channel delivery counts are a different measurement unit again: confirmed message endpoints divided by attempted endpoints are not people reached, respondents warned, or people who understood a warning.

## Source-specific WRP warning/action bases

The Lloyd's Register Foundation's source reproduction notes for the 2026 report From alert to agency state:

- the warning-channel base is 24,249 impacted adults who named a disaster type;
- 995 other impacted adults did not name a disaster type and were not asked the channel questions;
- the ability-to-act question was asked of 16,996 warned respondents;
- DK/refused remain in the denominator for respondents asked the question; people not asked are excluded;
- treating the 995 not-asked respondents as unwarned changes the global warning-coverage figure from 80% to 75%.

Therefore 24,249 and 16,996 are different conditional bases. They must not be combined into one unqualified funnel or treated as the same population. The 80% figure is not the share of all adults reached by warnings, and the ability-to-act result is conditional on having been warned. The 2025 wave also documents that China used an opt-in web panel; country-level interpretation must retain that design caveat.

Source: [From alert to agency reproduction notes](https://github.com/lrfoundation/world_risk_poll_data/tree/main/reports/WRP_2025/core_from_alert_to_agency) and [WRP 2025 wave notes](https://github.com/lrfoundation/world_risk_poll_data/tree/main/WRP_2025).

## Contract added

The derived output now records:

- sampling method as declared and its unauthenticated evidence status;
- weighting, nonresponse-adjustment and survey-design metadata as not supplied;
- each survey rate as an unweighted observed-sample fraction;
- population_estimate_permitted=false until a separate reviewed weight/design contract exists;
- endpoint delivery as endpoint-level telemetry with human-reach inference explicitly prohibited;
- missing survey data as unknown/null, not zero.

This is a conservative output-labeling change. It does not add weights, calculate standard errors, correct nonresponse or authenticate a sampling frame.

## Evidence and interpretation

### FACT

- AAPOR's Best Practices for Survey Research distinguishes probability and nonprobability sampling and emphasizes the sampling frame and design when interpreting survey results.
- Lloyd's Register Foundation's World Risk Poll public data repository states that PROJWT is used by default for population-weighted global/regional analysis; WGT is used for within-country analysis. Its reproduction conventions retain “don't know” and “refused” in denominators unless a report explicitly says otherwise.
- The World Risk Poll Data Explorer identifies its published figures as population-weighted and states the 2025 wave covers 143,459 respondents across 140 countries.

### REPRODUCED RESULT

Synthetic unit tests confirm that the event-level prototype labels all raw-count rates as descriptive observed-sample fractions, even when the caller declares probability sampling. Endpoint rates remain explicitly endpoint-level. No real warning event, respondent record or survey weight is included.

### INFERENCE

Without weights and design metadata, raw counts can describe the observed respondent subset but do not support a design-based population estimate. The exact inferential requirements depend on the sampling design and target estimand.

### HYPOTHESIS

Making estimand scope machine-readable will reduce accidental presentation of descriptive pilot fractions as population coverage or warning effectiveness.

### UNTESTED IDEA

A future weight-aware contract should separately bind the target population, question-specific eligible base, final weight variable and version, strata/PSU or replicate-weight design, nonresponse/calibration adjustments, treatment of DK/refused/missing values, variance method and source snapshot digest. Independent survey-methodology review is required before such a contract is used.

## Explicit limits

- No population estimate or confidence interval is computed by this prototype.
- No causal warning-effectiveness claim is produced.
- No real Georgian survey or event data is used.
- The caller-declared sampling method is not authenticated.
- Endpoint delivery confirmation does not prove a person received, read or understood a warning.
- The WRP population weights are specific to that source and must not be assumed for a separate Georgian operational pilot.

## Sources

1. American Association for Public Opinion Research (AAPOR). Best Practices for Survey Research. https://aapor.org/standards-and-ethics/best-practices/ (accessed 2026-11-28).
2. Lloyd's Register Foundation. World Risk Poll Data, repository README and conventions. https://github.com/lrfoundation/world_risk_poll_data (accessed 2026-11-28).
3. Lloyd's Register Foundation. World Risk Poll Reports 2026: Methodology (2025 wave). DOI: https://doi.org/10.60743/p021-zg62. https://github.com/lrfoundation/world_risk_poll_data/blob/main/lrf_wrp_2025_methods.pdf (accessed 2026-11-28).
4. Lloyd's Register Foundation Global Safety Evidence Centre. World Risk Poll Data Explorer, 2025 wave. https://tools.gsec.org.uk/wrp-explorer.html (accessed 2026-11-28).
5. Lloyd's Register Foundation. From alert to agency: What turns warnings into action? World Risk Poll 2026, 2026-10-13, DOI: https://doi.org/10.60743/yx1k-t541.

## Next step

Before a real pilot, define the target population and question-specific denominator for each metric. Obtain a reviewed sampling plan, approved weights/design metadata and nonresponse/variance protocol. Keep endpoint telemetry, retrospective respondent recall and verified protective actions as separate estimands.
