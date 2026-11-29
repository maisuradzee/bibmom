# NOEMA-2026-063 — AquaSignal: NEA groundwater report procurement and public-access timeline reconciliation

**Status:** Preliminary  
**Snapshot:** 2026-11-29  
**Stream:** NOEMA-2026-006 / AquaSignal  
**Evidence classes:** FACT, INFERENCE, UNTESTED IDEA

## Research question

What can be established about public access to the NEA's 2021–2025 groundwater-monitoring report by reconciling the official 26 November 2026 announcement with the official procurement contract for its printed and electronic deliverables?

## Findings

### FACT — NEA announcement

The National Environmental Agency's announcement dated 26 November 2026 says its Geology Department prepared the report on 2021–2025 freshwater groundwater monitoring and observation-network development, together with a nitrate-vulnerability field methodology. The announcement describes quantitative and qualitative groundwater assessment, automatic-monitoring-system operation, historical hydrogeological information processing/digitization and future network development. It does not publish sample-level results, a station table, a data dictionary or reuse terms.

Source: [NEA announcement](https://nea.gov.ge/ajs/News/3461).

### FACT — official procurement contract

The official public procurement portal exposes contract **T-100801**, tender **NAT260019441**, signed 9 October 2026. The nine-page contract specifies:

- 50 printed copies of the groundwater report, approximately 290 pages (±5), including two A3 maps;
- a final electronic PDF of the report with an interactive table of contents;
- 50 CD media items containing information supplied by the procuring authority (the exact CD inventory is not stated in the inspected text);
- 70 printed copies of the nitrate field-methodology booklet, approximately 50 pages (±2);
- a total contract value of GEL 4,200 excluding VAT;
- delivery within 20 calendar days after signing; the contract remains in force through 31 December 2026.

Sources: [official contract PDF](https://tenders.procurement.gov.ge/public/library/files.php?file=677451&mode=contract) and [official tender record](https://tenders.procurement.gov.ge/public/?go=704959&lang=ge).

The contract itself is publicly accessible. That does **not** mean the report PDF or CD contents are publicly accessible, nor that an open reuse licence exists.

### INFERENCE — chronology requiring reconciliation

Adding 20 calendar days to the 9 October 2026 signature date yields a computed contractual delivery date of **29 October 2026**. The NEA announcement is dated **26 November 2026**, 28 calendar days after that computed date.

This is a chronology discrepancy to investigate, **not evidence of late delivery or breach**. The actual completion date, any amendment/extension, delivery record and signed acceptance act were not inspected. The notice says the report and methodology were prepared; it does not state when they were completed or formally accepted.

## Evidence boundary

| Claim | Status |
|---|---|
| NEA announced report/methodology preparation on 26 Nov 2026 | FACT |
| Contract T-100801 requires printed and electronic deliverables | FACT |
| Computed 20-day date is 29 Oct 2026 | INFERENCE (date arithmetic) |
| Report was delivered late | NOT ESTABLISHED |
| Final PDF is publicly downloadable | NOT ESTABLISHED |
| CD contains the full report/data | NOT ESTABLISHED |
| Sample-level data and reuse licence are available | NOT ESTABLISHED |

## Methodology

1. Read the official NEA announcement and its linked procurement record.
2. Inspect all nine pages of the official contract PDF through the public procurement document reader.
3. Extract only contract number, tender number, dates, deliverable counts, format requirements and public document URLs.
4. Compute the calendar-day difference transparently; do not infer breach from the difference.
5. Keep the RAR archive, final PDF, CD contents, acceptance act, amendments and reuse rights as separate unresolved evidence items.

The web document reader parsed the PDF, but the raw PDF bytes were not downloaded in the execution environment; no SHA-256 is claimed.

## Privacy and publication boundary

The procurement PDF contains personal contact, bank and signature fields. None are reproduced in this public record. No supplier contact details, bank details, signatures, well-owner information, sample rows or precise coordinates are included.

## Next steps

Request from NEA the final interactive PDF or public inspection route, any contract amendment/extension, the signed acceptance/delivery act, exact CD inventory, file SHA-256, station/sample data dictionary and explicit reuse terms. Do not contact the supplier or ingest the report automatically.

## Limitations

- No report contents or numerical monitoring results were inspected.
- No delivery/acceptance record or contract amendment was found in this review.
- No archive hash, report hash, data dictionary or reuse licence is available.
- The chronology alone cannot establish contractual non-compliance.

## Reproducibility

The structured record and JSON Schema pin the facts, date arithmetic and evidence boundary. `tests/test_noema006_contract_timeline_reconciliation.py` validates the record and rejects any attempt to convert the chronology into a breach finding.
