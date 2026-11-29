# NOEMA-2026-046 — AquaSignal: NEA 2024 annual-report cross-publication check

- **ID:** NOEMA-2026-046
- **სტატუსი:** preliminary
- **თარიღი:** 2026-11-29
- **კვლევითი ნაკადი:** NOEMA-2026-006 / AquaSignal
- **მტკიცებულების სტატუსი:** FACT / REPRODUCED RESULT (arithmetic only) / INFERENCE / HYPOTHESIS / UNTESTED IDEA

## საკვლევი კითხვა

Does the accessible NEA 2024 Annual Report provide a second public publication of a consistent, matrix-specific groundwater-monitoring aggregate that can be cross-checked against Georgia's 6th-cycle Protocol on Water and Health self-report, without overstating sample uniqueness, nitrate-positive prevalence or station coverage?

## ადამიანური სარგებელი და პრიორიტეტი

A traceable public baseline can help prioritize requests for missing laboratory denominators and support safer water-risk monitoring. The immediate benefit is evidence quality and better targeting of authorized follow-up, not a new contamination alert.

## მოკლე შეჯამება

The official NEA 2024 Annual Report reports 72 groundwater monitoring points and 394 laboratory samples, with 142 chemical, 137 microbiological, 100 heavy-metal and 15 petroleum-product counts. It also reports 42 field-study points for nitrate-risk identification and two automatic stations added during 2024. The corresponding values in Georgia's UNECE/WHO-hosted 6th-cycle self-report match. This is a cross-publication consistency check within the same government reporting chain, not an independent field or laboratory audit.

## მტკიცებულების ეტიკეტები

- **FACT:** NEA's 2024 Annual Report reports 72 groundwater monitoring points and 394 laboratory samples, with the four listed category counts. The reviewed passages are PDF pages 7–8.
- **FACT:** the same report describes 42 field-study points for identifying groundwater contaminated with nitrates or at risk of nitrate contamination; it does not report that all 42 were positive.
- **FACT:** the report states that two new automatic stations were arranged during 2024; this is an addition count, not the total active station count.
- **FACT:** the same annual report separately reports 237 surface-water points and 2,168 samples, and monthly monitoring at 12 Black Sea coastal stations (PDF page 11). These are distinct matrices and denominators.
- **FACT:** the NEA 2024 annual-report groundwater counts match the counts in the Government of Georgia's 6th-cycle Protocol on Water and Health self-report.
- **FACT:** the eight regional rows report totals of Adjara 33, Guria 23, Imereti 22, Samegrelo-Zemo Svaneti 36, Shida Kartli 12, Kvemo Kartli 18, Mtskheta-Mtianeti 56 and Kakheti 194. Petroleum-product dashes remain missing/not-reported values, not imputed zeros.
- **REPRODUCED RESULT — arithmetic only:** 142 + 137 + 100 + 15 = 394. The arithmetic equality does not establish mutually exclusive categories or unique physical samples.
- **INFERENCE:** the cross-publication match increases confidence that the published aggregate was transcribed consistently, but because the publications share the same agency/government reporting chain it is not independent verification of the underlying sampling or laboratory work.
- **HYPOTHESIS:** if the announced 2021–2025 report provides stable station, sample, analyte, method and QA/QC definitions, AquaSignal can construct a defensible multi-year baseline.
- **UNTESTED IDEA:** a provenance-preserving adapter could reconcile station histories and analyte-specific denominators while keeping groundwater, surface water, coastal water and NFA drinking-water compliance records separate.

## შემოწმების მეთოდი

1. Opened the official NEA 2024 Annual Report PDF and reviewed the groundwater section on pages 7–8 and surface-water section on page 11.
2. Transcribed only the aggregate counts printed in those passages.
3. Compared the groundwater point/sample/category counts with the already recorded Government of Georgia 6th-cycle report values (PDF pages 6, 41–42 in the existing source audit).
4. Added a closed JSON record and schema. Tests assert exact source values, arithmetic, matrix separation and the unresolved semantic fields.
5. No raw records were downloaded or inferred; no row-level dataset, sample identifier or coordinate was used.

## შედეგები და ინტერპრეტაცია

