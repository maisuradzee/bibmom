# NOEMA — File intake, evidence audit and access requests

**Status:** implementation in progress on `noema/file-evidence-intake-v1`

## 1. Scope of this release

This feature adds a private upload path and an asynchronous audit pipeline to the existing single-host NOEMA worker:

`browser → HTTPS reverse proxy → authenticated intake API → private file store → durable JobQueue → allowlisted worker → hash-verified audit report`

Supported formats in this first release:

- CSV and TSV: every parsed data row, field count, blank fields, duplicate headers/rows and mixed inferred cell types.
- JSON: complete parse, duplicate object-key detection, non-finite-number rejection and node/value counts.
- JSONL: every non-empty line is independently parsed and counted.
- XML: well-formedness and element/attribute counts; DTD and entity declarations are rejected.
- TXT and Markdown: UTF-8 decoding, line counts and unexpected control characters.
- Textual HTTPS links: unique source references are extracted and shown for owner review; the API does not fetch them automatically.

The default upload limit is 50 MiB. The API stores files under a private server directory, uses generated UUID object names, records byte length and SHA-256, and verifies both again before parsing. Audit reports are stored separately and are also SHA-256 verified when read.

**Important distinction:** these checks establish file integrity and structural consistency. They do not prove that a number, statement, source citation or scientific claim is true. Cross-source factual verification, PDF/Office extraction, OCR, image analysis and automatic claim-to-source matching are not enabled in this release. The report explicitly marks external fact verification as `not_performed`.

Files are untrusted input. The pipeline never runs scripts, macros, formulas, embedded links or instructions found inside uploads.

## 2. Permission workflow

A source-access request records:

- the specific HTTPS source URL and access class (`licensed` or `user_authorized`);
- the purpose and the reason that source is needed;
- a limited set of read-only scopes: `read_metadata`, `read_content`, `download`, `query`;
- its pending/approved/denied status, approving actor, time and expiry.

All requests start as **pending**. The owner must approve or deny them. Approval can only grant a subset of requested scopes and expires after at most 90 days. Every request and decision is written to a SHA-256-linked permission audit chain.

The system does not ask for blanket credentials or admin/write access. It does not bypass paywalls, authentication or access restrictions. Recording an approval is not yet the same as connecting an external provider; provider-specific OAuth/API connectors and their scoped token handling are a separate implementation phase. Discovered HTTPS links are candidates only: NOEMA does not fetch them or decide whether a source is public, licensed or user-authorized in this release. Public sources can be used only under the project's source-use and reuse rules.

## 3. Continuous execution

The existing `noema.service` worker and scheduler process the upload job independently of the browser session. The job is durable, idempotently enqueued and retried within a bounded attempt count. The API and worker share the same SQLite database on one Linux host.

This is a **single-host** design. It is not a distributed multi-machine queue, and continuous operation requires a managed Linux host with systemd and persistent storage. GitHub Pages alone only serves the static website; it cannot run this backend.

## 4. API configuration

The upload API binds to loopback only. Expose it publicly only behind a TLS reverse proxy.

Environment variables (do not commit real values):

- `NOEMA_UPLOAD_TOKEN`: random bearer secret, at least 32 characters.
- `NOEMA_CORS_ORIGINS`: exact HTTPS website origin, e.g. `https://example.github.io` (no path).
- `NOEMA_INTAKE_DIR`: private intake directory (default `~/.noema/intake`).
- `NOEMA_MAX_UPLOAD_BYTES`: optional size limit.

Generate a token:

```bash
openssl rand -hex 32
```

Create the server-side environment file:

```bash
sudo install -d -o root -g root -m 0700 /etc/noema
sudo install -o root -g root -m 0600 deploy/noema-upload.env.example /etc/noema/noema-upload.env
sudoedit /etc/noema/noema-upload.env
```

Replace the token and website origin before starting the service. The browser UI asks for the token at connection time and does not place it in localStorage, cookies or repository files.

## 5. Linux deployment

On a Linux host where the repository is at `/opt/noema` and the existing `noema.service` worker is already installed:

```bash
sudo install -o root -g root -m 0644 \\
  /opt/noema/deploy/systemd/noema-upload-api.service \\
  /etc/systemd/system/noema-upload-api.service
sudo systemctl daemon-reload
sudo systemctl enable --now noema-upload-api.service
sudo systemctl status noema.service noema-upload-api.service
```

The worker and API must use the **same** `/var/lib/noema/noema-jobs.sqlite3` database and the same `/var/lib/noema/intake` directory.

Example Nginx reverse-proxy location (configure a real DNS name and TLS certificates):

```nginx
server {
    listen 443 ssl;
    server_name api.example.com;

    ssl_certificate     /etc/letsencrypt/live/api.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.example.com/privkey.pem;

    client_max_body_size 50m;
    client_body_timeout 180s;

    location / {
        proxy_pass http://127.0.0.1:8766;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
        proxy_request_buffering off;
        proxy_read_timeout 180s;
    }
}
```

Do not expose port 8766 directly to the public internet. Configure `NOEMA_CORS_ORIGINS` to match the exact origin (scheme + host + optional port) used by the NOEMA website.

## 6. HTTP endpoints

All `/api/v1/*` routes require `Authorization: Bearer <token>`.

- `GET /health` — non-sensitive service health and supported formats.
- `POST /api/v1/files` — raw upload bytes; `X-Filename` carries the URL-encoded original name; returns file and job IDs.
- `GET /api/v1/files` — recent uploads.
- `GET /api/v1/files/{file_id}` — file and job status.
- `GET /api/v1/files/{file_id}/report` — hash-verified audit report.
- `GET /api/v1/permissions` — permission requests and audit-chain health.
- `POST /api/v1/permissions` — create a pending permission request.
- `POST /api/v1/permissions/{request_id}/decision` — owner decision (`approve` or `deny`).

## 7. Local verification

```bash
python -m unittest discover -s tests -p 'test_noema_file_intake.py' -v
python -m unittest discover -s tests -p 'test_noema_upload_api.py' -v
python -m unittest discover -s tests -p 'test_noema_service.py' -v
python -m noema_core.service --check
```

Before public deployment, verify the exact PR head's CI results, deploy both services on a persistent Linux host, configure TLS/CORS/token secrets, and test one non-sensitive sample file end-to-end.
