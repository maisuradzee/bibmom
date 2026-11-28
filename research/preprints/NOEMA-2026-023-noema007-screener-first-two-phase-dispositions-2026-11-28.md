# NOEMA-007 — screener-first two-phase survey dispositions

- **ID:** NOEMA-2026-023
- **Status:** preliminary
- **Evidence status:** FACT, REPRODUCED RESULT (synthetic contract tests), INFERENCE, HYPOTHESIS, UNTESTED IDEA
- **Date / last updated:** 2026-11-28
- **Scope:** aggregate survey methodology for warning-receipt and actionability questions; no Georgian operational sample
- **Research stream:** NOEMA-2026-007

## Research question

Can a closed aggregate contract represent screener-first two-phase surveys without collapsing the screening frame, eligibility determination, main-interview invitation and item-response bases into one denominator?

## Human benefit and priority

- **Who benefits:** disaster-risk researchers, warning authorities, survey designers and communities whose warning coverage/actionability may be evaluated.
- **Potential scale:** any survey that screens a broad frame to identify a target subpopulation; local impact remains unmeasured.
- **Urgency:** high for future warning-reach and actionability measurement because denominator errors can distort coverage gaps.
- **Success measure:** every phase has exhaustive dispositions; main interviews are limited to known eligible cases in this design; unknown invitation disposition blocks the question fraction; population inference remains disabled.

## Summary

**FACT.** AAPOR's 2023 *Standard Definitions*, 10th edition, describes two-phase address-based designs in which a first-phase screener enumerates/identifies eligible people and a separate second-phase main interview is sent to selected eligible people. It states that dispositions are assigned separately for screening and main-interview phases, and that different standards apply to each phase (Section 2, pp. 36–37).

**FACT.** AAPOR also explains that some two-phase designs subsample first-phase nonrespondents and require weights that account for the subsampling probability (Section 7, p. 90). This prototype does not implement that design.

**INFERENCE.** A single recruitment-frame denominator is insufficient to describe all stages of a screener-first survey. The first-stage screening outcome and second-stage main-interview outcome must remain separately visible.

**REPRODUCED RESULT.** Synthetic fixtures verify exhaustive phase-specific partitions and a question-level descriptive fraction. No respondent data or Georgian warning-event data were used.

## Method

1. Review AAPOR 2023 Standard Definitions, especially the two-phase address-based survey discussion and the section on two-phase nonresponse subsampling.
2. Preserve aggregate counts for frame selection, screening invitation/final disposition, post-screener eligibility, main-interview invitation/final disposition and item outcome.
3. Require each partition to sum exactly to its parent stage.
4. Permit only a descriptive unweighted question fraction among main-interview cases with known invitation status.
5. Return null if main-invitation disposition is unknown or the selected denominator is zero.
6. Keep population estimates, confidence intervals, AAPOR RR1–RR6, nonresponse-subsampling weights and public release disabled.

## Innovation

The prototype is `noema_core/survey_screener_flow.py`. It adds a distinct screener-first two-phase aggregate contract without changing the existing single-stage question-base v1 contract.

The stages are:
- original frame selection;
- screening invitation and final dispositions (completed, ineligible, refused, noncontact, other nonresponse, unknown eligibility);
- eligibility among completed screeners;
- main-interview invitation and asked/not-asked/unknown disposition;
- item-level valid, don't-know, refused and missing outcomes.

A synthetic example has 240 frame cases, 150 screening invitations, 110 completed screeners, 90 eligible cases, 80 main-interview invitations and 70 asked cases. These are test fixtures, not observed survey counts. Under `all_asked`, 35/70 = 0.50; under `valid_responses_only`, 35/50 = 0.70. The difference demonstrates denominator policy, not a population estimate.

## Evidence labels

- **FACT:** AAPOR distinguishes the first screening phase from the second main-interview phase and requires separate dispositions; its two-phase nonresponse subsampling discussion requires weighting for the subsampling probability.
- **REPRODUCED RESULT:** synthetic tests confirm exact partitions and deterministic descriptive fractions.
- **INFERENCE:** collapsing phase bases can conceal nonresponse/eligibility loss before the main interview.
- **HYPOTHESIS:** explicit phase contracts will reduce denominator mixing in future warning-reach/actionability reports.
- **UNTESTED IDEA:** integrate phase-specific design weights, frame-specific AAPOR disposition codes and preregistered variance estimation after a survey statistician reviews the actual sampling design.

## Sources

1. The American Association for Public Opinion Research. (2023). *Standard Definitions: Final Dispositions of Case Codes and Outcome Rates for Surveys*, 10th edition. Sections 2, pp. 36–37; Section 7, p. 90. Official PDF: https://aapor.org/wp-content/uploads/2024/03/Standards-Definitions-10th-edition.pdf . Accessed 2026-11-28.
2. Lloyd's Register Foundation. (2026-10-13). *From alert to agency: What turns warnings into action?* World Risk Poll 2026. https://doi.org/10.60743/yx1k-t541 . Accessed 2026-11-28. Source-specific warning and action question bases; not a local Georgian operational sample.
3. Lloyd's Register Foundation. (2026-10-13). WRP 2025 reproduction notes, *From alert to agency*. https://github.com/lrfoundation/world_risk_poll_data/tree/main/reports/WRP_2025/core_from_alert_to_agency . Accessed 2026-11-28. Publisher data documentation; no respondent-level rows copied.

## Limitations

- This is a simplified aggregate contract, not a complete AAPOR case-level disposition system or RR1–RR6 calculator.
- It covers one screener phase followed by one main-interview phase; it does not cover multiple frames, household/person multistage selection, proxies, mixed-frame overlap or nonresponse subsampling.
- No phase-specific probability weights, nonresponse adjustments, confidence intervals or population estimates are calculated.
- The declared sampling method is caller-supplied and not independently verified.
- Unknown screening/eligibility counts remain visible; a descriptive main-question fraction does not represent the original frame.
- No Georgian warning event, respondent-level record, personal identifier or operational after-action dataset is included.
- Independent survey-methodology review is required before any field use or public release.

## Conclusion

AAPOR's primary professional standard supports separate disposition accounting for screener and main-interview phases. The new contract makes those phase bases explicit and computes only a bounded descriptive fraction among main-interview cases. It is preliminary measurement infrastructure, not a response-rate calculator or population estimate.

## Change history

- 2026-11-28: initial screener-first two-phase aggregate contract and synthetic tests.
