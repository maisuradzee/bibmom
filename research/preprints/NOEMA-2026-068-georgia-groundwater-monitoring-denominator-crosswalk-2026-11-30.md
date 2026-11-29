# NOEMA-2026-068 — Georgia groundwater monitoring 2024–2025 denominator crosswalk

- **Date:** 2026-11-30
- **Status:** preliminary
- **Stream:** AquaSignal / NOEMA-2026-006
- **Evidence:** official aggregate reporting; no sample-level dataset retrieved
- **Pillars:** DISCOVERY, RESEARCH, INNOVATION

## Research question

Can the public aggregate counts in Georgia's 2024 groundwater reporting and the Ministry's 2025 Annual Report be compared as a time series without conflating assessed water points, network stations, laboratory water points, sample events, analysis categories and nitrate field-study points?

## FACT — 2024 government submission

The Georgia summary report submitted through the UNECE/WHO reporting portal on 2025-04-01 states that groundwater characteristics were assessed at 72 points and separately lists 66 wells and 8 springs. It reports 394 laboratory samples from 72 points in 2024, with category counts of 142 chemical, 137 microbiological, 100 heavy-metals and 15 petroleum-products analyses. It also says first nitrate-contamination/risk field studies were conducted at 42 water points.

The source does not state that the 66 wells and 8 springs are disjoint, does not reconcile their arithmetic sum with the 72 assessed points, and does not define whether the analysis-category counts are mutually exclusive sample records. The 42 field-study points are not reported as 42 positive detections.

