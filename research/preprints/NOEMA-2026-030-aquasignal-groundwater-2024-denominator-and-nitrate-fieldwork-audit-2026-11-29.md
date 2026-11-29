# NOEMA-2026-030 — AquaSignal: Georgia groundwater monitoring denominators and nitrate-risk fieldwork audit

- **ID:** NOEMA-2026-030
- **Status:** preliminary
- **Date / last updated:** 2026-11-30
- **Version:** 1.1
- **Research stream:** NOEMA-2026-006 / AquaSignal
- **Evidence status:** FACT, REPRODUCED RESULT (deterministic contract tests), INFERENCE, HYPOTHESIS, UNTESTED IDEA

## Research question

Can NOEMA preserve the denominator and scope of Georgia's reported groundwater-monitoring counts so that 2024 assessment points, wells/springs, laboratory sample categories, nitrate-risk field-study points and a separate 2026 network target are not silently combined into unsupported coverage or contamination percentages?

## Human benefit and priority

Trustworthy monitoring counts help water authorities, laboratories, researchers and communities distinguish the extent of monitoring from the extent of contamination. A false positive contamination rate or an inflated coverage percentage could misdirect public-health attention and investment. Potential scope is national; population-level impact is not measured in this study.

## FACT — primary source statements

The Government of Georgia's sixth-cycle report submitted to the UNECE/WHO Protocol on Water and Health reporting system records a submitted date of 2025-04-01 and a generated date of 2025-04-11. The groundwater assessment is on PDF page 41; nitrate fieldwork and the separate network target are on PDF page 42. The executive-summary context is on PDF page 6.

The report states:

- quantitative and qualitative characteristics were assessed at **72 points, 66 wells and 8 springs**;
- in 2024, **394 samples** were taken from **72 water points**, with reported categories of **142 chemical**, **137 microbiological**, **100 heavy-metal** and **15 petroleum-product** analyses/samples;
- initial nitrate-contamination/risk field studies were conducted at **42 water points**;
- automatic groundwater stations were installed in **11 district units across 8 regional administrations**;
- **12 information bulletins** were prepared and published;
- a separate Fourth National Environmental Protection Program target described an increase from **56 to 88 quantitative and total physical monitoring points by 2026**.

The 66 wells plus 8 springs sum to 74 if treated as disjoint components, two more than the stated 72 points. The report does not reconcile this difference or define the component relationship. This is recorded as an unresolved source-internal count discrepancy, not silently corrected.

The same report's executive summary says Georgia was not a Party to the Protocol during the reporting period and that Protocol targets were not set. This must not be misread as a finding that Georgia had no national water-monitoring obligations or programmes.

A separate NEA announcement dated 2026-11-26 confirms that a 2021–2025 groundwater monitoring report and a nitrate-risk field methodology were prepared. Its linked RAR archive was not retrieved or inspected in this execution; no new 2021–2025 sample result is claimed.


## FACT — treaty-depositary status and the 2025 report's reporting basis

The United Nations Treaty Collection status page, displayed as at **2026-10-19**, lists Georgia with a signature dated **17 June 1999** and no ratification/accession entry. This independently corroborates the 2025 government report's own statement that Georgia was not a Party to the Protocol on Water and Health and had not set Protocol targets during the reporting period.

The report is labelled “Georgia (6th cycle)” and was submitted on 1 April 2025, but its executive summary explicitly says Georgia is not a Party. It should therefore be treated as a **government-submitted, non-Party summary submission** containing useful national evidence—not as a formal Party compliance report, proof of Protocol target implementation, or independent measurement audit.

This treaty status does not remove or weaken domestic Georgian monitoring duties. Those arise separately under national legislation, including Government Decree No.447/2026. Treaty participation, voluntary reporting and domestic statutory duties must remain separate fields in AquaSignal.

**Evidence classification**
- **FACT:** UN Treaty Collection lists Georgia's 17 June 1999 signature and no ratification/accession as of 19 October 2026.
- **FACT:** the 2025 report itself says Georgia was not a Party and that Protocol targets had not been set.
- **INFERENCE:** the “6th cycle” label must not be interpreted as formal Party compliance reporting for Georgia.
- **UNTESTED IDEA:** preserve treaty participation, voluntary reporting, domestic statutory duties and observed monitoring outputs as separate dimensions in AquaSignal's evidence model.

