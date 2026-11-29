# INFRA-001 — Run100 live governance read-back

- **Date:** 2026-11-29
- **Repository:** maisuradzee/bibmom (public)
- **Default branch:** main
- **Observed Main SHA:** `e6588407afdd0158e07325d85677628a648ca46c`
- **Method:** read-only GitHub repository, branch, ruleset, pull-request comparison, review and Actions API reads.

## FACT — Main change-control state

The public branch object for `main` reports:

- `protected=false`
- embedded `protection.enabled=false`
- required-status-check enforcement `off`
- required status-check contexts and checks are empty.

The repository rulesets endpoint returned an empty collection (`[]`).

These are direct API observations at the stated Main SHA/time. They do not establish whether a repository owner has changed a setting after this read-back.

## FACT — PR #429 ancestry and review state

PR #429 is open. Its head is `0b2116c3c6109b398ac5ee450e8ae32dd79c5039`.

The exact comparison against observed Main `e6588407afdd0158e07325d85677628a648ca46c` returned:

- status: `diverged`
- ahead: 14 commits
- behind: 275 commits
- merge base: `50aac5e905fcf09b13c433acd82824d56c5d9231`
- changed files: 8
- GitHub `mergeable=false`
- submitted review collection: empty (0 reviews).

The PR changes workflow, portfolio/catalogue, restore documentation, backup-manifest/restore implementation and tests. It must not be auto-rebased or merged as-is because its branch has diverged substantially and touches files that continued to evolve on Main.

## FACT — Main CI snapshot

For observed Main SHA `e6588407afdd0158e07325d85677628a648ca46c`:

- NOEMA quality checks run [46298472118](https://github.com/maisuradzee/bibmom/actions/runs/46298472118): success.
- AquaSignal WRP cross-format reproduction run [46298472063](https://github.com/maisuradzee/bibmom/actions/runs/46298472063): success.
- GitHub Pages deployment run [46298472036](https://github.com/maisuradzee/bibmom/actions/runs/46298472036): success.

A successful CI/deployment does not compensate for missing branch protection.

## Limitations

- The detailed classic branch-protection endpoint returned HTTP 403 to the connected integration. The readable branch object and rulesets collection are the evidence available here.
- This is not a security certification of the backup/restore code.
- No backup, restore, key, secret, database, private data or production state was read or modified.
- No restore drill, ciphertext decryption, provider-retention proof, key revocation or independent anti-rollback test was performed.

## Required owner actions

1. Create a repository ruleset targeting `main`.
2. Require changes through pull requests; prevent direct pushes.
3. Require the exact successful Quality CI check (verify the check-run context in GitHub).
4. Block force-push and branch deletion.
5. Define a narrow, documented emergency bypass.
6. Obtain an independent security review of a reconciled current-head restore change.
7. Read back the ruleset and branch APIs after configuration and record the exact state.

## Outcome

**Owner blocked.** No settings were changed. PR #429 remains open and unmerged. The live read-back is also recorded in Issue #362; this file preserves the dated evidence in the repository.