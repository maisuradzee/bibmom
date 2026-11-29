# INFRA-001 — post-merge live read-back, 2026-11-30

- **Main SHA:** `b2bbd487deb4b2dc2c5547986733a12a5fb4314b`
- **Main protected:** `false`
- **Required status checks:** enforcement `off`; contexts/checks empty.
- **Repository rulesets:** empty array.

## PR #429

- Head: `0b2116c3c6109b398ac5ee450e8ae32dd79c5039`
- Main-only commits: **336**
- PR-only commits: **14**
- Merge base: `50aac5e905fcf09b13c433acd82824d56c5d9231`
- Compare status: `diverged`
- GitHub mergeable: `false`
- Submitted reviews: **0**

The earlier Run101 snapshot recorded 303 commits behind before subsequent merges. This post-merge read-back supersedes that number for the current Main SHA; the earlier value remains a valid historical observation.

## Decision

Do not merge, rebase or force-update PR #429 in this run. The owner must enable Main protection, require the exact Quality CI check, prevent force-push/deletion, define emergency bypass and arrange an independent security review. A clean-host restore drill with separately provisioned recovery keys remains required.

No production backup, database, provider bucket, key or private archive was accessed. This is a point-in-time governance audit, not a security certification.
