# NOEMA-007 — cumulative aggregate release ledger prototype

- **ID:** NOEMA-2026-039
- **Research stream:** NOEMA-2026-007
- **Date:** 2026-11-29
- **Status:** preliminary
- **Evidence status:** FACT, INFERENCE, SOFTWARE_VALIDATION, HYPOTHESIS, UNTESTED_IDEA
- **Scope:** local metadata-only prototype; synthetic test fixtures; no Georgian operational data

## Research question

Can a minimal local transaction ledger prevent two distinct aggregate batches for the same trusted protected-population family from being committed concurrently or sequentially, while allowing exact retries to be idempotent?

## Human benefit and risk

The intended benefit is to reduce accidental cumulative disclosure when public early-warning or community-impact dashboards publish repeated aggregates about overlapping populations. The prototype does not prove that a real Georgian dataset is safe to release.

## FACT — external guidance

NIST SP 800-188 (final, September 2023) advises agencies to evaluate release goals and disclosure risks, choose a data-sharing model, and use governance and measurable risk assessment rather than assuming that simple identifier masking is sufficient.

NIST SP 800-226 (final, March 2025) describes differential privacy as a mathematical framework for quantifying privacy loss and highlights implementation hazards. The ledger below is not differential privacy and makes no formal privacy guarantee.

Dinur and Nissim (PODS 2003) demonstrate reconstruction risks from repeated subset-sum query answers under their stated model. This motivates considering a release history, but the paper does not directly evaluate NOEMA or Georgian data.

SQLite documentation states that only one write transaction can be active at a time and that `BEGIN IMMEDIATE` starts a write transaction immediately, potentially returning `SQLITE_BUSY` if another writer is active.

## INFERENCE

A minimum cell-size check applied independently to each release does not, by itself, account for information revealed by differences between multiple overlapping releases. A durable release history is therefore a necessary governance component, although not sufficient for privacy.

## INNOVATION — prototype

Added `noema_core/noema007_release_ledger.py` and a closed JSON Schema for metadata records.

The local SQLite prototype uses:
- `BEGIN IMMEDIATE`;
- primary key on batch ID;
- unique constraint on protected population family ID;
- SHA-256 references for source, query, cohort, output and approval reference;
- idempotent exact retry;
- fail-closed rejection of changed or distinct releases for the same family.

It stores metadata digests only and never stores raw cohort rows or participant attributes.

## SOFTWARE_VALIDATION — synthetic tests

Six unit tests passed locally:
1. first commit and idempotent retry;
2. distinct batch for same family rejected;
3. same batch ID with changed metadata rejected;
4. malformed digests, identifiers and timestamps rejected;
5. eight concurrent thread submissions for one family yield exactly one commit and seven blocked attempts;
6. unrelated families can commit independently.

This is software contract validation, not a real-data privacy evaluation or independent security review.

## HYPOTHESIS

If a trusted planner assigns stable family IDs to every population/time-window overlap class, a one-distinct-batch-per-family rule can prevent a narrow class of repeated-release differencing events. This depends critically on the planner's correctness.

## UNTESTED_IDEA

A reviewed overlap graph plus a differential-privacy accountant may permit useful repeated releases without the blanket one-release-per-family restriction. Neither component is implemented here.

## Limitations

- Stable family IDs are caller-supplied; overlapping cohorts with different IDs can bypass the rule.
- Approval-reference digest is not a signature and does not authenticate an approver.
- No DP, privacy budget, sensitivity analysis, noise, complementary suppression or query-family inference is implemented.
- Local SQLite is not distributed consensus and has no anti-rollback or independently verified backup/restore.
- No production publication path is wired to this prototype.
- No actual Georgian early-warning, community, location, participant or incident data was used.
- Independent privacy/security review has not been completed.

## References

- NIST SP 800-188 (2023): https://doi.org/10.6028/NIST.SP.800-188
- NIST SP 800-226 (2025): https://doi.org/10.6028/NIST.SP.800-226
- Dinur & Nissim (2003): https://doi.org/10.1145/773153.773173
- SQLite transactions: https://www.sqlite.org/lang_transaction.html

This record remains preliminary and is not approved for production use.
