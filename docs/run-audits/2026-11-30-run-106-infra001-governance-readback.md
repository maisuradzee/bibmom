# INFRA-001 — Run106 governance read-back

**Snapshot date:** 2026-11-30  
**Main SHA:** `7ae3652a7a9c881d9a298e01bb44b08e4a2fd4be`

## Main change-control state

The live GitHub repository metadata for `main` reports:

- `protected=false`;
- repository rulesets collection: empty (0 rulesets);
- the detailed classic branch-protection endpoint returned HTTP 403 `Resource not accessible by integration`.

The 403 is an integration permission boundary, not proof that classic protection settings are absent. The branch metadata and empty rulesets collection are recorded as separate observations. No protection setting was changed by this run.

## PR #429 — signed backup restore

Compared exact current Main SHA `7ae3652a7a9c881d9a298e01bb44b08e4a2fd4be` with PR head `0b2116c3c6109b398ac5ee450e8ae32dd79c5039`.

- Comparison: `diverged`
- PR-only commits: 14 ahead
- Main-only commits: 479 behind
- Merge base: `50aac5e905fcf09b13c433acd82824d56c5d9231`
- Changed files: 8
- GitHub mergeable: `false` (`mergeable_state=dirty`)
- Submitted review objects: 0
- Review comments: 0

The eight changed paths remain:

1. `.github/workflows/ci.yml`
2. `data/research-portfolio.json`
3. `data/research.json`
4. `docs/RESTORE_ATTESTATION_GATE.md`
5. `noema_core/backup_manifest.py`
6. `noema_core/verified_restore.py`
7. `research/preprints/NOEMA-2026-052-signed-backup-restore-gate-2026-11-29.md`
8. `tests/test_signed_backup_restore.py`

**Decision:** keep PR #429 open and unmerged. Do not rebase or merge this diverged branch automatically. It requires conflict-safe reconciliation, an independent security review, an externally provisioned trust-anchor and key-revocation design, authenticated decryption, provider object-version/retention evidence, external anti-rollback state, and a clean-host restore drill.

## Owner actions

Issue [#362](https://github.com/maisuradzee/bibmom/issues/362) remains the owner-action tracker. A repository owner should:

1. enable PR-only Main change control with a ruleset or equivalent branch protection;
2. require the exact successful NOEMA Quality CI check;
3. block force-push and branch deletion;
4. define a narrow, documented emergency bypass;
5. read back the effective settings after configuration.

## Evidence classification

- **FACT:** GitHub branch metadata reports `protected=false`; the rulesets collection is empty; PR #429's exact comparison and review list return the values above.
- **FACT:** the detailed classic protection endpoint returned HTTP 403 to this integration.
- **INFERENCE:** PR #429 is not safe to merge as-is because it is diverged and GitHub reports it unmergeable.
- **UNTESTED:** no owner-side configuration change, independent security review, production restore or clean-host recovery was performed.

## Safety boundary

No private backup, signing key, production database, secret or user data was accessed or committed. No repository settings were modified. The signed-manifest and staged-restore prototype is not a production disaster-recovery certification.
