# INFRA-001 — Run123 PR divergence read-back

**Observed:** 2026-11-30 12:38:57 UTC  
**Main:** `eef9b6c8bbe2606af7b02241f356b469603a84fb`

## Current restore PRs

| PR | Head | Ahead | Behind | Compare | GitHub mergeable | Draft | Reviews |
|---|---|---:|---:|---|---|---|---:|
| [#429](https://github.com/maisuradzee/bibmom/pull/429) | `0b2116c3c6109b398ac5ee450e8ae32dd79c5039` | 14 | 1,266 | diverged | false | no | 0 |
| [#358](https://github.com/maisuradzee/bibmom/pull/358) | `a06f0088190c903878cb890f2db835ad480d86eb` | 6 | 1,487 | diverged | true | yes | 0 |

Both comparisons were made against the exact Main SHA above. PR #429's merge base is `50aac5e905fcf09b13c433acd82824d56c5d9231`; PR #358's merge base is `4c220f4208aa43a8075523476a9bc9d185cd2b51`.

**Decision: hold both PRs unmerged.** A GitHub `mergeable=true` flag for draft PR #358 is not equivalent to being current with Main; the compare endpoint reports 1,487 Main-only commits. PR #429 is also diverged and GitHub reports mergeable=false. Neither has a submitted review object. Do not auto-rebase or restore from either branch.

## Governance boundary

The connected GitHub actions available in this run did not expose branch-protection or repository-ruleset read endpoints. Their current state is therefore **not observed**, not "disabled" and not "enabled". The owner should inspect the live settings directly, require PR-only changes and the exact NOEMA Quality CI check, and block force-push and branch deletion.

## Method and limitations

- Re-read repository default branch and exact latest Main commit.
- Compared each PR head to `main` using GitHub's compare endpoint.
- Read submitted PR reviews separately; both lists were empty.
- Preserved the GitHub `mergeable` boolean and Draft state without treating either as a freshness or safety certificate.
- No PR was rebased, merged, force-pushed or restored. No backup payload, signing key or database was accessed.
- This is a point-in-time public metadata audit, not a restore security certification or continuous monitor.

Frozen result: `data/infra001/run123-pr429-pr358-readback-2026-11-30.json`  
Reproducer: `python scripts/reproduce_infra001_run123_pr_readback.py --check`
