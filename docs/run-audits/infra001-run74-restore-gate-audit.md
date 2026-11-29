# INFRA-001 — Run 74 signed-restore and governance audit

- Date: 2026-11-29
- Scope: public repository state, PR #358, restore trust boundaries
- Evidence status: FACT / CODE REVIEW / BLOCKER
- No secrets, private backup objects, keys, respondent data or customer records are included.

## Main-branch governance: still unprotected

Read-only GitHub API checks against the current Main snapshot:

- Main commit: `4b49703bc4a719861fd2fc9f2306e7b2becdaf1d`
- `GET /branches/main`: `protected=false`
- `GET /rulesets`: empty list
- `GET /branches/main/protection`: HTTP 403 to the connected integration; detailed rules cannot be read.
- Issue #362 remains open.

This is an observed governance gap. A passing PR workflow is not an enforced control while direct pushes remain possible. Only a repository owner can enable and read back the required ruleset with the current integration permissions.

## PR #358 — exact branch state

- PR: https://github.com/maisuradzee/bibmom/pull/358
- Head branch: `research/infra001-signed-restore-run71-2026-11-29`
- Head SHA: `a06f0088190c903878cb890f2db835ad480d86eb`
- Base snapshot when opened: `4c220f4208aa43a8075523476a9bc9d185cd2b51`
- Current Main: `4b49703bc4a719861fd2fc9f2306e7b2becdaf1d`
- Current comparison: **6 commits ahead / 7 behind; diverged**
- Review records: none
- Review threads: none
- Exact-head CI run `46198422353`: success, but it validates the old branch head, not a refreshed branch based on current Main.

**Decision:** do not merge PR #358 in this state. The branch must first be refreshed from current Main, retested on its new exact head SHA, and independently reviewed.

## Code-review findings

The proposed wrapper in `noema_core/verified_restore.py` explicitly states that it:

1. verifies the signed manifest against a caller-supplied trusted public key;
2. checks the plaintext and ciphertext artifact digests against the signed manifest;
3. sends the signed plaintext artifact through the lower-level private staging and re-verification path.

The same implementation explicitly states that it **does not decrypt ciphertext**. The ciphertext is integrity-checked but is not the SQLite restore input. This is acceptable as a verified-plaintext restore wrapper, but it is not an end-to-end encrypted restore pipeline.

The implementation also explicitly does not authenticate provider object versions or retention, prove freshness/newest-generation status, manage key revocation, or establish off-host disaster-recovery readiness.

The branch's integration tests cover useful local invariants, including existing-destination non-overwrite, bounded temporary-storage validation, cleanup of private staging files, and source-path replacement after verification. These tests do not establish clean-host recovery or external trust-anchor independence.

## Acceptance matrix

| Control | Current evidence | Status |
|---|---|---|
| Signed manifest verification against externally supplied trusted key | Implemented on PR #358 branch | Branch-only |
| Plaintext and ciphertext digest/length verification | Implemented on PR #358 branch | Branch-only |
| Re-verify exact bytes consumed by restore | Integration test on PR #358 branch | Branch-only |
| Existing destination is never overwritten | Integration test on PR #358 branch | Branch-only |
| Temporary staging cleanup and bounded local budget | Integration tests on PR #358 branch | Branch-only |
| Decrypt ciphertext as part of restore | Not implemented by wrapper | Blocked |
| Anti-rollback / newest-generation proof | Not implemented | Blocked |
| Key rotation and revocation lifecycle | Not implemented | Blocked |
| Provider object-version and retention proof | Not implemented | Blocked |
| Independent off-host trust anchor | Not demonstrated | Blocked |
| Clean-host restore with external keys and dependencies | Not demonstrated | Blocked |
| Main PR-only protection and required checks | Main reports unprotected; rulesets empty | Owner action |

## Required next steps

1. Repository owner completes Issue #362: require PRs and the exact NOEMA quality check, block force-push and deletion, define a narrow emergency bypass, then read back the enabled ruleset.
2. Refresh PR #358 onto current Main; do not merge the diverged head.
3. Add a separately tested decrypt-to-private-staging step if the intended claim is encrypted restore. Keep plaintext and ciphertext digests distinct.
4. Define a monotonic generation/high-water reference stored outside the backup provider and demonstrate replay rejection.
5. Define signing-key rotation, revocation and recovery procedures.
6. Perform a clean-host restore using only the documented external trust anchor and keys; record exact inputs and resulting database verification.
7. Obtain an independent security review before merge.

## Limitations

This is a static review of a public branch and repository metadata. No production backup was accessed, no private key was used, no restore was performed in a clean external environment, and no production disaster-recovery claim is made.


## Post-audit recheck after Run 74 feature merges

At the later portfolio check, Main had advanced to `211f6dfaa336fb950985b70dc384ac0df3394700`. A fresh comparison still reports PR #358 as diverged: 6 commits ahead and 26 behind, with merge base `4c220f4208aa43a8075523476a9bc9d185cd2b51`. The Main branch API still reports `protected=false`; the rulesets list remains empty. The detailed protection endpoint still returns HTTP 403 to the integration.

The earlier 6-ahead/7-behind figure above is retained as the initial audit snapshot, not the current comparison. PR #358 remains unmerged and must be refreshed before review or merge.
