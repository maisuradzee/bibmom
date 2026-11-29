# INFRA-001 Run104 post-merge PR #429 comparison

**Snapshot date:** 2026-11-30  
**Main:** `c4506de40cb33c8096549c49902b06bc9b1e2338`  
**PR #429 head:** `0b2116c3c6109b398ac5ee450e8ae32dd79c5039`

## FACT

After PRs #486, #487 and #488 merged, the exact Main-to-PR comparison is:

- 14 commits ahead / 453 behind;
- diverged;
- merge base `50aac5e905fcf09b13c433acd82824d56c5d9231`;
- 8 changed files;
- GitHub reports `mergeable=false`;
- the review-list endpoint returned zero submitted review objects.

The PR #488 audit was correctly pinned to its own pre-merge Main `b4fda23c3b1f2e5e8448f70341ae25cec6a949c3` and recorded 14 ahead / 446 behind. This post-merge snapshot is a separate read-back, not a rewrite of that historical observation.

## REPRODUCED RESULT

The exact compare was repeated after PR #488 merged. The behind count increased from 446 to 453 as Main advanced. Commit distance is not a conflict count.

## Branch-protection evidence boundary

The Run102 `protected=false` observation is last-known and stale. The current integration cannot obtain an owner-authorized live branch-protection/ruleset read-back. HTTP 403 is an access limitation, not proof that protection settings are absent.

## INFERENCE

PR #429 should remain open and unmerged until a fresh Main-based reconciliation, independent security review and clean-host restore drill are completed.

## HYPOTHESIS

Only the still-valid backup/restore changes may be safely re-ported onto a fresh Main-based branch, with a new review and explicit conflict resolution.

## UNTESTED IDEA

A clean-host restore drill should verify signed-manifest trust, decryption/key boundaries, anti-rollback, provider retention, restored database integrity and a secret-free attestation report.

## Decision

**Keep PR #429 open and unmerged.** No rebase, merge, branch-protection mutation, production restore or restore certification was performed.