Source: [Georgia government summary submitted 2025-04-01](https://unece.org/sites/default/files/2025-10/Georgia_summary_report_6th_cycle_1Apr25_ENG.pdf), PDF pp. 41–42.

**Reporting-status correction:** the reporting-portal metadata field says “Party: Georgia”, but the report's own executive summary explicitly states “Georgia is not a party to the Protocol”. UNECE's official MOP7 ratification-status note (status as of 2025-09-30) lists Georgia's signature on 1999-06-17 and no ratification/accession. Treat this as a government submission, not formal Party compliance reporting. [UNECE/WHO status note](https://unece.org/sites/default/files/2025-09/INF.3%20Status%20of%20Ratification%20MOP7_rev.pdf).

## FACT — 2025 Ministry Annual Report

The Ministry of Environmental Protection and Agriculture's *Annual Report 2025*, page 43, states:
- the existing groundwater monitoring network comprised 72 stations and was extended with two new automatic stations;
- 681 groundwater samples were collected from 74 water points for laboratory analysis;
- primary nitrate-content data were collected at 50 water points.

Source: [MEPA Annual Report 2025](https://mepa.gov.ge/En/Files/ViewFile/55533), PDF p. 43. The extracted PDF text does not show a publication date, so none is invented.

## FACT — 2026 NEA report announcement and legal deadline

On 2026-11-26, NEA announced that its 2021–2025 groundwater-monitoring report and nitrate-vulnerability field methodology had been prepared. The notice links a RAR archive, but the archive bytes were not retrieved in this run; no archive hash, internal file inventory, data dictionary or reuse terms are claimed. [NEA announcement](https://www.nea.gov.ge/Ge/News/3461).

Government Decree No.447/2026, Article 3(2)(a), requires NEA to submit the annual State Water Resources Monitoring Plan to the Minister for approval no later than 1 December. As of 2026-11-30 the deadline is still upcoming. The rule requires a representative, risk-based plan with standardized methods and temporal comparability; it does not create a public-release deadline. [Matsne — Decree No.447](https://www.matsne.gov.ge/ka/document/view/7000572).

## REPRODUCED RESULT — arithmetic only

The stored aggregate snapshot reproduces these arithmetic checks:
- 66 + 8 = 74, if the well and spring categories were disjoint; the source does not establish disjointness.
- 72 + 2 = 74 for the 2025 network-station statement; the report separately lists 74 laboratory water points but does not provide a station-to-point crosswalk.
- 142 + 137 + 100 + 15 = 394; this is an arithmetic sum of listed category counts, not proof that the categories represent distinct samples.

These are arithmetic checks of source-reported counts, not a new field or laboratory result.

## INFERENCE

The 2024 and 2025 counts cannot yet support a defensible network-growth or sample-growth percentage:
- “assessed points”, “network stations” and “laboratory water points” are different source-defined units;
- the 2025 72+2 station arithmetic is numerically equal to 74 laboratory water points but no one-to-one identity mapping is supplied;
- the 2024 category definitions, exclusivity and sample-event semantics are not reconciled with the 2025 total;
- the 2024 42 nitrate-risk field-study points and 2025 50 nitrate primary-data points have no documented method-version or site-overlap crosswalk.

No unique-site trend, positive nitrate-detection count, contamination prevalence, potability result or legal-compliance rate is calculated.

## HYPOTHESIS

A versioned data dictionary with stable pseudonymous station, water-point and sample-event identifiers, explicit sampling-frame definitions, method versions, category exclusivity and QA/QC metadata will allow valid cross-year comparison while preventing silent denominator substitution.

## INNOVATION — metadata comparability gate

The prototype adds a fail-closed metadata gate. Two metrics are:
- **not_comparable** when a known metric definition, matrix, unit, denominator or method differs;
- **not_assessable** when required sampling-frame, method or category metadata are missing/unknown;
- **comparable** only when all required metadata are present and match.

The gate compares metadata only. It does not calculate trends, prevalence, potability, legal compliance or operational alerts.

## Methodology

1. Extract only aggregate counts and source-defined terms from the cited official documents.
2. Preserve each count's period, unit, denominator scope and source locator.
3. Perform arithmetic checks without treating sums as unique physical sites or distinct samples.
4. Classify cross-source comparisons using explicit metadata requirements.
5. Store a closed JSON Schema and deterministic synthetic tests.
6. Do not ingest the RAR or any sample-level/owner data until official bytes, SHA-256, data dictionary and reuse terms are available.

## Limitations and safety

- The RAR linked by NEA was not retrieved; no internal report contents or raw monitoring results are claimed.
- No source PDF byte-level SHA-256 was calculated because the PDFs were read through the public text reader rather than downloaded.
- The source does not provide a station-to-water-point identity crosswalk, sample-event IDs, complete sampling frames, method versions or category exclusivity.
- No exact coordinates, well-owner identities, contact data, cadastral identifiers or sample-level records are included.
- The 2024 government submission is not described as formal Protocol Party compliance reporting.
- The 2027 plan deadline is upcoming as of 2026-11-30; no non-submission or legal-breach conclusion is made.

## Sources

1. Government of Georgia, summary report submitted 2025-04-01, PDF pp. 41–42. https://unece.org/sites/default/files/2025-10/Georgia_summary_report_6th_cycle_1Apr25_ENG.pdf
2. Ministry of Environmental Protection and Agriculture of Georgia, *Annual Report 2025*, PDF p. 43, publication date not stated in extracted document. https://mepa.gov.ge/En/Files/ViewFile/55533
3. National Environmental Agency, groundwater report/methodology notice, 2026-11-26. https://www.nea.gov.ge/Ge/News/3461
4. Government of Georgia, Decree No.447/2026, 2026-09-15, Articles 3–4 and 6. https://www.matsne.gov.ge/ka/document/view/7000572
5. UNECE/WHO Europe, MOP7/WH/2025/INF.3, status of ratification as of 2025-09-30, Georgia row. https://unece.org/sites/default/files/2025-09/INF.3%20Status%20of%20Ratification%20MOP7_rev.pdf

## Reproduction

```bash
python -m unittest discover -s tests -p 'test_aquasignal_groundwater_comparability.py' -v
```

## Change history

- 2026-11-30: initial preliminary denominator crosswalk and fail-closed metadata gate.
