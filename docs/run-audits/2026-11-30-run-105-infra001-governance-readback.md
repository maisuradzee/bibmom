# NOEMA INFRA-001 — Run105 live governance and deployment read-back

**Snapshot date:** 2026-11-30  
**Exact Main:** `fe14700adc022dcec0cedbc31ab5585c1ab1a978`

## Main branch protection — direct live read-back

The current GitHub branch metadata response for `GET /repos/maisuradzee/bibmom/branches/main` reports:

- `protected=false`
- `protection.enabled=false`
- required status-check enforcement: `off`
- required contexts/checks: empty

The current repository rulesets collection is an empty array (**0 rulesets**). The separate detailed classic branch-protection endpoint returns HTTP 403 to this integration. That access limitation does not negate the direct branch metadata result. No repository setting was changed.

**Conclusion:** Main currently has no effective branch-protection/ruleset gate visible in the direct read-back. The owner must enable PR-only change control, require the exact NOEMA Quality CI check, block force-push and deletion, and define a narrowly scoped emergency bypass.

## PR #429 — Signed Backup Restore

Exact comparison against Main `fe14700adc022dcec0cedbc31ab5585c1ab1a978`:

| Field | Current value |
|---|---:|
| PR head | `0b2116c3c6109b398ac5ee450e8ae32dd79c5039` |
| Merge base | `50aac5e905fcf09b13c433acd82824d56c5d9231` |
| PR-only commits | 14 |
| Main-only commits | 478 |
| Changed files | 8 |
| GitHub comparison | diverged |
| GitHub mergeable | false |
| Submitted review objects | 0 |
| PR state | open, unmerged |

No rebase, merge or production restore was attempted. The branch's restore implementation changes still require independent security review, conflict-safe reconciliation, external trust/anti-rollback design and a clean-host restore drill.

**Decision:** keep PR #429 open and unmerged.

## Corrected post-merge Pages evidence

Run104's status text said that no post-merge Pages deployment had been verified. That statement was incomplete: subsequent workflow reads verified Pages deployment on the Run104 Main and again on the final Run105 Main SHA:

- Quality CI run [46323628781](https://github.com/maisuradzee/bibmom/actions/runs/46323628781): success.
- WRP cross-format reproduction run [46323629006](https://github.com/maisuradzee/bibmom/actions/runs/46323629006): success.
- GitHub Pages deployment run [46323628751](https://github.com/maisuradzee/bibmom/actions/runs/46323628751): success.
- Both Pages jobs, `build` and `deploy`, completed successfully on `fe14700adc022dcec0cedbc31ab5585c1ab1a978`.

Therefore the portal deployment **is verified for this exact Main SHA**. This corrects the Run104 deployment statement; it does not change the independent protection or PR #429 findings.

## Evidence classes

- **FACT:** GitHub branch metadata, rulesets response, PR metadata, workflow-run and job conclusions.
- **REPRODUCED RESULT:** exact commit comparison and workflow-run-to-SHA matching.
- **INFERENCE:** PR-only review and required checks are not enforced by the current Main protection metadata.
- **HYPOTHESIS:** an owner-configured ruleset with required CI and independent recovery review would reduce accidental or unsafe Main changes.
- **UNTESTED IDEA:** a separately administered restore trust domain with immutable retention, external monotonic high-water state and a permissioned clean-host drill.

## Limitations and safety

- Detailed classic protection endpoint: HTTP 403 to this integration; direct branch metadata and rulesets read-backs are preserved separately.
- Zero submitted review objects does not prove that no off-platform review occurred.
- No private backup, production database, signing key or personal data was accessed.
- No branch-protection setting was mutated.

## Next actions

1. Repository owner: enable and verify Main PR-only ruleset and required Quality CI.
2. Obtain independent security review of PR #429's exact current head.
3. Reconcile only still-valid restore changes on a fresh branch from current Main.
4. Complete a clean-host restore drill with external trust anchors, key lifecycle and anti-rollback verification.


## Final Run105 read-back after PR #494 and #495

- Exact Main: `fe14700adc022dcec0cedbc31ab5585c1ab1a978`.
- PR #429: 14 ahead / 478 behind, diverged, 8 changed files, `mergeable=false`, 0 submitted review objects.
- Main branch metadata still reports `protected=false`, `protection.enabled=false`, required checks enforcement `off`, and 0 repository rulesets.
- Exact-Main Quality CI [46323628781](https://github.com/maisuradzee/bibmom/actions/runs/46323628781) succeeded; WRP reproduction [46323629006](https://github.com/maisuradzee/bibmom/actions/runs/46323629006) succeeded; Pages build+deploy [46323628751](https://github.com/maisuradzee/bibmom/actions/runs/46323628751) succeeded.
- The final Quality CI ran 1,553 tests successfully with 1 optional MPFR skip.