Source: [United Nations Treaty Collection — Protocol on Water and Health status](https://treaties.un.org/Pages/ShowMTDSGDetails.aspx?chapter=27&lang=en&mtdsg_no=XXVII-5-a&src=UNTSONLINE&tabid=3), status as at 2026-10-19; accessed 2026-11-30.

## REPRODUCED RESULT — denominator audit contract

A deterministic validator preserves the source counts and emits these diagnostics:

1. 66 + 8 = 74 if wells and springs are disjoint. The source reports 72 points in the same passage and does not reconcile the two-point difference.
2. 142 + 137 + 100 + 15 = 394. Arithmetic matches the reported total, but the report does not define whether these are mutually exclusive sample groups, analysis counts or another reporting unit. Category percentages remain blocked.
3. The 42 nitrate-risk field points are sites studied for identification. The report does not state that 42 points were positive detections. Confirmed-positive count remains null.
4. The 56-to-88 target is described as quantitative and total physical monitoring points. The source does not establish that this target uses the same denominator and scope as the 72 assessed points. No 72/88 progress percentage is calculated.
5. Eleven district units and eight regional administrations are administrative coverage counts, not an automatic-device count.

Seven focused tests verify the schema, count discrepancy, sample-category sum without percentage derivation, nitrate-positive null, target-scope separation, administrative-unit/device distinction and the uninspected RAR boundary.

## INFERENCE

The key data-quality risk is a missing definition of count unit and overlap rules. A monitoring point, well, spring, laboratory sample, analyte-specific analysis, administrative unit and automatic device are different entities. Without explicit relations and denominators, ratios between them are not valid coverage or prevalence measures.

## HYPOTHESIS

A typed count-evidence contract that stores unit, scope, period, source page, exclusivity and comparability status will prevent downstream dashboards from presenting unsupported monitoring coverage or nitrate prevalence.

## UNTESTED IDEA

Obtain the NEA's 2021–2025 report, nitrate field methodology and source data dictionary; reconcile point identifiers and definitions with the 2024 UNECE submission, 2026 monitoring plan and subsequent annual bulletins. Only then consider station-level or trend calculations.

## Methodology and limitations

- Primary source review: Georgia's submitted UNECE/WHO sixth-cycle PDF, PDF pages 6, 41–42; official NEA announcement of 2026-11-26.
- Implementation: noema_core/monitoring_counts.py and the closed JSON snapshot/schema.
- Tests: python -m unittest discover -s tests -p test_noema006_groundwater_denominator_audit.py -v.
- The UNECE report is a government self-report, not an independent measurement audit.
- The 2021–2025 RAR archive could not be downloaded from this execution environment; its contents, checksum, data dictionary and reuse terms remain unverified.
- No row-level sample, station identifier, well coordinate, household or laboratory record was ingested.
- No contamination prevalence, population exposure, regulatory compliance or current 2026 water-safety conclusion is produced.

## Sources

1. Government of Georgia, Summary reports in accordance with article 7 of the Protocol on Water and Health — Georgia (6th cycle), submitted 2025-04-01, generated 2025-04-11, PDF pp. 6, 41–42. https://unece.org/sites/default/files/2025-10/Georgia_summary_report_6th_cycle_1Apr25_ENG.pdf
2. National Environmental Agency of Georgia, announcement on the 2021–2025 groundwater monitoring report and nitrate-risk field methodology, 2026-11-26. https://nea.gov.ge/ajs/News/3461
3. National Environmental Agency of Georgia, linked RAR archive (not retrieved or inspected). https://ftp.mepa.gov.ge/Public/NEA/%E1%83%B0%E1%83%98%E1%83%93%E1%83%A0%E1%83%9D%E1%83%92%E1%83%94%E1%83%9D%E1%83%9A%E1%83%9D%E1%83%92%E1%83%98%E1%83%A3%E1%83%A0%E1%83%98%20%E1%83%90%E1%83%9C%E1%83%92%E1%83%90%E1%83%A0%E1%83%98%E1%83%A8%E1%83%98%20-%202026%20-%20%E1%83%94%E1%83%9A-%E1%83%95%E1%83%94%E1%83%A0%E1%83%A1%E1%83%98%E1%83%94%E1%83%91%E1%83%98.rar

## Next steps

1. Request a written definition of the 72/66/8 point relationship and the 394 sample/analysis categories.
2. Request the NEA's final 2021–2025 PDF, the nitrate field methodology, a data dictionary and a public inspection/reuse route.
3. Verify the report's archive checksum only after a successful retrieval; do not commit the RAR or extracted tables to the public repository without reuse review.
4. Keep the 42 field-study points separate from positive detections until site-level outcomes and denominator definitions are supplied.
5. Keep the 56-to-88 target separate until its definition is reconciled with the 72-point assessment.

## Innovation

The prototype is a fail-closed count-audit function. It preserves original source counts, exposes conditional arithmetic diagnostics, and deliberately returns null/blocked values rather than inventing a corrected total, positive count or coverage percentage.
