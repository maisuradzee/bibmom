# NOEMA-2026-077 — საქართველოს 112-ის SMS/ვიდეოზარის სერვისი: საგანგებო კონტაქტი და ადრეული გაფრთხილების არხის გამიჯვნა

- **Date:** 2026-11-30
- **Status:** Preliminary; not independently peer-reviewed
- **Research stream:** NOEMA-2026-007
- **Pillars:** DISCOVERY / RESEARCH / INNOVATION
- **Evidence snapshot:** data/noema-007/georgia-112-emergency-contact-scope-2026-11-30.json

## Research question

Can a public-safety contact service be represented without confusing a person-initiated request for emergency assistance with an authority-to-public early-warning distribution event?

## Human benefit and priority

A correct channel taxonomy prevents early-warning coverage metrics from overstating the number of people who received a warning. It also helps keep accessible emergency-contact options visible without presenting them as substitutes for official warning dissemination. The likely benefit is high for measurement integrity and accessibility planning; no direct health or mortality effect is estimated.

## FACT — official 112 service description

The Public Safety Command Center 112's undated communication-channel page states that deaf and hard-of-hearing people can contact 112 by SMS or video call in emergencies; the service is free, nationwide and available 24/7, and prior registration is required: https://112.gov.ge/?page_id=272.

The 112 Annual Report 2024 (pp. 1–2; published in April 2025) describes the centre as receiving emergency calls nationwide and routing them to medical emergency, police, and fire/rescue services. It describes the SMS/video service for deaf and hard-of-hearing people as free, nationwide and 24/7. The 112 Georgia app is described as providing silent alarm, chat with a call-taker, voice call and video call (the latter for deaf and hard-of-hearing people); GPS coordinates may be shared during a conversation when GPS is activated. The report records 13,907 app downloads during 2024 and more than 88,500 cumulative downloads since launch: https://112.gov.ge/wp-content/uploads/2025/04/Annual-report-2024-2.pdf.

## INFERENCE — service purpose is not warning distribution

The cited SMS/video function is described as an individual contacting an emergency service. It is therefore not evidence of an authority-to-affected-public broadcast channel and must not be counted as a mass-warning delivery or human warning receipt. This classification is limited to the described service; it does not assert that 112 has no other warning-related functions.

The app download counts are reach/installation metrics only. They do not establish unique active users, warning receipt, message comprehension, feasible protective action, or emergency response outcomes.

## REPRODUCED RESULT — fail-closed channel-scope contract

A closed JSON record, schema, validator and frozen-result reproducer were added. The validator requires the cited SMS/video service to remain emergency_contact, individual_to_emergency_service, user-initiated, prior-registration-required, and explicitly not a mass-warning service. It rejects direction reversal, mass-warning reclassification, missing registration requirements, and unapproved personal fields. The deterministic result sets both warning-delivery and human-warning-receipt counts to false.

Reproduce:

```bash
python scripts/reproduce_noema007_112_channel_scope.py
python -m unittest discover -s tests -p 'test_noema007_112_channel_scope.py' -v
```

This is a software-contract reproduction over public metadata, not a test of the production 112 service or its live delivery performance.

## HYPOTHESIS

Separating service_purpose, direction, and warning_receipt_semantics across all NOEMA-007 channel records will reduce metric conflation and improve the validity of warning-to-action assessments.

## UNTESTED IDEA

A later authorised, user-centred assessment could test whether people in at-risk areas can receive, understand and act on official warnings through accessible formats, while separately evaluating 112 emergency-contact readiness. It must not send test warnings through public emergency infrastructure without formal authorisation.

## Methodology and limitations

- Primary-source review of the official 112 communication-channel page and the 2024 annual report.
- Facts are limited to the exact functions and dates described by those sources.
- The service page is undated; the annual report is historical (2024 reporting year, published 2025-04).
- No registration counts, call/SMS/video response-time logs, delivery telemetry, disability-group survey, user testing or personal records were accessed.
- The app's download totals cannot be treated as unique active users or warning coverage.
- No integration with 112, NEA or any emergency system was built or attempted.
- No independent peer review has been completed.

## Conclusion

The cited 112 SMS/video service is an important accessible, user-initiated emergency-contact route. It is not evidence of a mass-warning distribution channel. NOEMA-007 should preserve that distinction in its channel taxonomy and denominators.
