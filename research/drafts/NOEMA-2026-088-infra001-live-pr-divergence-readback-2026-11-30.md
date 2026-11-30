# NOEMA-INFRA-001 — current Main divergence read-back for signed-restore PRs

- **ID:** NOEMA-2026-088
- **სტატუსი:** draft
- **თარიღი:** 2026-11-30
- **მტკიცებულების სტატუსი:** REPRODUCED RESULT | INFERENCE
- **თარიღი / ბოლო განახლება:** 2026-11-30
- **სფერო / გეოგრაფიული ფარგლები:** public GitHub repository metadata; maisuradzee/bibmom
- **ავტორი / მომზადების სისტემა:** NOEMA Research

## საკვლევი კითხვა

Do the open signed-backup restore PRs #429 and #358 remain safe to merge against the current Main commit, and what can be concluded from exact-head comparisons without assuming that mergeability implies currency?

## ადამიანური სარგებელი და პრიორიტეტი

- **ვის ეხმარება:** repository maintainers and users relying on reproducible research history and recoverable artifacts.
- **სავარაუდო მასშტაბი:** every contributor and every published research record in the repository.
- **გადაუდებლობა:** high before any backup/restore implementation is merged or used for recovery.
- **ზიანის/სარგებლის შესაძლო მექანიზმი:** merging stale restore code can reintroduce old workflow or data contracts; falsely treating a signed backup as current can permit rollback.
- **წარმატების საზომი:** exact Main/head/merge-base SHAs, ahead/behind counts, review count and merge decision are frozen and schema-validated; unknown protection settings remain null.

## მოკლე შეჯამება

Against Main SHA d33519eb03f1fd8a27d169709ae1172bfd3b9974, PR #429 is 14 commits ahead and 1,202 behind, diverged and unmergeable. PR #358 is 6 ahead and 1,423 behind, diverged; GitHub's mergeable flag was true, but that does not mean the branch is current. Both have zero submitted review submissions in the read-back. Current classic branch-protection and ruleset settings were not read in this run and remain unknown.

## მტკიცებულების ეტიკეტები

- **REPRODUCED RESULT:** GitHub returned the current Main SHA, both PR head SHAs, compare merge-base SHAs, ahead/behind counts, PR state/mergeability and submitted review lists. The frozen snapshot and reproducer validate those exact values.
- **FACT:** PR #358's mergeable=true value coexists with a comparison showing 1,423 commits behind current Main. Mergeability is not an up-to-date guarantee.
- **INFERENCE:** neither PR should be merged as-is; the changes require an explicit port/review on current Main and exact-head CI.
- **UNTESTED IDEA:** after owner-controlled protection settings are verified, create a new minimal restore PR from current Main rather than rebasing the historical branches.

## მონაცემთა წარმოშობა და საჭიროებები

- **მონაცემთა წყარო / მფლობელი:** GitHub repository and pull-request metadata.
- **ვერსია / პერიოდი / გეოგრაფიული დაფარვა:** exact read-back at 2026-11-30T14:18:02+04:00.
- **მიღების თარიღი და ნებართვა/ლიცენზია:** repository metadata; no backup payload or signing material accessed.
- **ფაილის SHA-256 / manifest:** frozen JSON snapshot validated against its closed JSON Schema.
- **კონფიდენციალურობა:** no private user data, backup bytes, keys or secrets are included.
- **ჯერ კიდევ საჭირო მონაცემები და ბლოკერები:** current branch-protection and repository-ruleset read-back under an owner-authorized identity; independent review of restore code; clean-host restore and anti-rollback evidence.

## შემოწმების მეთოდი

1. Read Main SHA from the current repository.
2. Read PR #429 and #358 state, head SHA, mergeability and changed-file metadata.
3. Compare each exact head SHA against the exact current Main SHA.
4. Read submitted review submissions.
5. Freeze the result in a closed JSON object; validate with Draft 2020-12 schema and deterministic semantic checks.
6. Do not infer current branch protection from a historical read or an inaccessible endpoint.

## შედეგები და ინტერპრეტაცია

| PR | Ahead | Behind | GitHub mergeable | Submitted reviews | Decision |
|---|---:|---:|---|---:|---|
| #429 | 14 | 1,202 | false | 0 | blocked |
| #358 | 6 | 1,423 | true | 0 | blocked |

The second row is intentionally important: mergeable=true can coexist with a highly stale/diverged branch. It must not be interpreted as approval or current-base alignment.

## შეზღუდვები და გაურკვევლობები

- This is a metadata audit, not a code-level cryptographic or restore review.
- Current classic branch-protection and ruleset settings were not read; no current enabled/disabled claim is made.
- No backup object, signature, private key, key-rotation state or restore operation was accessed.
- No PR was rebased, force-pushed, closed or merged.

## დასკვნა

The two historical restore PRs remain blocked against current Main. PR #429 is unmergeable; PR #358's mergeable flag does not overcome its 1,423-commit divergence. Protection settings remain unknown in this run. The safe next step is a fresh, narrowly scoped restore implementation on current Main, followed by independent review and a clean-host restore/anti-rollback drill.

## წყაროები

- https://github.com/maisuradzee/bibmom/commit/d33519eb03f1fd8a27d169709ae1172bfd3b9974
- https://github.com/maisuradzee/bibmom/pull/429
- https://github.com/maisuradzee/bibmom/pull/358

## ცვლილებების ისტორია

- 2026-11-30: Run120 exact-head PR divergence read-back frozen; no restore code or protection settings changed.

## შემდეგი ნაბიჯები

- Run the exact-head CI and frozen reproduction checks.
- Keep the research record in draft until independent review and the stated data requirements are satisfied.

## შემოწმების სტატუსი

- Draft completeness: being validated by repository CI.
- Empirical claims: no new physical-host result is claimed.
- Independent review: not yet recorded.
