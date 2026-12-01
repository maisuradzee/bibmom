# NOEMA — cited-source link monitoring

## Purpose

This monitor checks whether the public URLs already cited in `data/research.json` respond to a lightweight HTTP HEAD request. It is an endpoint-availability signal for maintenance triage, not a research-quality or source-truth score. It separately reports how recently NOEMA recorded each citation as accessed; that is an internal review-age measure, not the publisher's content-update date.

At the 2026-12-01 catalogue snapshot, the inventory contained 81 studies, 376 source citations, 255 unique URLs and 68 unique hosts. Duplicate citations are checked once and remain linked to all research IDs that cite the URL.

## Schedule and execution

The GitHub Actions workflow `.github/workflows/noema-source-link-audit.yml` is configured for every Monday at 06:17 UTC and also supports manual `workflow_dispatch`.

- One HEAD request per unique cited URL.
- Maximum four concurrent requests.
- Minimum 0.5-second spacing between requests to the same host.
- Eight-second request timeout.
- At most five redirects; HTTPS-to-HTTP redirects are blocked.
- Initial URLs and redirect destinations resolving to loopback, private, link-local, reserved or otherwise non-global IP addresses are blocked before a request is sent.
- DNS is checked before connecting; because the standard HTTP client resolves the hostname again when opening the connection, this is a conservative preflight rather than a full DNS-pinning guarantee. The workflow has no application credentials and does not contact any source using an authenticated session.
- No cookies, credentials, API keys, query-based crawling, GET requests or response-body downloads.
- URLs containing credential-like query parameters (for example `token`, `api_key`, `signature` or `password`) and non-standard ports are rejected before network access.
- The JSON report is uploaded as a workflow artifact for 90 days and summarized in the workflow run.
- Citation review-age buckets are calculated from each catalogue source's `accessed_at` date and the audit date: 0–30, 31–90, 91–180, over 180 days, missing and future.
- Report contract: `data/noema-source-link-audit.schema.json`; CI validates the report shape with the pinned JSON Schema 2020-12 validator.

The schedule only becomes active after this workflow is merged into the repository's default branch. A successful pull-request test does not enable the schedule.

The `accessed_at` buckets are operational reminders, not publication gates:

| Bucket | Meaning |
|---|---|
| 0–30 days | NOEMA recorded a recent source access |
| 31–90 days | Recheck may be appropriate during the next relevant research update |
| 91–180 days | Review is due before treating the citation as recently rechecked |
| Over 180 days | Recheck the source before relying on it for a current claim |
| Missing / future | Correct the catalogue's access-date metadata |

At the 2026-12-01 catalogue snapshot, all 376 source citations had an `accessed_at` date within the prior 30 days; none was missing or future-dated. This says only when NOEMA recorded its last access, not when the publisher last changed the content.

## Result interpretation

| Result | Meaning | Required treatment |
|---|---|---|
| `reachable` | Endpoint returned HTTP 2xx to HEAD | URL responded; source content is not verified |
| `access_limited` | Endpoint returned 401 or 403 | Inconclusive; do not call the source missing |
| `head_unsupported` | Endpoint returned 405 or 501 | Inconclusive; server may disallow HEAD |
| `not_found` | Endpoint returned 404 or 410 | Review canonical URL and publisher page manually |
| `rate_limited` | Endpoint returned 429 | Retry on a later scheduled run; do not intensify requests |
| `server_error` | Endpoint returned HTTP 5xx | Likely transient; recheck before any source change |
| `timeout`, `tls_error`, `dns_error`, `connection_error` | Network or transport check did not complete | Inconclusive; inspect a later run or manual browser access |
| `unsafe_destination` | Host resolved to a non-public network address | Blocked before the HTTP request; review the source URL |
| `redirect_blocked` | Redirect attempted to downgrade HTTPS to HTTP or use an unsafe destination | Review the publisher's canonical HTTPS URL |

The workflow succeeds when the audit completes and writes a report, even when individual links need review. It must not silently modify the catalogue or remove sources based on one network observation.

## Evidence and safety boundaries

This monitor does **not**:

- download or archive publisher content;
- determine whether a cited claim is correct, current or still supported;
- prove a source is unavailable when it blocks HEAD or returns 401/403;
- verify licence, copyright, permission to reuse, or permission to republish;
- treat a valid DOI or GitHub URL as an independent source when it points to another version;
- automatically change research status, publication eligibility, conclusions or source citations.
- infer source-content freshness or validity from an `accessed_at` date; it only measures when NOEMA last recorded its source access.

Every `not_found`, repeated transport error or unexpected redirect must be reviewed against the publisher's own page and the relevant research record. Source-content and evidence review remain separate human/reproducibility gates.

## Local reproduction

From the repository root:

```bash
python -m noema_core.source_link_audit \
  --catalogue data/research.json \
  --output artifacts/noema-source-link-audit.json \
  --summary artifacts/noema-source-link-audit.md \
  --timeout 8 \
  --workers 4 \
  --per-host-delay 0.5
```

A completed audit returns exit code 0 regardless of per-link status. Invalid catalogue data or invalid audit configuration stops the run with an error.
