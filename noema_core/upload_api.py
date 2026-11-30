"""Authenticated HTTP intake API for the NOEMA private file-audit service.

The API accepts raw file bytes over HTTPS (normally through a loopback-bound
TLS reverse proxy). It never accepts or executes uploaded code.
"""
from __future__ import annotations

import argparse
from collections import deque
import hmac
import json
import logging
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable
from urllib.parse import unquote, urlsplit

from .file_intake import (
    ALLOWED_EXTENSIONS,
    DEFAULT_INTAKE_DIR,
    FileIntakeError,
    FileIntakeStore,
)
from .jobs import DEFAULT_DB_PATH, JobQueue, JobNotFound
from .chat import ChatConfigurationError, ChatProviderError, create_chat_reply

LOGGER = logging.getLogger("noema.upload_api")
MAX_JSON_BODY = 16 * 1024
MAX_CHAT_BODY = 64 * 1024
MAX_CHAT_MESSAGE_CHARS = 4000
MAX_CHAT_HISTORY_MESSAGES = 12
MAX_CHAT_CONTEXT_CHARS = 48_000
CHAT_RATE_WINDOW_SECONDS = 60.0
CHAT_MAX_REQUESTS_PER_WINDOW = 20


def _positive_int(value: str) -> int:
    try:
        parsed = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("value must be an integer") from exc
    if parsed < 1:
        raise argparse.ArgumentTypeError("value must be positive")
    return parsed


