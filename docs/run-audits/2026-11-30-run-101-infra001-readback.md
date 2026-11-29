# INFRA-001 — Run101 live repository protection and restore-PR read-back

- **Snapshot date:** 2026-11-30
- **Main SHA:** `b045dc3e4832bfb57df80a4371a86c774afaf61b`
- **Scope:** public GitHub API read-back only; no configuration mutation.

## Main branch protection

The live branch endpoint returned:

- `protected=false`
- `required_status_checks.enforcement_level=off`
- `required_status_checks.contexts=[]`
- `required_status_checks.checks=[]`

The repository rulesets collection returned an empty array. This confirms that the PR-only convention is not currently enforced by a repository ruleset in this read-back.

## PR #429 — signed backup restore

- **PR head:** `0b2116c3c6109b398ac5ee450e8ae32dd79c5039`
- **Base:** `main`
- **Main-only commits:** 303
- **PR-only commits:** 14
- **Merge base:** `50aac5e905fcf09b13c433acd82824d56c5d9231`
- **Comparison:** `diverged`
- **GitHub mergeable:** `false`
- **Submitted reviews:** 0 (reviews endpoint returned an empty array)
- **Changed files:** 8

PR #429 was not rebased, merged, force-updated or closed. Its branch changes backup-manifest verification, staged SQLite restore, CI assertions, portfolio/catalogue metadata and a preliminary research note. Because Main has continued to evolve by 303 commits since the merge base, a blind merge or automatic rebase is not safe.

## Security interpretation

The signed local restore prototype may establish integrity of caller-supplied manifest/artifact bytes under its test assumptions. It does not, by itself, prove:

- encryption/decryption correctness or key custody;
- provider object retention/version immutability;
- anti-rollback or freshness against a trusted external high-water mark;
- key revocation and recovery-owner procedures;
- clean-host disaster recovery or independent operational readiness.

No production backup, database, provider bucket, key or private archive was accessed.

## Required owner actions

1. Enable PR-only protection for `main`.
2. Require the exact successful NOEMA Quality CI check exposed by GitHub.
3. Block force-push and branch deletion.
4. Define a narrow, documented emergency bypass.
5. Arrange an independent security review of the exact PR #429 head.
6. Reconcile the restore changes against current Main without discarding intervening work.
7. Run a clean-host restore drill using separately provisioned keys and a documented recovery owner.

## Evidence status

- **FACT:** API read-back shows Main unprotected, required checks off, and no repository rulesets.
- **FACT:** PR #429 is diverged 14 ahead / 303 behind and GitHub reports it unmergeable.
- **FACT:** no submitted review was returned by the PR reviews endpoint.
- **INFERENCE:** the current restore branch is not safe to merge as-is.
- **UNTESTED IDEA:** independent clean-host recovery drill after the owner-side governance controls and review are complete.

This is a point-in-time governance audit, not a security certification.