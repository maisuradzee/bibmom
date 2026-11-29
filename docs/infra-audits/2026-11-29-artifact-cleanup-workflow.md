# INFRA-001 — legacy artifact-cleanup workflow security review

- **Date:** 2026-11-29
- **Status:** preliminary engineering audit
- **Scope:** `.github/workflows/noema005-artifact-cleanup.yml`
- **Base commit:** `19ac766df15cb43c845d39a84715985af4fcfe0c`

## Finding

The original cleanup workflow requested `actions: write` and was triggered by both `pull_request` and `workflow_dispatch`. The script itself used six fixed run IDs and deleted only artifacts whose names began with the two NOEMA-005 legacy prefixes. However, a pull-request-triggered workflow that holds an artifact-write token creates an unnecessary privilege boundary: a same-repository PR that changes the workflow could cause modified workflow code to execute under the workflow's granted permissions, depending on repository token policy.

This audit does not claim that the repository currently permits every PR to receive a write token. The risk is the unnecessary coupling of a destructive permission to a PR event.

## Change

The cleanup workflow is now manual-only. The operator must supply the exact confirmation string `DELETE-LEGACY-ARTIFACTS`. Global workflow permissions are limited to `contents: read`; `actions: write` is scoped to the single cleanup job. The script still targets only the six fixed historical run IDs and the two existing artifact-name prefixes. It does not delete workflow runs, branches, source files or arbitrary artifacts.

The cleanup itself was **not executed** by this change.

## Static repository-wide workflow audit

At the base commit, 14 workflow files were inspected:

- all 14 declare explicit `permissions`;
- none use `pull_request_target` or `workflow_run`;
- none explicitly set `persist-credentials: true`;
- 13 workflows use version tags rather than full commit-SHA pinning for at least one action;
- one workflow (the legacy artifact cleanup) had `actions: write`; this PR narrows it to the manual cleanup job.

Version tags are a supply-chain update surface, not proof of compromise. Full-SHA pinning is a separate hardening task that should use verified upstream release commits and be reviewed independently.

## Validation

`tests/test_infra_artifact_cleanup_workflow.py` checks manual-only triggering, explicit confirmation, job-scoped write permission, the six fixed run IDs and the two artifact-name prefixes. The general Quality CI remains responsible for the repository-wide test suite and site/publication-boundary checks.

## Remaining limits

- Main branch protection is still a separate owner-controlled setting.
- The workflow's six historical run IDs must be revalidated before anyone manually runs cleanup.
- Full-SHA action pinning remains outstanding.
- This static audit does not replace a GitHub token-policy review or an independent security review.
