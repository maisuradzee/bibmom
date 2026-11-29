# NOEMA-007 — local transactional aggregate-release ledger prototype

## Purpose

The NOEMA-007 warning-to-action research stream may eventually need to publish repeated aggregates about overlapping communities, locations or time windows. A per-release minimum cell-size check is not a cumulative disclosure guarantee. This prototype adds a fail-closed, local transaction gate that allows at most one distinct release batch for a trusted protected-population family.

It is deliberately a metadata ledger, not a differential-privacy implementation and not a production publication service.

## Transaction contract

The caller submits:
- opaque `batch_id`;
- stable `protected_population_family_id` assigned by a trusted planner;
- SHA-256 digests for source snapshot, query definition, cohort definition, output and approval reference;
- optional UTC commit timestamp.

The ledger:
1. validates bounded opaque identifiers and lowercase SHA-256 digests;
2. begins a SQLite `BEGIN IMMEDIATE` write transaction;
3. treats an exact retry of the same batch metadata as idempotent;
4. rejects a changed payload under an existing batch ID;
5. rejects any distinct batch already committed for the same protected population family;
6. commits metadata only; the caller must not publish until the commit result is accepted.

SQLite documents that only one simultaneous write transaction is allowed and that `BEGIN IMMEDIATE` starts a write transaction immediately (or returns `SQLITE_BUSY`). The unique constraint on the family ID remains the final local invariant.

## Data minimization

The table stores only opaque IDs, digests and a timestamp. It stores no raw cohort membership, row-level data, names, contact details, coordinates, event records or aggregate values.

## Tested properties

- first commit succeeds;
- exact retry is idempotent;
- changed content under the same batch ID is blocked;
- a distinct batch for the same family is blocked;
- eight concurrent thread submissions for one family produce exactly one commit and seven blocked attempts;
- unrelated family IDs can commit independently;
- malformed digests, non-opaque identifiers and non-UTC timestamps fail closed;
- exported metadata conforms to the closed JSON Schema.

## Security and privacy limitations

- The family ID is caller-supplied. The ledger cannot detect overlapping cohorts if the planner assigns different family IDs to overlapping populations or windows.
- The approval digest is only a reference hash; it does not verify a signature, identity, authority or approval policy.
- This ledger does not implement differential privacy, a privacy budget, noise addition, query sensitivity analysis, complementary suppression or a full release-history attack simulator.
- A local SQLite file is not a distributed consensus system. The prototype has no anti-rollback, trusted timestamp, remote attestation, signed append-only log or independent backup/restore validation.
- The caller is responsible for withholding publication on any ledger error and for coupling the commit to the publication workflow safely.
- One-release-per-family is intentionally conservative and may block legitimate repeat reporting. A future design must define a reviewed family/overlap model and release policy before relaxing it.

## Status

Preliminary engineering prototype. Synthetic tests only. No Georgian participant, incident, warning, location or community data was loaded. Not approved for production use.

## References

- NIST SP 800-188 (2023), *De-Identifying Government Datasets: Techniques and Governance*: https://doi.org/10.6028/NIST.SP.800-188
- NIST SP 800-226 (2025), *Guidelines for Evaluating Differential Privacy Guarantees*: https://doi.org/10.6028/NIST.SP.800-226
- Dinur, I. & Nissim, K. (2003), *Revealing information while preserving privacy*, PODS '03: https://doi.org/10.1145/773153.773173
- SQLite, *Transaction Control*: https://www.sqlite.org/lang_transaction.html
