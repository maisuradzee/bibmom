# NOEMA-2026-025 — Decree 447/2026 biota and bottom-sediment transition evidence

- **Date:** 2026-11-28
- **Status:** preliminary; documentary legal review plus metadata-only prototype
- **Stream:** AquaSignal / NOEMA-2026-006
- **Research question:** How can NOEMA track the separate statutory transition for monitoring substances requiring biota and bottom-sediment assessment without confusing it with the 2026 annual-plan deadline, inventing a substance/site list, or treating environmental matrices as drinking-water compliance evidence?

## Evidence classification

- **FACT:** Government Decree No. 447 of 15 September 2026, Article 7(3), provides for phased introduction of priority-substance monitoring in biota and bottom sediment; until full introduction, chemical-status assessment may mainly use water-column monitoring.
- **FACT:** Article 7(4) requires monitoring in biota and bottom-sediment matrices for substances requiring those matrices to begin no later than 1 January 2028.
- **FACT:** Article 7(5) requires the National Environmental Agency to prepare a programme specifying the priority substances, monitoring locations, analytical methods, laboratory requirements and frequencies.
- **INFERENCE:** The five programme elements and the actual start of monitoring are separate evidence objects. A published programme does not by itself prove that field monitoring has started.
- **UNTESTED IDEA:** AquaSignal may later compare programme scope with basin-specific pressure and matrix suitability after the official programme and authorized data become available.

## Method

The official Matsne HTML text was inspected directly, including Articles 7(3)-(5). No annex-specific frequencies or substance lists are transcribed into this record. A closed JSON Schema and validator model five independent programme elements plus a separate monitoring-start milestone. Each evidence status is one of not_verified, reported, document_reviewed or authority_confirmed; reviewed states require a source hash, and authority-confirmed states require a named authority.

## Synthetic validation

The frozen 2026-11-28 snapshot records all five programme elements and the monitoring-start milestone as not_verified. The evaluator returns programme_evidence_not_verified and statutory_start_deadline_upcoming. It never emits legal compliance, site selection, substance selection or drinking-water safety.

## Limitations

No Agency programme, site list, substance list, laboratory method, frequency table or monitoring-event evidence was retrieved. The record contains no sample-level data or exact coordinates. Independent environmental-chemistry and legal review is required before any programme-level conclusion. This is not a Published finding.

## Sources

1. Legislative Herald of Georgia, Government Decree No. 447 (2026-09-15), Articles 7(3)-(5): https://matsne.gov.ge/ka/document/view/7000572
