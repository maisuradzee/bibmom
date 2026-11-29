# INFRA-001 Run104 — PR #429 current-Main ancestry and restore-assurance audit

**Snapshot:** 2026-11-30  
**Exact Main:** `b4fda23c3b1f2e5e8448f70341ae25cec6a949c3`  
**PR #429 head:** `0b2116c3c6109b398ac5ee450e8ae32dd79c5039`

## FACT — exact Git comparison

The GitHub compare endpoint reports:

- status: `diverged`;
- PR-only commits: 14 ahead;
- Main-only commits: 446 behind;
- merge base: `50aac5e905fcf09b13c433acd82824d56c5d9231`;
- changed files: 8;
- PR metadata: `mergeable=false`;
- submitted review objects: 0.

The previous Run103 comparison against Main `476a81b533dd2aa7ca14bb6a3deba50f35d75076` was 14 ahead / 422 behind. After the AquaSignal and NOEMA-005 Run104 merges, the current behind count is 446. This is a commit-distance comparison, not a conflict count.

## FACT — owner-side branch protection remains unverified in this run

The connected integration could not obtain a current owner-authorized live branch-protection/ruleset read-back. The Run102 read-back reported `protected=false`, zero rulesets and HTTP 403 from the detailed classic endpoint, but that observation is stale relative to current Main. HTTP 403 is an access limitation, not proof that settings are absent.

## REPRODUCED RESULT

The current Main/PR comparison was repeated against the exact SHAs above. The review-list endpoint returned zero submitted review objects. This does not exclude off-platform review.

## INFERENCE

The PR cannot be safely merged as-is: its branch is substantially behind and diverged, and it changes the backup manifest and restore implementation as well as portfolio/catalogue data. A conflict-safe, file-by-file reconciliation is required.

## HYPOTHESIS

A staged re-port of only the still-valid restore changes onto a fresh branch from current Main may be safer than rebasing the entire historical branch. This requires independent review and is not attempted here.

## UNTESTED IDEA

Create a clean-host restore drill with:
- signed manifest verification before restore;
- explicit key-management and decryption boundary checks;
- rollback/anti-replay validation;
- independent provider-retention evidence;
- restored database integrity checks;
- an auditable restore report that contains no secrets or private backup bytes.

## Decision

**Keep PR #429 open and unmerged.** No rebase, merge, branch-protection change, production restore or restore certification was performed.

## Required owner actions

1. Re-read live Main protection/rulesets in an owner-authorized session.
2. Enable PR-only Main protection and require the exact Quality CI check.
3. Obtain independent security review of the restore implementation.
4. Reconcile only the still-valid changes against current Main.
5. Complete a clean-host restore drill and verify external trust, key and anti-rollback boundaries.

## Limitations

- Zero submitted review objects is not evidence that no off-platform review occurred.
- No current branch-protection read-back is available.
- No production or private backup data was accessed.
- A signed manifest and staged SQLite checks do not prove ciphertext decryption, provider retention, key revocation, rollback resistance or disaster recovery.
