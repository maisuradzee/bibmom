# AquaSignal — NFA 2026 sample-execution and denominator gate

- **ID:** NOEMA-2026-038
- **Status:** preliminary
- **Evidence status:** FACT, INFERENCE, HYPOTHESIS, UNTESTED IDEA
- **Date / last updated:** 2026-11-29
- **Scope:** Georgia; National Food Agency 2026 State Control Programme; planned drinking-water and bottled-water sample counts
- **Research stream:** NOEMA-2026-006

## Research question

Can a privacy-safe sample-execution ledger prevent planned programme quantities from being misused as observed or analyte-specific compliance denominators, while preserving distinct water matrices and the chain from collection through reporting?

## Human benefit and priority

- **Who benefits:** water-quality analysts, regulators, researchers, operators and communities that rely on correctly interpreted drinking-water monitoring statistics.
- **Potential scale:** national programme reporting; no population impact or contamination prevalence is estimated.
- **Urgency:** high because planned 2026 programme counts can be mistaken for completed testing when annual results are discussed.
- **Success measure:** the system never treats a plan target as an observed denominator; every downstream count is traceable to an upstream stage; bottled-water and other drinking-water matrices remain separate.

## Summary

**FACT.** The retrieved NFA 2026 State Control Programme for Food Safety describes 550 base drinking-water samples, calculated as 1.5 × 365 = 547.5 and rounded to 550, plus approximately 200 additional bottled-water samples. The reported planned total is 750. The extract says data on the quantity of produced packaged drinking-water are unavailable; it does not establish that volume monitoring is not planned or never performed. It does not provide actual collected, received, valid, tested or reported counts.

**FACT.** The source document's publication date is not stated in the retrieved extract. The official PDF was retrieved through the web reader on 2026-11-29 and the relevant planning lines (PDF pp. 34–35) were inspected. No byte-level source digest is claimed.

**INFERENCE.** A plan count cannot serve as the denominator for a parameter-specific non-compliance percentage. A valid denominator must match the water matrix, analyte, analytical method/version and reporting period, and must represent valid tested samples rather than planned quantities.

**HYPOTHESIS.** A typed execution ledger with monotone stages (collected → received → valid → tested → reported) will reduce denominator substitution and make missing execution evidence explicit.

## Evidence labels

- **FACT:** the NFA planning extract reports the 550 + approximately 200 = 750 planned quantities and a statement that production-volume data for packaged drinking-water were unavailable.
- **INFERENCE:** a planned programme total is not a sample-level or analyte-level denominator.
- **HYPOTHESIS:** explicit execution-stage provenance will reduce accidental use of planned counts in compliance reporting.
- **UNTESTED IDEA:** ingest an authorised, de-identified execution export and calculate parameter-specific descriptive shares only after its data dictionary and QA/QC rules are reviewed.

## Software validation (not a research evidence class)

Synthetic unit tests validate schema closure, plan/execution separation, matrix separation, monotone count progression and denominator rejection. They validate software behaviour only; they do not reproduce agency sampling and are not a REPRODUCED RESULT under `docs/RESEARCH_STANDARD.md`.

## Method

1. Read the NFA 2026 State Control Programme extract already recorded in the repository.
2. Preserve the source's fixed base count (550) and approximate bottled-water estimate (200) as separate groups.
3. Represent actual execution counts as unknown until a source-specific record is retrieved.
4. Validate collected, received, valid, tested and reported counts as a monotone chain; downstream counts require their preceding stage.
5. Require a valid tested-sample denominator for the same analyte and water matrix before calculating a descriptive sample share.
6. Keep the public record free of sample-level rows, business identifiers, personal data and exact sampling locations.

## Innovation

The prototype is `noema_core/aquasignal_sampling_execution.py`. The descriptive-rate helper requires an opaque evidence reference and a 64-character source SHA-256 for the caller-supplied denominator snapshot; it validates their format but does not fetch or authenticate the source file or laboratory QA/QC.

It exposes:
- `validate_sampling_execution_record()` — closed metadata and provenance validation;
- `assess_sampling_execution()` — strongest execution stage present, without turning unknown into zero;
- `calculate_noncompliance_percentage()` — a descriptive sample share that rejects planned-sample denominators and requires the same-analyte/matrix valid-tested basis.

The current snapshot is `data/noema-006/nfa-2026-sampling-execution-snapshot-2026-11-29.json`. It is deliberately `plan_only_no_execution_evidence`; this means execution counts were not retrieved for this snapshot, not that sampling did not occur.

## Results

- Planned base drinking-water group: 550 (fixed plan count).
- Additional bottled-water group: approximately 200 (estimate).
- Reported total planned count: 750.
- Actual collected/received/valid/tested/reported counts: unknown/not retrieved.
- No non-compliance percentage is calculated.
- Synthetic regression tests exercise invalid denominator, count-order and matrix-mismatch cases.

## Sources

1. National Food Agency of Georgia. *2026 State Control Programme for Food Safety*. Official document: https://www.nfa.gov.ge/Ge/Files/ViewFile/8866 . Accessed 2026-11-29. Primary programme source; publication date not stated in the retrieved extract.
2. Legislative Herald of Georgia. Government Decree No.447/2026, 15 September 2026, Article 3(2)(a): https://matsne.gov.ge/ka/document/view/7000572 . Accessed 2026-11-29. Primary legal source for the separate annual state water-resources monitoring-plan submission deadline; it does not supply NFA sample execution counts.

## Limitations

- No actual NFA 2026 sample collection, receipt, validity, testing or publication counts were retrieved.
- The approximate 200 bottled-water count is not an exact observed sample count.
- No sample-level data, locations, business identifiers or private records are stored.
- The function computes a descriptive share only; it does not determine regulatory compliance or potability.
- Laboratory method, standard version, detection/reporting limits and QA/QC must be checked before any real-data comparison.
- The denominator helper validates caller-supplied provenance identifiers and digest format only; it does not independently authenticate the source file or verify laboratory QA/QC.
- Independent laboratory/statistical review and authorised execution data remain required.

## Conclusion

The prototype makes the plan/execution boundary explicit and refuses to use the 750 planned quantity as a parameter-specific denominator. It is a preliminary data-governance and analysis-control result, not a finding about actual 2026 sampling completion or water safety.
