# INFRA-001 — Run103 current-Main audit of PR #429

- **Date:** 2026-11-30
- **Main SHA after PR #484:** `b7733454a6bf963263e530b233206d780749c877`
- **PR:** [#429 — Signed Backup Restore](https://github.com/maisuradzee/bibmom/pull/429)
- **Decision:** keep open and unmerged

## FACT — exact Git comparison after PR #484

The current Main SHA was compared with the exact PR head:

- Main: `b7733454a6bf963263e530b233206d780749c877`
- PR head: `0b2116c3c6109b398ac5ee450e8ae32dd79c5039`
- Merge base: `50aac5e905fcf09b13c433acd82824d56c5d9231`
- PR-only commits: 14 ahead
- Main-only commits: 406 behind
- Comparison: diverged
- Changed files: 8
- GitHub PR metadata: `mergeable=false`
- Submitted review objects: 0

The PR changes the CI workflow, research portfolio/catalogue, restore gate documentation, backup manifest and verified-restore implementation, and adds a restore test suite.

## FACT — protection evidence boundary

The first Run103 comparison was taken after PR #483 but before PR #484: Main `8909810806593c7c0234242ae8ce7f880a8c2194`, 14 ahead / 399 behind. After PR #484 merged, Main advanced to `b7733454a6bf963263e530b233206d780749c877` and the same PR head is now 14 ahead / 406 behind. Both comparisons share merge base `50aac5e905fcf09b13c433acd82824d56c5d9231`.

The last recorded owner-side read-back is from Run102 at Main `6b572915b9058c9b48818b17d3f8c39f25d26289`. It reported `protected=false` and an empty rulesets collection; the detailed classic protection endpoint returned HTTP 403 to the connected integration.

The current integration run can list branch names but does not expose an owner-authorized live protection read-back. Therefore the Run102 setting is **last-known**, not a newly verified current setting. No claim is made that protection is still disabled or has been enabled since that read-back.

## INFERENCE — merge safety

PR #429 is not a safe merge candidate as-is. It is substantially behind current Main, diverged, unmergeable, and has no submitted review objects. It modifies security-sensitive restore and repository-control files. A green check on the old PR head would not resolve the ancestry or review problem.

## UNTESTED IDEA — restore assurance

A signed manifest, artifact digest checks and staged SQLite consistency tests are useful controls, but they do not by themselves prove:

- ciphertext decryption and key recovery;
- provider retention and immutable-version availability;
- key revocation and compromise response;
- external trust-anchor protection;
- anti-rollback/high-water enforcement across clean hosts;
- clean-host disaster recovery and operator handover.

No production restore, clean-host drill or independent security certification was performed in this run.

## Required owner and reviewer actions

1. Re-read Main branch protection and repository rulesets with repository-owner permissions.
2. Require PR-only changes, exact NOEMA Quality CI, no force-push and no branch deletion.
3. Obtain an independent security review of the exact selected restore head.
4. Reconcile the restore changes against current Main without discarding intervening work.
5. Verify external trust, key recovery/revocation, anti-rollback and provider retention.
6. Run a clean-host restore drill using non-production synthetic artifacts.
7. Keep PR #429 open and unmerged until the evidence above is complete.

## Machine-readable record

- Snapshot: `data/infra-001/run103-pr429-audit.json` (post-PR #484 Main; previous comparison retained in previous_comparisons)
- Schema: `data/infra-001/run103-pr429-audit.schema.json`
- Regression tests: `tests/test_infra001_run103_pr429_audit.py`

## Evidence classes

- **FACT:** exact SHA comparison, PR metadata, review-list result and last recorded Run102 protection read-back.
- **REPRODUCED RESULT:** schema and synthetic audit-contract tests.
- **INFERENCE:** merge safety assessment based on divergence and security-sensitive file scope.
- **HYPOTHESIS:** reconciliation may be possible without discarding work, but requires a fresh conflict analysis.
- **UNTESTED IDEA:** clean-host restore and external anti-rollback assurance until actually performed.
