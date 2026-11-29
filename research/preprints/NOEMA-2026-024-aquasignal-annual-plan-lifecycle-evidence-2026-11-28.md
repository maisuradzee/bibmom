# AquaSignal — annual water-monitoring-plan lifecycle evidence

- **ID:** NOEMA-2026-024
- **Status:** preliminary
- **Evidence status:** FACT, INFERENCE, HYPOTHESIS, UNTESTED IDEA
- **Date / last updated:** 2026-11-29
- **Scope:** Georgia, national state water-resources monitoring plan; environmental-water monitoring, not potable-network compliance
- **Research stream:** NOEMA-2026-006

## Research question

Can a metadata-only evidence contract keep statutory plan submission, ministerial approval, public release, implementation and access to monitoring data as independent, auditable milestones, without inferring compliance from a missing public file or from a neighbouring milestone?

## Human benefit and priority

- **Who benefits:** water-monitoring agencies, public-information users, researchers, water operators and communities that depend on trustworthy monitoring records.
- **Potential scale:** national monitoring-plan governance; no measured population impact is claimed.
- **Urgency:** high near the statutory 1 December annual submission deadline.
- **Success measure:** no milestone is inferred from another; missing evidence remains unknown; each reviewed document has a stable opaque reference and source digest; no legal-compliance verdict is emitted.

## Summary

**FACT.** Government Decree №447/2026 Article 3(2)(a) requires the National Environmental Agency to prepare the annual State Water Resources Monitoring Plan and submit it to the Minister for approval no later than 1 December. Article 3(2)(b)-(c) separately addresses standardized storage and public access subject to applicable data-protection and confidentiality rules. The reviewed text does not specify a 1 December public-release deadline.

**FACT.** Article 4 requires representative, risk-based monitoring and standardized methods/indices that support comparison over time; it also requires documented background indicators and methods. Articles 5–6 define the state monitoring system, programmes and plan contents. Article 7 contains transitional rules, including the groundwater-body designation and water-balance prerequisites.

**FACT.** Matsne lists an official Annex attachment, `447-დან.docx`, with a reported size of 46,049 bytes. The official download endpoint returned an unsupported `application/msword` payload to the available reader; the bytes were not retrieved and no SHA-256 was calculated. No Annex-specific sampling frequency is operationalized here.

**INFERENCE.** A missing public plan cannot establish that the NEA did not submit the plan to the Minister, because submission and public release are distinct events.

**INFERENCE.** Approval, publication, implementation and public data access also require separate evidence. An approved or published plan is not proof that planned sampling was executed.

## Evidence labels

- **FACT:** Decree №447/2026, Articles 3(2), 4, 5, 6 and 7, as published by Matsne.
- **INFERENCE:** the absence of a public copy does not prove non-submission or non-compliance.
- **HYPOTHESIS:** explicit milestone separation will reduce false claims about submission, approval, publication or implementation.
- **UNTESTED IDEA:** ingest an officially published plan and compare its monitoring programmes, water-body coverage, analytes, methods and frequencies with subsequent aggregate execution evidence.

## Software validation (not a research evidence class)

The synthetic unit tests exercise contract logic, date boundaries, evidence requirements and privacy fail-closed behaviour. They are software tests only; they do not reproduce an agency submission or legal outcome and do not qualify as a REPRODUCED RESULT under `docs/RESEARCH_STANDARD.md`.

## Method

1. Review the official Matsne HTML for Government Decree №447/2026.
2. Extract only the legal milestones explicitly stated in the reviewed main text.
3. Keep the official Annex attachment as `not_retrieved`; do not substitute the secondary Legali transcription for the primary payload.
4. Implement a closed metadata contract with five independent stages: submission, ministerial approval, public release, implementation and monitoring-data access.
5. Validate date, evidence-reference, source-digest and privacy constraints with synthetic fixtures.
6. Return only milestone evidence states and submission timing. Never calculate legal compliance.

## Innovation