def build_handler(
    *,
    store: FileIntakeStore,
    queue: JobQueue,
    token: str,
    allowed_origins: set[str],
    chat_completion: Callable[[str, list[dict[str, str]]], str] | None = None,
):
    chat_attempts: dict[str, deque[float]] = {}
    chat_attempts_lock = threading.Lock()

    def chat_rate_limited(client_ip: str) -> bool:
        now = time.monotonic()
        with chat_attempts_lock:
            attempts = chat_attempts.setdefault(client_ip, deque())
            while attempts and now - attempts[0] >= CHAT_RATE_WINDOW_SECONDS:
                attempts.popleft()
            if len(attempts) >= CHAT_MAX_REQUESTS_PER_WINDOW:
                return True
            attempts.append(now)
            if len(chat_attempts) > 2048:
                stale = [key for key, values in chat_attempts.items() if not values or now - values[-1] >= CHAT_RATE_WINDOW_SECONDS]
                for key in stale:
                    chat_attempts.pop(key, None)
            return False

    class IntakeHandler(BaseHTTPRequestHandler):
        server_version = "NOEMA-Intake"
        sys_version = ""

        def log_message(self, format: str, *args: Any) -> None:
            # Do not log auth headers, file names, query strings or request bodies.
            LOGGER.info("request client=%s method=%s", self.client_address[0], self.command)

        def _cors_headers(self) -> None:
            origin = self.headers.get("Origin")
            if origin and origin in allowed_origins:
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Vary", "Origin")
                self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
                self.send_header(
                    "Access-Control-Allow-Headers",
                    "Authorization, Content-Type, X-Filename",
                )
                self.send_header("Access-Control-Max-Age", "600")

        def _send_json(self, status: int, payload: dict[str, Any]) -> None:
            data = (json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
            self.send_response(status)
            self._cors_headers()
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(data)

        def _authorized(self) -> bool:
            supplied = self.headers.get("Authorization", "")
            prefix = "Bearer "
            if not supplied.startswith(prefix):
                return False
            candidate = supplied[len(prefix):]
            return hmac.compare_digest(candidate.encode("utf-8"), token.encode("utf-8"))

        def _require_auth(self) -> bool:
            if self._authorized():
                return True
            self._send_json(401, {"error": "unauthorized", "message": "A valid bearer token is required."})
            return False

        def _read_json(self, max_bytes: int = MAX_JSON_BODY) -> dict[str, Any]:
            raw_length = self.headers.get("Content-Length")
            if not raw_length or not raw_length.isdigit():
                raise FileIntakeError("A valid Content-Length header is required.")
            length = int(raw_length)
            if length < 1 or length > max_bytes:
                raise FileIntakeError("JSON request body is outside the allowed size.")
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise FileIntakeError("Request body ended unexpectedly.")
            try:
                value = json.loads(raw.decode("utf-8"))
            except (UnicodeError, json.JSONDecodeError) as exc:
                raise FileIntakeError("Request body must be valid UTF-8 JSON.") from exc
            if not isinstance(value, dict):
                raise FileIntakeError("JSON request body must be an object.")
            return value

        def do_OPTIONS(self) -> None:
            origin = self.headers.get("Origin")
            if not origin or origin not in allowed_origins:
                self._send_json(403, {"error": "origin_not_allowed"})
                return
            self.send_response(204)
            self._cors_headers()
            self.send_header("Content-Length", "0")
            self.end_headers()

        def do_GET(self) -> None:
            parsed = urlsplit(self.path)
            route = parsed.path.rstrip("/") or "/"
            if route == "/health":
                self._send_json(200, {
                    "service": "NOEMA file intake",
                    "healthy": True,
                    "supported_formats": sorted(ALLOWED_EXTENSIONS),
                    "max_upload_bytes": store.max_upload_bytes,
                })
                return
            if not self._require_auth():
                return
            try:
                if route == "/api/v1/chat":
                    body = self._read_json(max_bytes=MAX_CHAT_BODY)
                    message = body.get("message")
                    history = body.get("history", [])
                    if not isinstance(message, str) or not message.strip():
                        raise FileIntakeError("message must be a non-empty string.")
                    message = message.strip()
                    if len(message) > MAX_CHAT_MESSAGE_CHARS:
                        raise FileIntakeError("message exceeds the 4,000 character limit.")
                    if not isinstance(history, list) or len(history) > MAX_CHAT_HISTORY_MESSAGES:
                        raise FileIntakeError("history must contain at most 12 messages.")
                    clean_history: list[dict[str, str]] = []
                    context_chars = len(message)
                    for item in history:
                        if not isinstance(item, dict):
                            raise FileIntakeError("history entries must be objects.")
                        role = item.get("role")
                        content = item.get("content")
                        if role not in ("user", "assistant") or not isinstance(content, str):
                            raise FileIntakeError("history roles must be user or assistant with text content.")
                        content = content.strip()
                        if not content or len(content) > MAX_CHAT_MESSAGE_CHARS:
                            raise FileIntakeError("history message is empty or exceeds 4,000 characters.")
                        context_chars += len(content)
                        clean_history.append({"role": role, "content": content})
                    if context_chars > MAX_CHAT_CONTEXT_CHARS:
                        raise FileIntakeError("conversation context exceeds the allowed size.")
                    if chat_rate_limited(self.client_address[0]):
                        self._send_json(429, {
                            "error": "chat_rate_limited",
                            "message": "Too many chat requests. Please wait one minute and try again.",
                        })
                        return
                    provider = chat_completion or create_chat_reply
                    try:
                        reply = provider(message, clean_history)
                    except ChatConfigurationError:
                        self._send_json(503, {
                            "error": "chat_not_configured",
                            "message": "NOEMA AI chat is not configured on the server yet.",
                        })
                        return
                    except ChatProviderError:
                        self._send_json(502, {
                            "error": "chat_provider_unavailable",
                            "message": "The AI service could not complete the request. Please try again.",
                        })
                        return
                    if not isinstance(reply, str) or not reply.strip():
                        self._send_json(502, {"error": "chat_empty_reply", "message": "The AI service returned an empty reply."})
                        return
                    self._send_json(200, {
                        "reply": reply.strip(),
                        "model": os.environ.get("OPENAI_MODEL", "gpt-6.2-sol"),
                    })
                    return

                if route == "/api/v1/files":
                    self._send_json(200, {"files": store.list_files()})
                    return
                if route == "/api/v1/permissions":
                    self._send_json(200, {
                        "requests": store.list_access_requests(),
                        "audit": store.verify_permission_audit(),
                    })
                    return
                parts = [unquote(part) for part in route.split("/") if part]
                if len(parts) == 4 and parts[:2] == ["api", "v1"] and parts[2] == "files":
                    file_id = parts[3]
                    record = store.get_file(file_id)
                    payload = {
                        "file": record.__dict__,
                        "job": None,
                    }
                    if record.job_id:
                        try:
                            job = queue.get(record.job_id)
                            payload["job"] = {
                                "status": job.status,
                                "attempts": job.attempts,
                                "max_attempts": job.max_attempts,
                                "last_error": job.last_error,
                            }
                        except JobNotFound:
                            payload["job"] = {"status": "missing"}
                    self._send_json(200, payload)
                    return
                if (
                    len(parts) == 5 and parts[:2] == ["api", "v1"]
                    and parts[2] == "files" and parts[4] == "report"
                ):
                    self._send_json(200, {"report": store.get_report(parts[3])})
                    return
                self._send_json(404, {"error": "not_found"})
            except FileIntakeError as exc:
                self._send_json(404, {"error": "not_found_or_not_ready", "message": str(exc)[:300]})
            except Exception:
                LOGGER.exception("File intake GET failed")
                self._send_json(500, {"error": "internal_error"})

        def do_POST(self) -> None:
            parsed = urlsplit(self.path)
            route = parsed.path.rstrip("/")
            if not self._require_auth():
                return
            try:
                if route == "/api/v1/files":
                    raw_length = self.headers.get("Content-Length")
                    if not raw_length or not raw_length.isdigit():
                        raise FileIntakeError("A valid Content-Length header is required.")
                    length = int(raw_length)
                    filename_header = self.headers.get("X-Filename", "")
                    filename = unquote(filename_header)
                    uploaded = store.save_upload(
                        self.rfile,
                        content_length=length,
                        filename=filename,
                        content_type=self.headers.get("Content-Type", "application/octet-stream"),
                        actor="authenticated_owner",
                    )
                    try:
                        job = queue.enqueue(
                            "file.audit.inspect",
                            {"file_id": uploaded.file_id},
                            idempotency_key=f"file-audit:{uploaded.file_id}",
                            max_attempts=2,
                            actor="upload-api",
                        )
                        store.set_job_id(uploaded.file_id, job.job_id)
                    except Exception:
                        store.remove_file(uploaded.file_id)
                        raise
                    self._send_json(202, {
                        "file_id": uploaded.file_id,
                        "job_id": job.job_id,
                        "status": "queued",
                        "message": "File stored privately; structural audit queued.",
                    })
                    return

                if route == "/api/v1/permissions":
                    body = self._read_json()
                    request = store.create_access_request(
                        file_id=body.get("file_id"),
                        resource_url=body.get("resource_url"),
                        source_class=body.get("source_class"),
                        scopes=body.get("scopes"),
                        purpose=body.get("purpose"),
                        rationale=body.get("rationale"),
                        actor="NOEMA",
                    )
                    self._send_json(201, {"request": request})
                    return

                parts = [unquote(part) for part in route.split("/") if part]
                if (
                    len(parts) == 5 and parts[:2] == ["api", "v1"]
                    and parts[2] == "permissions" and parts[4] == "decision"
                ):
                    body = self._read_json()
                    request = store.decide_access_request(
                        parts[3],
                        decision=body.get("decision"),
                        approved_scopes=body.get("approved_scopes"),
                        expires_in_days=body.get("expires_in_days", 30),
                        actor="authenticated_owner",
                    )
                    self._send_json(200, {"request": request})
                    return
                self._send_json(404, {"error": "not_found"})
            except FileIntakeError as exc:
                self._send_json(400, {"error": "invalid_request", "message": str(exc)[:500]})
            except Exception:
                LOGGER.exception("File intake POST failed")
                self._send_json(500, {"error": "internal_error"})

    return IntakeHandler


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the NOEMA authenticated file-intake API.")
    parser.add_argument("--host", default="127.0.0.1", help="Bind address; default is loopback only.")
    parser.add_argument("--port", type=_positive_int, default=8766)
    parser.add_argument("--db", default=os.environ.get("NOEMA_JOBS_DB", str(DEFAULT_DB_PATH)))
    parser.add_argument("--intake-dir", default=os.environ.get("NOEMA_INTAKE_DIR", str(DEFAULT_INTAKE_DIR)))
    parser.add_argument("--max-upload-bytes", type=_positive_int, default=int(os.environ.get("NOEMA_MAX_UPLOAD_BYTES", "52428800")))
    parser.add_argument("--log-level", choices=("DEBUG", "INFO", "WARNING", "ERROR"), default="INFO")
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    token = os.environ.get("NOEMA_UPLOAD_TOKEN", "")
    if len(token) < 32:
        LOGGER.error("NOEMA_UPLOAD_TOKEN must be set to a random secret of at least 32 characters.")
        return 2
    if args.host not in {"127.0.0.1", "::1", "localhost"}:
        LOGGER.error("The API must bind to loopback and be exposed only through a TLS reverse proxy.")
        return 2
    origins = {
        origin.strip().rstrip("/")
        for origin in os.environ.get("NOEMA_CORS_ORIGINS", "").split(",")
        if origin.strip()
    }
    for origin in origins:
        parsed = urlsplit(origin)
        if parsed.scheme != "https" or not parsed.netloc or parsed.path not in {"", "/"}:
            LOGGER.error("Every NOEMA_CORS_ORIGINS entry must be an HTTPS origin without a path.")
            return 2

    try:
        store = FileIntakeStore(args.intake_dir, max_upload_bytes=args.max_upload_bytes)
        queue = JobQueue(args.db)
        handler = build_handler(
            store=store, queue=queue, token=token, allowed_origins=origins
        )
        server = ThreadingHTTPServer((args.host, args.port), handler)
    except Exception:
        LOGGER.exception("Could not initialize NOEMA file-intake API.")
        return 2

    LOGGER.info(
        "NOEMA file-intake API listening on %s:%s; max_upload_bytes=%s; allowed_origins=%s",
        args.host, args.port, store.max_upload_bytes, len(origins)
    )
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        LOGGER.info("Shutdown requested.")
    finally:
        server.shutdown()
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
