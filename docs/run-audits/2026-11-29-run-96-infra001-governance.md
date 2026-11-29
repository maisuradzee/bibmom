# INFRA-001 Run96 governance audit — 2026-11-29

## Exact state read-back

The audit was performed against Main commit `8a428fd4b80f57f8946b8bcebe276fa1d9ae5a2a`.

| Check | Result | Evidence |
|---|---|---|
| `GET /branches/main` | `protected=false` | Direct branch metadata read |
| Repository rulesets collection | Empty array (0 rulesets) | Direct API read |
| Classic protection detail endpoint | HTTP 403 | Integration access limitation; not used as a substitute for the branch/rulesets read |
| PR #429 state | Open, not draft, mergeable=false | Direct PR read |
| PR #429 head | `0b2116c3c6109b398ac5ee450e8ae32dd79c5039` | Direct PR read |
| PR #429 base | `50aac5e905fcf09b13c433acd82824d56c5d9231` | Direct PR read |
| Reciprocal compare (Main base, PR head) | 14 ahead / 176 behind; diverged | GitHub compare API |
| Merge base | `50aac5e905fcf09b13c433acd82824d56c5d9231` | GitHub compare API |
| Changed files | 8, including portfolio/catalog and restore implementation | GitHub compare API |
| Submitted independent reviews | 0 | PR review list |

## Assessment

- **FACT:** the branch metadata endpoint reports Main `protected=false`; the repository rulesets endpoint returned an empty array.
- **FACT:** PR #429 is 14 commits ahead and 176 commits behind current Main, diverged, and GitHub reports `mergeable=false`.
- **FACT:** the classic protection detail endpoint returned HTTP 403 to this integration. That response is an access limitation, not evidence about the detailed classic protection configuration.
- **INFERENCE:** PR #429 is stale and must not be merged or auto-rebased as-is. It overlaps current portfolio/catalog and restore implementation files.
- **NOT VERIFIED:** no independent security review, production decryption pipeline, provider retention/version proof, anti-rollback high-water authority, key revocation, or clean-host disaster-recovery drill has been completed.

## Actions taken

- Read repository and PR metadata only.
- No branch-protection setting, ruleset, secret, backup, production database or restore target was changed.
- No history was rewritten and no restore was executed.

## Owner action required

1. Enable a Main ruleset requiring pull requests and the required NOEMA Quality CI check.
2. Prohibit force-push and branch deletion; document a narrowly scoped emergency bypass.
3. Read back the configured rules and verify the required check name against a successful run.
4. Decide whether PR #429 remains active. If so, reconcile its eight changed files against current Main in a new branch, preserve intervening Main work, rerun all exact-head checks and obtain independent security review before merge consideration.
5. Complete a clean-host restore drill using independently provisioned trust anchors, authenticated decryption, provider-authenticated object version/retention evidence and an external anti-rollback authority.

This audit records current repository state; it is not a security certification.