The prototype is `noema_core/annual_plan_lifecycle.py`. It requires separate evidence for each milestone and distinguishes `not_verified`, `reported`, `document_reviewed` and `authority_confirmed`. Document-reviewed and authority-confirmed states require a source SHA-256; authority-confirmed also requires the authority name.

The evaluator reports a submission as upcoming, due today, deadline-passed-but-unverified, reported on time or reported after the deadline. It never concludes legal compliance, never invents a public-release deadline and never infers implementation from publication.

## Results

- Synthetic fixture as of 2026-11-28: submission status `upcoming`.
- Submission, approval, publication, implementation and data-access states all remain `not_verified`.
- A reported approval does not imply submission or publication.
- A reviewed publication does not imply implementation or data access.
- A past deadline without evidence remains `deadline_passed_status_unverified`, not a legal breach finding.
- No official submission receipt, approval instrument, public plan, execution log or monitoring dataset was verified in this run.

## Sources

1. Legislative Herald of Georgia. Government Decree №447, 15 September 2026, registration code 400000000.10.003.025997. Official HTML: https://matsne.gov.ge/ka/document/view/7000572 . Accessed 2026-11-28. Primary legal source.
2. Legislative Herald of Georgia. Official attachment `447-დან.docx`, listed on the Decree №447 page; official download endpoint https://matsne.gov.ge/ka/document/download/7000572/0/1 . Reported size 46,049 bytes; available reader could not retrieve the `application/msword` payload. No file hash or content claim is made.
3. National Environmental Agency. 26 November 2026 announcement that the 2021–2025 groundwater monitoring report and nitrate-risk field methodology were prepared: https://nea.gov.ge/ajs/News/3461 . This announcement is not evidence of the annual 2027 state monitoring plan's submission or approval.
4. Legali.ge. Secondary transcription of Decree №447 and its Annex: https://legali.ge/law/7000572/ . Accessed 2026-11-28. Secondary only; not used to encode Annex-specific operational schedules.

## Limitations

- The 2027 plan has not been verified as submitted, approved, published or implemented in this snapshot; the statutory submission deadline is 2026-12-01 and has not yet passed as of the snapshot date.
- No public-release deadline is specified by the reviewed Article 3(2)(a).
- The official Annex payload is not retrieved or hashed; secondary transcription must not be treated as primary evidence.
- The prototype validates caller-supplied metadata only. It does not authenticate government signatures, verify a source URL, fetch documents or determine legal compliance.
- No station coordinates, private well records, laboratory rows, personal data or credentials are included.
- Independent Georgian legal review and an authorised agency source are still required.

## Conclusion

The primary legal text supports a submission-to-Minister deadline, not an inferred public-release deadline. The lifecycle prototype preserves five distinct evidence states and fails closed when evidence is absent or incomplete. This is a preliminary governance/control design, not a finding that the 2027 plan was or was not submitted.

## Run 78 refresh — 2026-11-29

**FACT.** Rechecked the official Matsne page for Government Decree №447/2026 and the current NEA public news/search pages. Article 3(2)(a) still sets the annual plan submission-to-Minister deadline at 1 December. No official 2027 plan document or submission receipt was verified in the public sources checked during this run.

**INFERENCE.** The 2026-11-29 deadline snapshot remains `upcoming`. A missing public plan or receipt does not establish that the NEA failed to submit it; submission and public release are separate milestones.

**Software validation (not a research result).** The deterministic deadline classifier returns `upcoming` for 2026-11-29 against 2026-12-01. The new dated snapshot is `data/noema-006/annual-plan-deadline-status-2026-11-29.json`; it retains `submission_evidence_status=not_verified` and `legal_compliance_conclusion=not_assessed`.

The official Annex DOCX remains listed but was not downloaded or inspected. No SHA-256, Annex-specific frequency or operational schedule is claimed.

## Change history

- 2026-11-28: initial preliminary lifecycle contract and synthetic validation.
- 2026-11-29: rechecked the official legal page and public NEA pages; added a dated pre-deadline status snapshot. No submission, approval, publication or implementation event is inferred.
