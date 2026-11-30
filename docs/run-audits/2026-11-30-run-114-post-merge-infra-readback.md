# Run114 post-merge INFRA-001 read-back — 2026-11-30

## Scope

After PR #527 merged, Main advanced to `27b9b9e6269789197f1309fb024c706739b8252c`. Re-read PR #429 and PR #87 from GitHub and recomputed each compare against this exact Main SHA. No write was made to either legacy PR.

## Current read-back

| Field | PR #429 — Signed Backup Restore | PR #87 — legacy NOEMA-005 |
|---|---|---|
| State | Open, unmerged | Open, unmerged |
| Head SHA | `0b2116c3c6109b398ac5ee450e8ae32dd79c5039` | `87b4253bac196714e1637226df427a9afafc9fd3` |
| PR base SHA | `50aac5e905fcf09b13c433acd82824d56c5d9231` | `b97b30de2c4a25127c81f3ca601203104f9421fd` |
| Commits / files | 14 / 8 | 31 / 22 |
| Submitted reviews | 0 | 0 |
| Ahead / behind current Main | 14 / 951 | 25 / 1,747 |
| Compare status | Diverged | Diverged |
| Mergeability | `false` / dirty | `false` / dirty |
| Decision | Do not merge or rebase | Do not merge or rebase |

Follow-up direct `GET /pulls` reads returned `mergeable=false` and `mergeable_state=dirty` for both PRs. The earlier `null`/`unknown` response was transient and is retained only as the initial observation, not the current state.\n\nThe compare merge-base SHA for PR #429 is `50aac5e905fcf09b13c433acd82824d56c5d9231`; for PR #87 it is `8a69e6d91a6151f61ace784e1d3161833ce4c94b`.

## Main protection

- Main branch metadata: `protected=false`.
- Repository rulesets collection: 0.
- Classic protection endpoint: HTTP 403 for this integration.
- Do not interpret the 403 as evidence that protection exists; branch metadata and rulesets are separate observations.

## Evidence files

- `data/infra001/pr429-readback-post-merge-main-2026-11-30.json`
- `data/noema005/pr87-readback-post-merge-main-2026-11-30.json`
- `data/infra001/pr-readback-current-main.schema.json` (generalized to permit unknown mergeability and arbitrary pinned Main SHAs).

Historical pre-merge snapshots against Main `1d5df613e0c7bb510a2f2bb701cbd787d4058a79` remain unchanged and separately preserved.

## Decision and next steps

- PR #429: keep open/unmerged. Require owner/admin to enable PR-only Main protection and require Quality CI; obtain independent review of restore code, manifest verification, signing-key custody and anti-rollback; perform a clean-host restore only with authorized private assets in an isolated target.
- PR #87: keep open/unmerged. Do not merge/rebase the 1,747-behind branch. Review its 22-file diff and binary assets separately; extract only reviewed work to a clean branch based on current Main.
- No private backup, signing key, personal data or restricted dataset was accessed or added.
