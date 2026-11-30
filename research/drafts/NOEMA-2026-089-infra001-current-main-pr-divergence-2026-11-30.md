# NOEMA-INFRA-001 — current Main divergence and governance read-back

- **ID:** NOEMA-2026-089
- **სტატუსი:** draft
- **თარიღი:** 2026-11-30
- **მტკიცებულების სტატუსი:** FACT | REPRODUCED RESULT | INFERENCE | UNTESTED IDEA
- **სფერო:** public GitHub metadata for `maisuradzee/bibmom`
- **კვლევის მიზანი:** determine whether historical signed-backup restore PRs can be safely treated as current against the exact Main head.

## მოკლე შეჯამება

At Main SHA `d553c9e0fa367bc7b15f9db2322ce08e81137cee`, PR #429 is 14 commits ahead and 1,210 behind, diverged and unmergeable. PR #358 is 6 ahead and 1,431 behind, diverged; GitHub reports `mergeable=true` for #358 despite the large behind count. Both have zero submitted review submissions. Main branch metadata reports `protected=false`, required-status-check enforcement `off`, and the repository rulesets collection is empty. The detailed classic protection endpoint returned HTTP 403, so hidden protection fields are not inferred.

## მტკიცებულების ეტიკეტები

- **FACT:** GitHub branch metadata for Main reports `protected=false` and required-status-check enforcement `off`; the repository rulesets collection returned an empty array.
- **FACT:** the classic branch-protection detail endpoint returned HTTP 403 to the connected integration. This limits detail; it does not reverse the branch metadata read-back.
- **REPRODUCED RESULT:** exact-head comparisons against Main SHA `d553c9e0fa367bc7b15f9db2322ce08e81137cee` report PR #429 at 14 ahead / 1,210 behind and PR #358 at 6 ahead / 1,431 behind. Submitted review lists were empty for both.
- **FACT:** PR #358's `mergeable=true` coexists with 1,431 commits behind current Main.
- **INFERENCE:** neither PR is safe to merge as-is. Mergeability is not freshness, security approval or restore readiness.
- **UNTESTED IDEA:** port only reviewed restore components onto a fresh current-Main branch, then obtain independent cryptographic review and perform clean-host restore and anti-rollback tests.

## საკვლევი კითხვა

Do PR #429 and PR #358 remain current and safe to merge against the exact current Main SHA, considering divergence, submitted reviews, mergeability and repository protection evidence?

## ადამიანური სარგებელი და პრიორიტეტი

- **ვის ეხმარება:** repository maintainers and all users depending on research-history integrity and recoverable artifacts.
- **მასშტაბი:** the full public research repository and its contributors.
- **გადაუდებლობა:** high before any restore implementation is merged or used operationally.
- **სარგებლის მექანიზმი:** prevents stale restore logic from being mistaken for current, reviewed recovery code.

## შემოწმების მეთოდი

1. Read the exact Main branch SHA and branch metadata.
2. Read the open PR metadata, exact head SHAs, mergeability, commit/file counts and submitted review lists.
3. Compare each PR head against that exact Main SHA.
4. Read the repository rulesets collection; attempt the detailed classic protection endpoint and record its access failure.
5. Freeze the metadata and reproduce the semantic merge gate from the JSON snapshot.

## შედეგები

| PR | Ahead | Behind | GitHub mergeable | Reviews | Decision |
|---|---:|---:|---|---:|---|
| #429 | 14 | 1,210 | false | 0 | blocked |
| #358 | 6 | 1,431 | true | 0 | blocked |

The #358 row is a required counterexample: a positive mergeability calculation must not override branch staleness or missing review.

## შეზღუდვები

- This is a metadata audit, not a source-code cryptographic review.
- The classic protection detail endpoint is inaccessible to this integration; no unobserved settings are claimed.
- No backup payload, signing key, provider object-version metadata or restore target was accessed.
- No PR was rebased, force-pushed, merged or restore-certified.
- GitHub mergeability can be transient and may change after new commits.

## შემდეგი ნაბიჯები

- Keep PR #429 and #358 unmerged.
- Enable PR-only Main protection and required Quality CI through an owner-authorized repository administration session.
- Port only independently reviewed restore components onto current Main.
- Obtain independent security review of key provisioning, revocation and rollback protection.
- Run a clean-host restore and anti-rollback drill with synthetic fixtures before any production-readiness claim.

## წყაროები

- Main branch: https://github.com/maisuradzee/bibmom/tree/main
- PR #429: https://github.com/maisuradzee/bibmom/pull/429
- PR #358: https://github.com/maisuradzee/bibmom/pull/358
- GitHub compare API: https://api.github.com/repos/maisuradzee/bibmom/compare/d553c9e0fa367bc7b15f9db2322ce08e81137cee...0b2116c3c6109b398ac5ee450e8ae32dd79c5039
- GitHub compare API: https://api.github.com/repos/maisuradzee/bibmom/compare/d553c9e0fa367bc7b15f9db2322ce08e81137cee...a06f0088190c903878cb890f2db835ad480d86eb

## კონფიდენციალურობა

No personal data, secrets, backup bytes, signing material or operational database content is included.


## შემოწმების სტატუსი

- Frozen snapshot and closed Draft 2020-12 schema are committed on a research branch.
- Exact-head comparison values are reproduced by the committed script and mutation tests.
- Independent security review and clean-host restore/anti-rollback test remain outstanding.
- This draft is not peer-reviewed and does not certify backup or restore readiness.
