# NOEMA-2026-086 — INFRA-001 Run119 live governance read-back

- **თარიღი:** 2026-11-30
- **სტატუსი:** Preliminary
- **კვლევითი ნაკადი:** INFRA-001
- **მტკიცებულების სტატუსი:** FACT at capture time; frozen read-back reproduction
- **Main SHA at capture:** `6f67885d333bb9d778746e695d77357d01e00f08`

## საკვლევი კითხვა

Can the public repository's Main protection state and the two long-lived backup/restore PRs be described from the connected GitHub API without overstating inaccessible protection details or encouraging unsafe merges?

## მიგნება

At the captured Main SHA, GitHub branch metadata reported `protected=false`, required status-check enforcement `off`, and an empty repository-rulesets response. The classic branch-protection endpoint returned HTTP 403 with “Resource not accessible by integration”; its detailed configuration therefore remains unknown.

- PR #429 (Signed Backup Restore): open, 14 commits ahead / 1,154 behind, diverged, `mergeable=false`, 8 changed files, 0 submitted reviews.
- PR #358 (Ridge/NOEMA backup and restore governance): open and draft, 6 ahead / 1,375 behind, diverged, `mergeable=false`, 4 changed files, 0 submitted reviews.

Neither PR was rebased, force-pushed, merged or certified as a working restore. These are a point-in-time comparison counts against the exact Main SHA above.

## მტკიცებულების ეტიკეტები

- **FACT:** branch metadata, repository rulesets response, PR metadata, compare-commit responses and review lists returned the values frozen in the JSON snapshot.
- **REPRODUCED RESULT:** the closed schema and local validator reproduce the frozen read-back without network access.
- **INFERENCE:** merging either branch without an independent history/security review would be unsafe because both are diverged and currently unmergeable.
- **HYPOTHESIS:** Main protection may be absent rather than merely inaccessible; the 403 prevents a definitive statement about the detailed classic-protection configuration.
- **UNTESTED IDEA:** add a separate clean-host restore and anti-rollback harness that validates signed manifest, object digests, restore isolation and recovery-point selection.

## მეთოდოლოგია

1. Read `branches/main` metadata and the repository `rulesets` endpoint.
2. Read `branches/main/protection`; preserve the exact 403 rather than infer hidden settings.
3. Compare each PR head SHA against the captured Main SHA.
4. Read PR state, mergeability, draft status, changed-file count and submitted reviews.
5. Freeze the read-back with a closed schema and no secrets, backup payloads or signing-key material.

## შეზღუდვები

- This is a point-in-time GitHub API read-back, not a continuous monitor.
- The connected integration cannot read detailed classic branch-protection settings (HTTP 403).
- Ahead/behind counts change whenever Main or a PR branch advances.
- No backup bytes, signing keys, restore logs or private artifacts were accessed.
- No restore, anti-rollback or cryptographic key-rotation test was executed.
- The repository remains public; all committed data are metadata-only.

## შემდეგი ნაბიჯი

The repository owner should enable PR-only Main protection, require Quality CI, disable force-push/branch deletion, commission an independent security review of PR #429 and run a clean-host restore/anti-rollback test before any backup/restore merge.

## წყარო

GitHub repository API, repository `maisuradzee/bibmom`, branch Main and PR #429/#358; captured 2026-11-30. This read-back is not an independent security review.
