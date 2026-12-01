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

The existing `noema.service` worker and scheduler process the upload job independently of the browser session. The job is durable, idempotently enqueued and retried within a bounded attempt count. The API and worker share the same SQLite database and the same private intake directory on one Linux host.

**Deployment invariant:** both `noema.service` and `noema-upload-api.service` must pass the same `--db /var/lib/noema/noema-jobs.sqlite3` and `--intake-dir /var/lib/noema/intake` arguments. The worker unit in this branch explicitly sets `--intake-dir`; without that argument the worker may resolve the default home-directory path and fail to find the API's file metadata and object bytes. The regression suite checks both systemd units for exact path equality.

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

1. Review the current local worker unit and ensure its `ExecStart` includes `--db /var/lib/noema/noema-jobs.sqlite3 --intake-dir /var/lib/noema/intake`. Do not overwrite host-specific settings blindly.
2. Install the API unit and environment file.
3. Reload systemd and restart both services only after the owner has reviewed the host-specific diff.

Example API unit installation:

```bash
sudo install -o root -g root -m 0644 \
  /opt/noema/deploy/systemd/noema-upload-api.service \
  /etc/systemd/system/noema-upload-api.service
sudo systemctl daemon-reload
sudo systemctl enable --now noema-upload-api.service
sudo systemctl status noema.service noema-upload-api.service
```

The worker and API must use the **same** `/var/lib/noema/noema-jobs.sqlite3` database and `/var/lib/noema/intake` directory.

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
    }
}
```

## 6. Security and limitations

- The token is a single-owner bearer credential in this first release. Do not distribute it to untrusted users; anyone holding it can read the intake inventory and approve/deny access requests. Per-user identities and file-level ownership are a separate phase.
- The public `/health` route is a liveness response, not a full readiness or storage-integrity certificate.
- The permission audit chain is hash-linked; it is not a signed external timestamp or protection against an administrator who can rewrite the database and recompute the chain.
- No live external source connector is enabled. Approval records are not a credential vault and do not trigger network access.
- No production service was restarted or configured as part of this PR.


## 7. NOEMA AI chat

The first-screen website includes a site-wide section search and a NOEMA chat form. Chat requests are sent to the same authenticated API origin at `POST /api/v1/chat`; the browser sends only the current message and up to 12 prior user/assistant messages. The API validates message roles and size, caps context, applies an in-memory per-client rate limit, and returns a real provider reply or a clear error. It does not return a fabricated fallback answer.

The server-side client uses the OpenAI Responses API over HTTPS. Default model: `gpt-6.2-sol`; override with `OPENAI_MODEL`. Required server-only environment variable: `OPENAI_API_KEY`. Optional `OPENAI_TIMEOUT_SECONDS` defaults to 45 seconds. The request sets `store: false`; NOEMA does not keep provider-side conversation state in this integration. Short conversation history is supplied by the browser while the page remains open.

Configure the environment file on the Linux host with a restricted API key. **Never put the OpenAI key in the HTML, Netlify build settings exposed to the client, a public GitHub repository, or the browser.** The example file contains a placeholder only. Restart the API service after updating its environment file.

The existing bearer token is a single-owner credential. This release is intended for owner-controlled use, not anonymous public chat. Do not publish or share the NOEMA upload/chat bearer token. A public multi-user chat requires a separate authentication/session layer, per-user quotas, abuse controls and server-side usage accounting before enabling it.

The chat is a general model-backed assistant; it does not yet have automatic access to private uploads, repository contents, Supabase data, or a live web-search tool. Do not treat a model answer as independently researched evidence. Source retrieval, permissions and evidence-backed citation workflows remain separate implementation phases.
