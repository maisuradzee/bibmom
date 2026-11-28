# NOEMA-2026-022 — NOEMA-007: question-specific dispositions and denominator policy

- **ID:** NOEMA-2026-022
- **Date:** 2026-11-28
- **Status:** preliminary
- **Research stream:** NOEMA-2026-007
- **Pillars:** DISCOVERY, RESEARCH, INNOVATION
- **Evidence status:** FACT, REPRODUCED RESULT (synthetic contract tests), INFERENCE, HYPOTHESIS, UNTESTED IDEA

## Research question

How should a warning-response pilot preserve the distinction between eligible, ineligible and unknown-eligibility cases, people invited but not asked a question, valid answers, don't-know, refusals and item-missing outcomes, so that the reported fraction has an explicit question-specific denominator?

## Human benefit and priority

- **Beneficiaries:** emergency-management authorities, warning-system operators, survey methodologists and communities whose preparedness resources depend on accurate evidence.
- **Potential benefit:** prevent denominator drift that could overstate warning reach, comprehension or protective action and misdirect limited preparedness resources.
- **Priority:** high for measurement integrity; local operational benefit remains unmeasured without authorised Georgian event/survey aggregates.

## FACT

1. AAPOR's 2023 *Standard Definitions*, 10th edition, separates completed interviews, eligible nonresponse, unknown eligibility and ineligible cases. It describes case dispositions as mutually exclusive and exhaustive and provides six response-rate formulas with different treatment of partial interviews and unknown eligibility.
2. AAPOR explicitly states that response rates alone are not a sufficient arbiter of survey quality; nonresponse bias, missing data and other quality indicators also matter.
3. The World Risk Poll 2026 *From alert to agency* reproduction notes document different question bases: 24,249 impacted adults were in the warning-channel question base, 16,996 warned respondents were asked about ability to act, and 995 other impacted adults were not asked the channel questions. Those not asked must not be silently classified as unwarned.

## REPRODUCED RESULT

Synthetic tests verify:
- recruitment-frame dispositions sum to the frame and remain separate (eligible, ineligible, unknown eligibility);
- invitation/question dispositions sum to invited cases (asked, not asked, invitation status unknown);
- asked-question outcomes sum to the asked base (valid, don't know, refused, item missing);
- not-asked cases are excluded from both question-level denominator policies;
- all_asked includes don't-know, refused and item-missing outcomes in the denominator;
- valid_responses_only excludes those outcomes and therefore defines a different descriptive fraction;
- unknown invitation/question disposition and zero denominators return null rather than a fabricated zero;
- a caller-declared probability-sampling label never enables population inference.

This is synthetic contract testing, not an independent reproduction of a survey or AAPOR RR1–RR6.

## INFERENCE

Question-level item dispositions and sample-case dispositions are different units. AAPOR case-level response-rate formulas cannot be replaced by a simple question numerator/denominator fraction. Likewise, endpoint delivery is not a respondent-level question outcome.

## HYPOTHESIS

Explicitly partitioning not-asked, don't-know, refused and item-missing outcomes will reduce accidental denominator changes when comparing warning receipt, comprehension, feasibility and action metrics.

## UNTESTED IDEA

A future design-aware estimator could accept a separately reviewed target population, final weights, strata/PSU or replicate weights, nonresponse/calibration adjustments, DK/refused policy and design-based variance method. It must be implemented separately from this descriptive contract and independently reviewed by a survey statistician.

## Method

- Add a closed JSON Schema Draft 2020-12 aggregate contract.
- Add a pure Python validator and descriptive fraction calculator.
- Require mutually exclusive and exhaustive disposition totals at frame, invitation and question levels.
- Keep denominator policy explicit: all_asked or valid_responses_only.
- Use synthetic fixtures only; no respondent-level or Georgian operational data is included.

## Limitations

- No population estimate, confidence interval, weighting, nonresponse adjustment or causal effect is calculated.
- The declared sampling method is not authenticated.
- This is not an AAPOR response-rate calculator and does not implement RR1–RR6.
- The simplified recruitment-frame contract assumes invitations are sent only to cases with known eligibility; screener-first or two-phase designs need a different model.
- No Georgian warning event, respondent-level record or operational after-action dataset is used.
- Public release requires a separate privacy/data-controller review and small-cell policy.

## Sources

1. American Association for Public Opinion Research. (2023). *Standard Definitions: Final Dispositions of Case Codes and Outcome Rates for Surveys*, 10th edition. https://aapor.org/wp-content/uploads/2024/03/Standards-Definitions-10th-edition.pdf
2. American Association for Public Opinion Research. *Response Rates Calculator — Response Rates and Survey Quality*. https://aapor.org/response-rates/
3. Lloyd's Register Foundation. (2026-10-13). *From alert to agency: What turns warnings into action?* World Risk Poll 2026. https://doi.org/10.60743/yx1k-t541
4. Lloyd's Register Foundation. *WRP 2025 report reproduction notes — From alert to agency*. https://github.com/lrfoundation/world_risk_poll_data/tree/main/reports/WRP_2025/core_from_alert_to_agency

## Next step

Before a real Georgian warning-response pilot, approve the target population, eligibility rules, question wording/version, item-denominator policy and privacy suppression. Obtain authorised aggregate disposition tables and a survey-methodology review. Keep any future weight-aware estimator separate from this descriptive module.