| 2024 NEA groundwater aggregate | Reported count |
|---|---:|
| Monitoring points | 72 |
| Laboratory samples | 394 |
| Chemical | 142 |
| Microbiological | 137 |
| Heavy metals | 100 |
| Petroleum products | 15 |
| Nitrate-risk field-study points | 42 |
| Automatic stations added during 2024 | 2 |

| Region | Reported total |
|---|---:|
| Adjara | 33 |
| Guria | 23 |
| Imereti | 22 |
| Samegrelo-Zemo Svaneti | 36 |
| Shida Kartli | 12 |
| Kvemo Kartli | 18 |
| Mtskheta-Mtianeti | 56 |
| Kakheti | 194 |

The eight row totals sum to 394, but the report does not define unique physical-sample overlap. Petroleum-product dashes in five regional rows are preserved as not reported, not imputed zero. Regions absent from the table are not assumed to have zero monitoring.

The category sum equals the reported total, but the report does not establish whether the categories are mutually exclusive or whether each count represents a unique physical sample. The existing 72 versus 66 wells + 8 springs discrepancy remains unresolved because the annual report does not reconcile those component definitions.

The 42 nitrate field-study points are a study-frame count, not a confirmed-positive numerator. Regional sample/analysis counts are not contamination rates, population exposure or unique-site coverage. The two automatic stations are additions, not a network total. Surface-water and Black Sea counts remain separate from groundwater. The NEA annual report's 2024 surface-water count (237 points / 2,168 samples) differs from the UNECE/WHO submission's 331 points on 137 water bodies; point versus water-body definitions and reporting frames are not reconciled, so no trend or direct comparison is inferred.

## კონკურენტი ახსნები და შეზღუდვები

- Both publications may derive from the same NEA administrative dataset; matching figures do not constitute independent measurement verification.
- Category totals may represent analyte-specific analyses rather than mutually exclusive physical samples.
- The 2024 report is a historical annual aggregate, not a current 2026 operating status.
- The 2021–2025 RAR announced on 2026-11-26 remains un-retrieved, unhashed and uninspected; its sample rows, data dictionary, QA/QC and reuse terms are unknown.
- No station coordinates, sample-level values, nitrate concentrations, confirmed positive sites, exposure estimates or potability verdicts are asserted.

## ინოვაცია / პრაქტიკული გადაწყვეტა

The new machine-readable cross-check record preserves the original reported counts, distinguishes additions from totals, and encodes non-comparability rules for groundwater, surface water and coastal water. Its tests deliberately keep the unresolved 72/66/8 relationship, unique-sample semantics and nitrate-positive count as unknown.

## შემდეგი ნაბიჯები

1. Obtain the NEA 2021–2025 RAR through an authorized alternate route; record the exact archive bytes, SHA-256 and reuse terms before extraction.
2. Request a data dictionary defining station, water point, sample, analyte-specific analysis and unique-sample identifiers.
3. Reconcile the 72 versus 66+8 counts only if NEA supplies component definitions and disjointness rules.
4. Keep the 42 nitrate-risk field-study points separate from positive detections until outcomes and denominators are documented.
5. After 2026-12-01, verify submission, ministerial approval and publication of the 2027 state water-monitoring plan as separate lifecycle states.

## წყაროები

1. LEPL National Environmental Agency of Georgia. *2024 Annual Report*. Official PDF, groundwater pp. 7–8 and surface-water monitoring p. 11. https://www.nea.gov.ge/Ge/Download/File/1354
2. Government of Georgia. *Summary reports in accordance with article 7 of the Protocol on Water and Health — Georgia (6th cycle)*, submitted 2025-04-01. https://unece.org/sites/default/files/2025-10/Georgia_summary_report_6th_cycle_1Apr25_ENG.pdf
3. National Environmental Agency of Georgia. Announcement of the 2021–2025 groundwater monitoring report and nitrate-risk field methodology, 2026-11-26. https://nea.gov.ge/ajs/News/3461

## Verification status

- Official NEA annual report opened and relevant aggregate passages reviewed: PASS.
- Cross-publication count comparison: PASS (reporting consistency only).
- Closed JSON Schema and arithmetic/matrix guard tests: added; CI pending.
- Sample-level, station-level and independent laboratory verification: BLOCKED / not available.
- Publication status: Preliminary; not Published.
