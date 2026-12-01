# NOEMA Chat API

> **Current status — deferred (2026-12-01):** Owner requested that live chat activation happen later. Do not add `OPENAI_API_KEY`, restart the API for chat, or run a live chat test until separately authorized. The homepage chat control remains disabled. Keep the implementation and this API contract for the later activation phase.

## Scope

The file-intake API now exposes an authenticated chat route backed by the OpenAI Responses API. The API key is read only by the backend process. The static website sends messages to NOEMA and never calls OpenAI directly.

This first chat release is a text assistant. It does not yet search the research archive, read private uploaded files, browse the web, or execute repository actions. Those capabilities require separately reviewed tools and permission scopes.

## Server configuration

Add the following to /etc/noema/noema-upload.env on the backend host:

    OPENAI_API_KEY=YOUR_SERVER_SIDE_OPENAI_API_KEY
    OPENAI_MODEL=gpt-6.2-sol
    OPENAI_TIMEOUT_SECONDS=45

The existing noema-upload-api.service already loads this EnvironmentFile. Keep the file readable only by the service manager/administrator (for example, owner root:root, mode 0600). Never add the key to the website, a Git commit, Netlify variables exposed to browser code, or a user-facing field.

gpt-6.2-sol is the default for everyday assistant work. OPENAI_MODEL can be changed to another model available to the configured OpenAI project. The request uses the Responses API and sets `store` to `false`. The stable NOEMA prompt is the first `developer` item in `input`, followed by user/assistant history and the current message; the request uses medium reasoning effort. This follows the GPT-6.2 prompt-prefix guidance.

## HTTP contract

All paths below require the same owner-only bearer token used by the file-intake API, except /health.

### POST /api/v1/chat

Headers:

    Authorization: Bearer <NOEMA_UPLOAD_TOKEN>
    Content-Type: application/json

JSON body:

    {
      "message": "გააგრძელე NOEMA",
      "history": [
        {"role": "user", "content": "რა არის NOEMA?"},
        {"role": "assistant", "content": "NOEMA არის კვლევითი პლატფორმა."}
      ]
    }

Success response:

    {
      "reply": "NOEMA-ს სამუშაოს გავაგრძელებ...",
      "model": "gpt-6.2-sol"
    }

Validation and resource limits:

- Current message: 1–4,000 characters.
- Conversation history: at most 12 prior messages, each at most 4,000 characters.
- Combined text context: at most 48,000 characters.
- Only user and assistant history roles are accepted; browser input cannot inject a system/developer role.
- At most 20 chat requests per client IP in a 60-second window.
- Provider timeout defaults to 45 seconds and can be configured from 5 to 90 seconds.
- Provider output is capped at 1,200 tokens.
- No streaming, file upload, arbitrary model URL, external browsing, or function execution is enabled in this endpoint.

Status codes: 200 reply; 400 invalid request; 401 missing/invalid NOEMA bearer token; 429 chat rate limit; 502 upstream provider failure; 503 missing/invalid server-side provider configuration.

## Deploy and verify

1. After PR #597 is reviewed and merged, deploy the reviewed mainline revision to the backend host using the normal deployment procedure.
2. Add the OpenAI key to /etc/noema/noema-upload.env on that host only and protect the file permissions.
3. Restart noema-upload-api.service and check the service journal for startup errors. No secret value should be written to logs.
4. Configure the website with the HTTPS API base URL and the NOEMA owner bearer token. The token remains in page memory and is not written to local storage.
5. Send a short Georgian test prompt. Confirm the browser receives reply and inspect server logs only for status/error class, not request bodies or credentials.

`store: false` disables Responses API application-state storage for this request. It does not replace review of the organization's OpenAI API data-retention, abuse-monitoring, or contractual data-processing settings.

A successful GitHub Actions run does not deploy the backend host or configure the OpenAI key. The website's static hosting and the persistent Linux API/worker host are separate deployment targets.


## Netlify static deployment

The CI build emits a clean static-site directory with `index.html`, `assets/`, `data/`, generated `research/articles/`, `.nojekyll` and a Netlify `_headers` file. Download the `noema-netlify-site` artifact from the latest successful **NOEMA quality checks** workflow run and upload the ZIP (or extracted folder) to Netlify Drop. The security headers add MIME sniffing protection, strict referrer handling, clickjacking protection and disable camera/microphone/geolocation permissions. The static site does not contain the server OpenAI key or the owner bearer token.

The Netlify site is only the frontend. The authenticated API and worker still need a separately deployed persistent Linux host, HTTPS reverse proxy, configured `NOEMA_UPLOAD_TOKEN`, exact website origin in `NOEMA_CORS_ORIGINS`, and server-side `OPENAI_API_KEY`. Do not put the provider key in Netlify client-visible variables. The owner bearer token is currently single-owner and must not be provided to public visitors.
