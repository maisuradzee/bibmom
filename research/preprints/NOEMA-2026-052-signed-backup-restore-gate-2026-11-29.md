# NOEMA-2026-052 — Signed backup restore and staged SQLite recovery

- **Study ID:** NOEMA-2026-052
- **Portfolio stream:** NOEMA-INFRA-001
- **Date:** 2026-11-29
- **Status:** preliminary engineering result; independent security review pending
- **Implementation:** `noema_core/backup_manifest.py`, `noema_core/verified_restore.py`
- **Tests:** `tests/test_signed_backup_restore.py`
- **Acceptance contract:** `docs/RESTORE_ATTESTATION_GATE.md`

## Research question

Can NOEMA compose exact-byte Ed25519 manifest verification, plaintext/ciphertext digest checks and a staged SQLite restore path so that local tampering, wrong keys, source-path substitution and accidental overwrite fail closed — without overstating what this proves about encrypted off-host disaster recovery?

## Human benefit

A recoverable, tamper-evident backup path can reduce the risk of losing research records, job state and audit history. The prototype is local and synthetic; no real research database, provider, private key or production archive was used.

## Evidence classification

### FACT

The current-Main implementation provides:
- `verify_signed_backup_manifest()`, which strictly parses the exact manifest bytes and verifies the detached Ed25519 signature against a caller-supplied trusted public-key mapping;
- `verify_backup_artifacts()`, which verifies the signed plaintext and ciphertext SHA-256 digests and byte lengths;
- `restore_from_signed_backup()`, which checks a conservative three-artifact temporary-storage budget, verifies both artifacts, and restores only the signed plaintext through the existing staged-byte SQLite restore path.

The original Draft PR #358 contained six commits on base `4c220f4208aa43a8075523476a9bc9d185cd2b51`. A reciprocal comparison showed that its four changed files had no overlap with the 220 intervening commits on Main. The change was therefore ported to a new current-Main branch while retaining the original PR head as a second Git parent. The new PR is #429.

### REPRODUCED RESULT

The new PR's exact-head Quality CI is the authoritative test result. The test suite uses synthetic ephemeral Ed25519 keys, a temporary SQLite database and synthetic ciphertext bytes. It exercises:
- successful signature and artifact verification followed by SQLite restore;
- wrong trusted key and modified manifest rejection before destination creation;
- plaintext and ciphertext tampering rejection;
- temporary-storage budget enforcement before artifact reads;
- source-path replacement after verification, proving the consumer uses staged verified bytes;
- no-overwrite behavior for an existing destination.

No provider, decryption service, key-management system, high-water authority or clean-host restore was used.

### INFERENCE

The wrapper provides a useful local integrity boundary: the SQLite consumer receives the same plaintext bytes whose digest and length were checked against signed metadata, rather than reopening a mutable source path. Run89 review found that signed queue/audit metadata was not yet cross-checked against the staged SQLite contents; the follow-up commit now compares queue_job_count, audit_event_count and audit_last_hash before destination creation and rejects unsupported database_schema_version values. A signed manifest and matching hashes still do not establish that the backup is newest, retained by a provider, decryptable, or recoverable on a clean host.

### HYPOTHESIS

Combining this local path with authenticated decryption into private staging, provider-signed object-version/retention evidence and an independently administered monotonic high-water checkpoint could form a defensible off-host restore workflow.

### UNTESTED IDEA

A clean-host restore drill with an independently provisioned trust anchor, an external high-water service, a real provider object-version/retention proof, approved RPO/RTO and independent recovery-owner attestation.

## Methodology

1. Review the current Main backup-manifest and verified-restore code.
2. Port the signed-restore entrypoint from Draft PR #358 onto current Main; no changed-file overlap was found across the intervening Main history.
3. Use temporary SQLite data and ephemeral Ed25519 keys; no production keys or data.
4. Verify exact manifest bytes, both artifact hashes/lengths, temporary-storage budget and staged restore behavior.
5. Run the repository's exact-head Quality CI before merge; keep the study Preliminary pending independent security review.

## Innovation: signed local restore entrypoint

The new `SignedBackupRestoreResult` returns the local snapshot and verified identifiers/digests. The entrypoint refuses invalid budgets, verifies the signed manifest, checks the plaintext/ciphertext artifacts, then passes the signed plaintext digest and length to the existing restore consumer.

**Important boundary:** the ciphertext is integrity-checked but is not decrypted or used as SQLite input. The caller must already provide the plaintext artifact. This is not yet an encrypted-backup restore pipeline.

## Limitations and risks

- No authenticated decryption is implemented.
- The trusted public-key mapping is supplied by the caller; key custody, rotation and revocation are not implemented.
- The signature does not prove freshness or newest-generation status.
- Provider object-version and immutable-retention evidence are not authenticated.
- There is no external monotonic high-water authority.
- No clean-host/offsite restore drill or approved RPO/RTO exists.
- The conservative 3x temporary-space budget is a resource bound, not secure erasure.
- The code and its tests do not constitute independent security certification.
- The signed manifest's queue_job_count, audit_event_count and audit_last_hash are now checked against the staged SQLite integrity report, but the trust anchor, freshness, provider retention and decryption boundaries remain outside this prototype.

## Next steps

1. Obtain independent security review of manifest parsing, trust-anchor provisioning and restore ordering.
2. Add an authenticated decryption adapter that decrypts only into private, bounded staging.
3. Integrate provider-authenticated object-version and retention evidence.
4. Implement an independently administered monotonic high-water authority and replay/rollback/freeze tests.
5. Run a clean-host restore drill with owner-approved RPO/RTO; keep the live database untouched until evidence is approved.
6. Repository owner must enable and read back PR-only Main protection; the connected integration cannot change these settings.

## References

1. IETF. (2017). *RFC 8032 — Edwards-Curve Digital Signature Algorithm (EdDSA).* https://www.rfc-editor.org/rfc/rfc8032.html.
2. SQLite. *Online Backup API.* https://www.sqlite.org/backup.html.
3. The Update Framework. (2026-10-08). *Specification v1.0.37.* https://theupdateframework.github.io/specification/v1.0.37/.
4. NOEMA. (2026-11-29). *Signed backup restore current-Main PR #429.* https://github.com/maisuradzee/bibmom/pull/429.

## Reproducibility

```bash
python -m unittest tests.test_signed_backup_restore -v
```

The tests are synthetic/local and do not demonstrate production disaster-recovery readiness.


## Run89 review correction — signed database metadata

The first code audit found that the signed manifest's database summary fields were authenticated as part of the manifest but not compared with the SQLite file being restored. The restore path now validates the staged, digest-verified SQLite file before destination creation and compares queue_job_count, audit_event_count and audit_last_hash with the signed manifest. It also rejects database_schema_version values not supported by the current restore implementation (version 1). A synthetic regression test mutates each field, re-signs the manifest with the ephemeral test key, and verifies that restoration fails before the destination exists. This closes the metadata-consistency gap but does not replace independent security review.
