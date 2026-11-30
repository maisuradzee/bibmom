"""Private file intake, deterministic structural audits and permission ledger.

Uploaded material is untrusted data. This module parses supported formats but
never executes scripts, formulas, macros, embedded links or instructions.
"""
from __future__ import annotations

import csv
from contextlib import closing
import hashlib
import io
import json
import math
import os
import re
import sqlite3
import time
import uuid
import xml.etree.ElementTree as ET
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, BinaryIO, Callable, Mapping
from urllib.parse import urlsplit

DEFAULT_INTAKE_DIR = Path.home() / ".noema" / "intake"
MAX_UPLOAD_BYTES = 50 * 1024 * 1024
MAX_FINDINGS = 100
READ_CHUNK_BYTES = 64 * 1024
ALLOWED_EXTENSIONS = {".csv", ".tsv", ".json", ".jsonl", ".txt", ".md", ".xml"}
ALLOWED_PERMISSION_SCOPES = {
    "read_metadata", "read_content", "download", "query"
}
ACCESS_CLASSES_REQUIRING_PERMISSION = {"licensed", "user_authorized"}
GENESIS_HASH = "0" * 64
_FILENAME_RE = re.compile(r"^[^\x00-\x1f\x7f]{1,180}$")


class FileIntakeError(ValueError):
    """Invalid, unsafe or unavailable file-intake operation."""


class DuplicateJSONKey(FileIntakeError):
    """A JSON object contains the same key more than once."""


@dataclass(frozen=True)
class UploadedFile:
    file_id: str
    filename: str
    extension: str
    content_type: str
    byte_length: int
    sha256: str
    status: str
    created_at: float
    updated_at: float
    job_id: str | None
    error: str | None


def _canonical_json(value: Any) -> str:
    try:
        return json.dumps(
            value, ensure_ascii=False, sort_keys=True,
            separators=(",", ":"), allow_nan=False
        )
    except (TypeError, ValueError, UnicodeError) as exc:
        raise FileIntakeError(f"Value cannot be represented as strict JSON: {exc}") from exc


def _safe_filename(value: str) -> str:
    if not isinstance(value, str):
        raise FileIntakeError("A file name is required.")
    normalized = value.replace("\\", "/").split("/")[-1].strip()
    if not normalized or normalized in {".", ".."} or not _FILENAME_RE.fullmatch(normalized):
        raise FileIntakeError("The file name is empty or contains unsafe characters.")
    if len(normalized.encode("utf-8")) > 240:
        raise FileIntakeError("The file name is too long.")
    extension = Path(normalized).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise FileIntakeError(
            "Unsupported file type. Supported: " + ", ".join(sorted(ALLOWED_EXTENSIONS))
        )
    return normalized


def _row_to_uploaded_file(row: sqlite3.Row) -> UploadedFile:
    return UploadedFile(
        file_id=row["file_id"],
        filename=row["filename"],
        extension=row["extension"],
        content_type=row["content_type"],
        byte_length=row["byte_length"],
        sha256=row["sha256"],
        status=row["status"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
        job_id=row["job_id"],
        error=row["error"],
    )


class FileIntakeStore:
    """Owner-only file and metadata store with a permission-decision audit chain."""

    def __init__(
        self,
        root_dir: str | Path | None = None,
        *,
        max_upload_bytes: int = MAX_UPLOAD_BYTES,
    ) -> None:
        if (
            not isinstance(max_upload_bytes, int)
            or isinstance(max_upload_bytes, bool)
            or not 1 <= max_upload_bytes <= 500 * 1024 * 1024
        ):
            raise FileIntakeError("max_upload_bytes must be between 1 byte and 500 MiB")
        self.root_dir = Path(root_dir or DEFAULT_INTAKE_DIR).expanduser().resolve()
        self.objects_dir = self.root_dir / "objects"
        self.staging_dir = self.root_dir / "staging"
        self.reports_dir = self.root_dir / "reports"
        self.db_path = self.root_dir / "file-intake.sqlite3"
        self.max_upload_bytes = max_upload_bytes
        for directory in (self.root_dir, self.objects_dir, self.staging_dir, self.reports_dir):
            directory.mkdir(parents=True, exist_ok=True)
            if os.name == "posix":
                os.chmod(directory, 0o700)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path, timeout=30, isolation_level=None)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 30000")
        return connection

    def _initialize(self) -> None:
        with closing(self._connect()) as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.execute("PRAGMA synchronous = FULL")
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS uploaded_files (
                    file_id TEXT PRIMARY KEY,
                    filename TEXT NOT NULL,
                    extension TEXT NOT NULL,
                    content_type TEXT NOT NULL,
                    object_name TEXT NOT NULL UNIQUE,
                    byte_length INTEGER NOT NULL CHECK(byte_length > 0),
                    sha256 TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    updated_at REAL NOT NULL,
                    job_id TEXT,
                    report_name TEXT,
                    report_sha256 TEXT,
                    error TEXT
                );
                CREATE INDEX IF NOT EXISTS idx_uploaded_files_created
                    ON uploaded_files(created_at DESC);
                CREATE TABLE IF NOT EXISTS access_requests (
                    request_id TEXT PRIMARY KEY,
                    file_id TEXT NOT NULL REFERENCES uploaded_files(file_id) ON DELETE CASCADE,
                    resource_url TEXT NOT NULL,
                    source_class TEXT NOT NULL,
                    scopes_json TEXT NOT NULL,
                    purpose TEXT NOT NULL,
                    rationale TEXT NOT NULL,
                    status TEXT NOT NULL,
                    approved_scopes_json TEXT,
                    expires_at REAL,
                    requested_at REAL NOT NULL,
                    decided_at REAL,
                    decided_by TEXT
                );
                CREATE INDEX IF NOT EXISTS idx_access_requests_status
                    ON access_requests(status, requested_at);
                CREATE TABLE IF NOT EXISTS access_events (
                    sequence INTEGER PRIMARY KEY,
                    request_id TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    occurred_at REAL NOT NULL,
                    details_json TEXT NOT NULL,
                    previous_hash TEXT NOT NULL,
                    event_hash TEXT NOT NULL UNIQUE
                );
                """
            )
        if os.name == "posix":
            os.chmod(self.db_path, 0o600)

    @staticmethod
    def _hash_file(path: Path, heartbeat: Callable[[], Any] | None = None) -> tuple[str, int]:
        digest = hashlib.sha256()
        byte_length = 0
        with path.open("rb") as stream:
            while True:
                chunk = stream.read(READ_CHUNK_BYTES)
                if not chunk:
                    break
                digest.update(chunk)
                byte_length += len(chunk)
                if heartbeat:
                    heartbeat()
        return digest.hexdigest(), byte_length

    def save_upload(
        self,
        stream: BinaryIO,
        *,
        content_length: int,
        filename: str,
        content_type: str = "application/octet-stream",
        actor: str = "owner",
    ) -> UploadedFile:
        safe_name = _safe_filename(filename)
        if (
            not isinstance(content_length, int)
            or isinstance(content_length, bool)
            or content_length < 1
            or content_length > self.max_upload_bytes
        ):
            raise FileIntakeError(
                f"Upload size must be between 1 and {self.max_upload_bytes} bytes."
            )
        if not isinstance(actor, str) or not actor.strip() or len(actor) > 128:
            raise FileIntakeError("A valid actor identifier is required.")
        if not isinstance(content_type, str) or len(content_type) > 160:
            raise FileIntakeError("Invalid content type.")

        file_id = str(uuid.uuid4())
        extension = Path(safe_name).suffix.lower()
        object_name = file_id + extension
        temporary_path = self.staging_dir / (file_id + ".part")
        final_path = self.objects_dir / object_name
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        descriptor = os.open(temporary_path, flags, 0o600)
        digest = hashlib.sha256()
        written = 0
        try:
            with os.fdopen(descriptor, "wb") as destination:
                remaining = content_length
                while remaining:
                    chunk = stream.read(min(READ_CHUNK_BYTES, remaining))
                    if not chunk:
                        raise FileIntakeError("Upload ended before Content-Length bytes were received.")
                    if not isinstance(chunk, (bytes, bytearray)):
                        raise FileIntakeError("Upload stream must provide bytes.")
                    written += len(chunk)
                    if written > self.max_upload_bytes:
                        raise FileIntakeError("Upload exceeds the configured size limit.")
                    destination.write(chunk)
                    digest.update(chunk)
                    remaining -= len(chunk)
                destination.flush()
                os.fsync(destination.fileno())
            os.replace(temporary_path, final_path)
            if os.name == "posix":
                os.chmod(final_path, 0o600)
            timestamp = time.time()
            with closing(self._connect()) as connection:
                connection.execute(
                    """
                    INSERT INTO uploaded_files
                    (file_id, filename, extension, content_type, object_name,
                     byte_length, sha256, status, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, 'uploaded', ?, ?)
                    """,
                    (
                        file_id, safe_name, extension, content_type[:160], object_name,
                        written, digest.hexdigest(), timestamp, timestamp
                    ),
                )
            return self.get_file(file_id)
        except Exception:
            for candidate in (temporary_path, final_path):
                try:
                    candidate.unlink(missing_ok=True)
                except OSError:
                    pass
            raise

    def get_file(self, file_id: str) -> UploadedFile:
        row = self._get_row(file_id)
        return _row_to_uploaded_file(row)

    def get_worker_record(self, file_id: str) -> dict[str, Any]:
        row = self._get_row(file_id)
        result = dict(row)
        result["object_path"] = str((self.objects_dir / row["object_name"]).resolve())
        if Path(result["object_path"]).parent != self.objects_dir:
            raise FileIntakeError("Stored object path escapes the private file store.")
        return result

    def _get_row(self, file_id: str) -> sqlite3.Row:
        try:
            uuid.UUID(file_id)
        except (ValueError, TypeError, AttributeError) as exc:
            raise FileIntakeError("Invalid file identifier.") from exc
        with closing(self._connect()) as connection:
            row = connection.execute(
                "SELECT * FROM uploaded_files WHERE file_id = ?", (file_id,)
            ).fetchone()
        if row is None:
            raise FileIntakeError("File was not found.")
        return row

    def set_job_id(self, file_id: str, job_id: str) -> None:
        timestamp = time.time()
        with closing(self._connect()) as connection:
            updated = connection.execute(
                "UPDATE uploaded_files SET job_id=?, status='queued', updated_at=?, error=NULL WHERE file_id=?",
                (job_id, timestamp, file_id),
            ).rowcount
        if not updated:
            raise FileIntakeError("File was not found.")

    def set_status(self, file_id: str, status: str, *, error: str | None = None) -> None:
        allowed = {"uploaded", "queued", "running", "succeeded", "issues_found", "failed"}
        if not isinstance(status, str) or status not in allowed:
            raise FileIntakeError("Invalid file status.")
        timestamp = time.time()
        safe_error = str(error)[:1000] if error else None
        with closing(self._connect()) as connection:
            updated = connection.execute(
                "UPDATE uploaded_files SET status=?, updated_at=?, error=? WHERE file_id=?",
                (status, timestamp, safe_error, file_id),
            ).rowcount
        if not updated:
            raise FileIntakeError("File was not found.")

    def save_report(self, file_id: str, report: Mapping[str, Any]) -> str:
        encoded = (_canonical_json(dict(report)) + "\n").encode("utf-8")
        if len(encoded) > 2 * 1024 * 1024:
            raise FileIntakeError("Audit report exceeds the 2 MiB report limit.")
        report_name = file_id + ".json"
        destination = self.reports_dir / report_name
        temporary = self.reports_dir / (file_id + ".tmp")
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        descriptor = os.open(temporary, flags, 0o600)
        try:
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(encoded)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, destination)
            digest = hashlib.sha256(encoded).hexdigest()
            status = report.get("status")
            stored_status = "issues_found" if status == "issues_found" else "succeeded"
            with closing(self._connect()) as connection:
                updated = connection.execute(
                    """
                    UPDATE uploaded_files
                    SET status=?, updated_at=?, report_name=?, report_sha256=?, error=NULL
                    WHERE file_id=?
                    """,
                    (stored_status, time.time(), report_name, digest, file_id),
                ).rowcount
            if not updated:
                raise FileIntakeError("File was not found.")
            return digest
        except Exception:
            temporary.unlink(missing_ok=True)
            raise

    def get_report(self, file_id: str) -> dict[str, Any]:
        row = self._get_row(file_id)
        if not row["report_name"] or not row["report_sha256"]:
            raise FileIntakeError("Audit report is not ready.")
        if row["report_name"] != file_id + ".json":
            raise FileIntakeError("Stored report reference is invalid.")
        path = self.reports_dir / row["report_name"]
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != row["report_sha256"]:
            raise FileIntakeError("Audit report integrity check failed.")
        try:
            result = json.loads(data.decode("utf-8"))
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise FileIntakeError("Stored audit report is invalid.") from exc
        if not isinstance(result, dict):
            raise FileIntakeError("Stored audit report is not an object.")
        return result

    def list_files(self, *, limit: int = 30) -> list[dict[str, Any]]:
        if not isinstance(limit, int) or not 1 <= limit <= 100:
            raise FileIntakeError("limit must be between 1 and 100.")
        with closing(self._connect()) as connection:
            rows = connection.execute(
                """
                SELECT file_id, filename, extension, content_type, byte_length,
                       sha256, status, created_at, updated_at, job_id, error
                FROM uploaded_files ORDER BY created_at DESC LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def create_access_request(
        self,
        *,
        file_id: str,
        resource_url: str,
        source_class: str,
        scopes: list[str],
        purpose: str,
        rationale: str,
        actor: str = "NOEMA",
    ) -> dict[str, Any]:
        self._get_row(file_id)
        parsed = urlsplit(resource_url if isinstance(resource_url, str) else "")
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            raise FileIntakeError("Permission requests require a public HTTPS resource URL.")
        if not isinstance(source_class, str) or source_class not in ACCESS_CLASSES_REQUIRING_PERMISSION:
            raise FileIntakeError("Only licensed or user-authorized sources can be permission-requested.")
        if (
            not isinstance(scopes, list) or not scopes
            or any(not isinstance(scope, str) or scope not in ALLOWED_PERMISSION_SCOPES for scope in scopes)
            or len(scopes) != len(set(scopes))
        ):
            raise FileIntakeError("Requested scopes must be a unique, non-empty read-only scope list.")
        for value, name, max_length in (
            (purpose, "purpose", 500), (rationale, "rationale", 2000), (actor, "actor", 128)
        ):
            if not isinstance(value, str) or not value.strip() or len(value) > max_length:
                raise FileIntakeError(f"Invalid {name}.")
        request_id = str(uuid.uuid4())
        timestamp = time.time()
        with closing(self._connect()) as connection:
            connection.execute("BEGIN IMMEDIATE")
            connection.execute(
                """
                INSERT INTO access_requests
                (request_id, file_id, resource_url, source_class, scopes_json,
                 purpose, rationale, status, requested_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'pending', ?)
                """,
                (
                    request_id, file_id, resource_url, source_class,
                    _canonical_json(scopes), purpose.strip(), rationale.strip(), timestamp
                ),
            )
            self._append_access_event(
                connection, request_id=request_id, event_type="requested",
                actor=actor, occurred_at=timestamp,
                details={"source_class": source_class, "scopes": scopes, "resource_host": parsed.hostname},
            )
            connection.commit()
        return self.get_access_request(request_id)

    def decide_access_request(
        self,
        request_id: str,
        *,
        decision: str,
        approved_scopes: list[str] | None = None,
        expires_in_days: int = 30,
        actor: str = "owner",
    ) -> dict[str, Any]:
        if not isinstance(decision, str) or decision not in {"approve", "deny"}:
            raise FileIntakeError("Decision must be approve or deny.")
        if not isinstance(actor, str) or not actor.strip() or len(actor) > 128:
            raise FileIntakeError("A valid decision actor is required.")
        if (
            not isinstance(expires_in_days, int) or isinstance(expires_in_days, bool)
            or not 1 <= expires_in_days <= 90
        ):
            raise FileIntakeError("Permission duration must be between 1 and 90 days.")
        with closing(self._connect()) as connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT * FROM access_requests WHERE request_id = ?", (request_id,)
            ).fetchone()
            if row is None:
                raise FileIntakeError("Permission request was not found.")
            if row["status"] != "pending":
                raise FileIntakeError("Only pending permission requests can be decided.")
            requested = json.loads(row["scopes_json"])
            if decision == "approve":
                selected = approved_scopes if approved_scopes is not None else requested
                if (
                    not isinstance(selected, list) or not selected
                    or any(not isinstance(scope, str) for scope in selected)
                    or len(selected) != len(set(selected))
                    or any(scope not in requested for scope in selected)
                ):
                    raise FileIntakeError("Approved scopes must be a non-empty subset of requested scopes.")
                status = "approved"
                expires_at = time.time() + expires_in_days * 86400
            else:
                selected = []
                status = "denied"
                expires_at = None
            timestamp = time.time()
            connection.execute(
                """
                UPDATE access_requests SET status=?, approved_scopes_json=?,
                    expires_at=?, decided_at=?, decided_by=? WHERE request_id=?
                """,
                (
                    status, _canonical_json(selected), expires_at,
                    timestamp, actor.strip(), request_id
                ),
            )
            self._append_access_event(
                connection, request_id=request_id, event_type=status,
                actor=actor, occurred_at=timestamp,
                details={"approved_scopes": selected, "expires_at": expires_at},
            )
            connection.commit()
        return self.get_access_request(request_id)

    def get_access_request(self, request_id: str) -> dict[str, Any]:
        with closing(self._connect()) as connection:
            row = connection.execute(
                "SELECT * FROM access_requests WHERE request_id = ?", (request_id,)
            ).fetchone()
        if row is None:
            raise FileIntakeError("Permission request was not found.")
        return self._public_permission_row(row)

    def list_access_requests(self, *, status: str | None = None) -> list[dict[str, Any]]:
        with closing(self._connect()) as connection:
            if status is None:
                rows = connection.execute(
                    "SELECT * FROM access_requests ORDER BY requested_at DESC LIMIT 100"
                ).fetchall()
            else:
                rows = connection.execute(
                    "SELECT * FROM access_requests WHERE status=? ORDER BY requested_at DESC LIMIT 100",
                    (status,),
                ).fetchall()
        return [self._public_permission_row(row) for row in rows]

    @staticmethod
    def _public_permission_row(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "request_id": row["request_id"],
            "file_id": row["file_id"],
            "resource_url": row["resource_url"],
            "source_class": row["source_class"],
            "requested_scopes": json.loads(row["scopes_json"]),
            "purpose": row["purpose"],
            "rationale": row["rationale"],
            "status": row["status"],
            "approved_scopes": json.loads(row["approved_scopes_json"] or "[]"),
            "expires_at": row["expires_at"],
            "requested_at": row["requested_at"],
            "decided_at": row["decided_at"],
            "decided_by": row["decided_by"],
        }

    def _append_access_event(
        self,
        connection: sqlite3.Connection,
        *,
        request_id: str,
        event_type: str,
        actor: str,
        occurred_at: float,
        details: Mapping[str, Any],
    ) -> None:
        latest = connection.execute(
            "SELECT sequence, event_hash FROM access_events ORDER BY sequence DESC LIMIT 1"
        ).fetchone()
        sequence = latest["sequence"] + 1 if latest else 1
        previous_hash = latest["event_hash"] if latest else GENESIS_HASH
        details_json = _canonical_json(dict(details))
        material = {
            "sequence": sequence, "request_id": request_id,
            "event_type": event_type, "actor": actor,
            "occurred_at": occurred_at, "details": json.loads(details_json),
            "previous_hash": previous_hash,
        }
        event_hash = hashlib.sha256(_canonical_json(material).encode("utf-8")).hexdigest()
        connection.execute(
            """
            INSERT INTO access_events
            (sequence, request_id, event_type, actor, occurred_at, details_json,
             previous_hash, event_hash)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                sequence, request_id, event_type, actor, occurred_at,
                details_json, previous_hash, event_hash
            ),
        )

    def verify_permission_audit(self) -> dict[str, Any]:
        with closing(self._connect()) as connection:
            rows = connection.execute(
                "SELECT * FROM access_events ORDER BY sequence"
            ).fetchall()
        previous_hash = GENESIS_HASH
        for expected, row in enumerate(rows, start=1):
            if row["sequence"] != expected or row["previous_hash"] != previous_hash:
                return {"valid": False, "event_count": len(rows), "error": "sequence_or_link_mismatch"}
            try:
                details = json.loads(row["details_json"])
                material = {
                    "sequence": row["sequence"], "request_id": row["request_id"],
                    "event_type": row["event_type"], "actor": row["actor"],
                    "occurred_at": row["occurred_at"], "details": details,
                    "previous_hash": previous_hash,
                }
            except json.JSONDecodeError:
                return {"valid": False, "event_count": len(rows), "error": "invalid_event_json"}
            calculated = hashlib.sha256(_canonical_json(material).encode("utf-8")).hexdigest()
            if calculated != row["event_hash"]:
                return {"valid": False, "event_count": len(rows), "error": "event_hash_mismatch"}
            previous_hash = calculated
        return {"valid": True, "event_count": len(rows), "last_hash": previous_hash}

    def remove_file(self, file_id: str) -> None:
        row = self._get_row(file_id)
        with closing(self._connect()) as connection:
            connection.execute("DELETE FROM uploaded_files WHERE file_id = ?", (file_id,))
        for folder, name in (
            (self.objects_dir, row["object_name"]),
            (self.reports_dir, row["report_name"]),
        ):
            if name:
                (folder / name).unlink(missing_ok=True)


def _duplicate_key_guard(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateJSONKey(f"Duplicate JSON object key: {key}")
        result[key] = value
    return result


def _reject_nonfinite(value: str) -> None:
    raise FileIntakeError(f"Non-finite JSON number is not allowed: {value}")


def _json_counts(value: Any) -> tuple[int, int]:
    nodes = 0
    scalar_values = 0
    stack = [value]
    while stack:
        current = stack.pop()
        nodes += 1
        if isinstance(current, dict):
            stack.extend(current.values())
        elif isinstance(current, list):
            stack.extend(current)
        else:
            scalar_values += 1
    return nodes, scalar_values


def _value_type(value: str) -> str:
    if value == "":
        return "empty"
    lowered = value.strip().lower()
    if lowered in {"true", "false"}:
        return "boolean"
    try:
        number = float(value)
        if math.isfinite(number):
            return "number"
    except ValueError:
        pass
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return "datetime"
    except ValueError:
        pass
    return "text"


def _append_finding(
    findings: list[dict[str, Any]],
    counts: Counter[str],
    *,
    code: str,
    severity: str,
    location: str,
    detail: str,
) -> None:
    counts[code] += 1
    if len(findings) < MAX_FINDINGS:
        findings.append({
            "code": code, "severity": severity,
            "location": location, "detail": detail,
        })


_HTTPS_URL_RE = re.compile(r"""https://[^\s<>"\']+""", re.IGNORECASE)
_URL_TRAILING_PUNCTUATION = ".,;:!?)]}>"


def _discover_https_references(path: Path, *, limit: int = 100) -> dict[str, Any]:
    """Find HTTPS references in textual content without fetching them."""
    discovered: list[str] = []
    seen: set[str] = set()
    total = 0
    try:
        with path.open("r", encoding="utf-8-sig", errors="ignore") as stream:
            for line in stream:
                for match in _HTTPS_URL_RE.findall(line):
                    candidate = match.rstrip(_URL_TRAILING_PUNCTUATION)
                    parsed = urlsplit(candidate)
                    if parsed.scheme.lower() != "https" or not parsed.hostname:
                        continue
                    if parsed.username or parsed.password:
                        continue
                    if candidate in seen:
                        continue
                    seen.add(candidate)
                    total += 1
                    if len(discovered) < limit:
                        discovered.append(candidate)
    except OSError:
        return {"found_count": 0, "items": [], "truncated": 0}
    return {
        "found_count": total,
        "items": [{"url": value, "status": "owner_review_required"} for value in discovered],
        "truncated": max(0, total - len(discovered)),
    }


def audit_uploaded_file(
    store: FileIntakeStore,
    file_id: str,
    *,
    heartbeat: Callable[[], Any] | None = None,
) -> dict[str, Any]:
    """Run a deterministic integrity and structure audit over the complete file."""
    record = store.get_worker_record(file_id)
    path = Path(record["object_path"])
    if path.parent != store.objects_dir or not path.is_file():
        raise FileIntakeError("Private upload object is unavailable.")
    actual_sha, actual_length = store._hash_file(path, heartbeat)
    if actual_sha != record["sha256"] or actual_length != record["byte_length"]:
        raise FileIntakeError("Uploaded file SHA-256 or byte-length verification failed.")
    source_references = _discover_https_references(path)

    findings: list[dict[str, Any]] = []
    counts: Counter[str] = Counter()
    metrics: dict[str, int] = {}
    parser = record["extension"][1:]
    limitations = [
        "This release performs deterministic file-integrity and structural checks.",
        "It does not establish that factual claims are true without independent reference sources.",
        "It does not execute formulas, macros, scripts, links or instructions embedded in the file.",
    ]

    if parser in {"csv", "tsv"}:
        delimiter = "\t" if parser == "tsv" else ","
        rows_checked = cells_checked = empty_cells = duplicate_rows = 0
        type_sets: dict[int, set[str]] = {}
        seen_rows: set[str] = set()
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream, delimiter=delimiter, strict=True)
            try:
                header = next(reader, None)
                if header is None:
                    _append_finding(
                        findings, counts, code="empty_file", severity="error",
                        location="header", detail="The file contains no rows."
                    )
                    header = []
                metrics["columns"] = len(header)
                seen_headers: set[str] = set()
                for index, name in enumerate(header, start=1):
                    normalized = name.strip().casefold()
                    if not normalized:
                        _append_finding(
                            findings, counts, code="blank_header", severity="error",
                            location=f"column:{index}", detail="Column header is empty."
                        )
                    elif normalized in seen_headers:
                        _append_finding(
                            findings, counts, code="duplicate_header", severity="error",
                            location=f"column:{index}", detail="Column header is duplicated."
                        )
                    seen_headers.add(normalized)
                for row_number, row in enumerate(reader, start=2):
                    rows_checked += 1
                    cells_checked += len(row)
                    if not row or all(cell == "" for cell in row):
                        _append_finding(
                            findings, counts, code="empty_row", severity="warning",
                            location=f"row:{row_number}", detail="Entire data row is empty."
                        )
                    if len(row) != len(header):
                        _append_finding(
                            findings, counts, code="row_width_mismatch", severity="error",
                            location=f"row:{row_number}",
                            detail=f"Expected {len(header)} cells but found {len(row)}."
                        )
                    row_digest = hashlib.sha256(
                        _canonical_json(row).encode("utf-8")
                    ).hexdigest()
                    if row_digest in seen_rows:
                        duplicate_rows += 1
                        _append_finding(
                            findings, counts, code="duplicate_row", severity="warning",
                            location=f"row:{row_number}", detail="A row duplicates an earlier data row."
                        )
                    seen_rows.add(row_digest)
                    for column_index, cell in enumerate(row):
                        if cell == "":
                            empty_cells += 1
                            continue
                        type_sets.setdefault(column_index, set()).add(_value_type(cell))
                    if heartbeat and row_number % 5000 == 0:
                        heartbeat()
            except (csv.Error, UnicodeError) as exc:
                error_code = "csv_parse_error" if isinstance(exc, csv.Error) else "invalid_text_encoding"
                _append_finding(
                    findings, counts, code=error_code, severity="error",
                    location=f"row:{reader.line_num}", detail=str(exc)[:300]
                )
        for index, observed in type_sets.items():
            if len(observed) > 1:
                _append_finding(
                    findings, counts, code="mixed_column_types", severity="warning",
                    location=f"column:{index + 1}",
                    detail="Column contains multiple inferred value types: " + ", ".join(sorted(observed))
                )
        metrics.update({
            "rows_checked": rows_checked, "cells_checked": cells_checked,
            "empty_cells": empty_cells, "duplicate_rows": duplicate_rows,
        })

    elif parser == "json":
        try:
            with path.open("r", encoding="utf-8-sig") as stream:
                value = json.load(
                    stream, object_pairs_hook=_duplicate_key_guard,
                    parse_constant=_reject_nonfinite
                )
            nodes, scalar_values = _json_counts(value)
            metrics.update({"nodes_checked": nodes, "scalar_values_checked": scalar_values})
        except (UnicodeError, json.JSONDecodeError, DuplicateJSONKey, FileIntakeError) as exc:
            _append_finding(
                findings, counts, code="invalid_json", severity="error",
                location="document", detail=str(exc)[:500]
            )

    elif parser == "jsonl":
        line_count = valid_lines = nodes_checked = 0
        with path.open("r", encoding="utf-8-sig") as stream:
            for line_number, line in enumerate(stream, start=1):
                line_count += 1
                if not line.strip():
                    _append_finding(
                        findings, counts, code="blank_jsonl_line", severity="warning",
                        location=f"line:{line_number}", detail="Blank JSON Lines record."
                    )
                    continue
                try:
                    value = json.loads(
                        line, object_pairs_hook=_duplicate_key_guard,
                        parse_constant=_reject_nonfinite
                    )
                    nodes, _ = _json_counts(value)
                    nodes_checked += nodes
                    valid_lines += 1
                except (json.JSONDecodeError, DuplicateJSONKey, FileIntakeError) as exc:
                    _append_finding(
                        findings, counts, code="invalid_jsonl_record", severity="error",
                        location=f"line:{line_number}", detail=str(exc)[:300]
                    )
                if heartbeat and line_number % 5000 == 0:
                    heartbeat()
        metrics.update({
            "lines_checked": line_count, "valid_records": valid_lines,
            "nodes_checked": nodes_checked,
        })

    elif parser == "xml":
        raw = path.read_bytes()
        if b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():
            _append_finding(
                findings, counts, code="xml_dtd_blocked", severity="error",
                location="document", detail="DTD and entity declarations are blocked."
            )
        else:
            try:
                root = ET.fromstring(raw)
                elements = list(root.iter())
                metrics.update({
                    "elements_checked": len(elements),
                    "attributes_checked": sum(len(element.attrib) for element in elements),
                    "text_nodes_checked": sum(bool((element.text or "").strip()) for element in elements),
                })
            except ET.ParseError as exc:
                _append_finding(
                    findings, counts, code="invalid_xml", severity="error",
                    location="document", detail=str(exc)[:300]
                )

    else:
        try:
            text = path.read_text(encoding="utf-8-sig")
            lines = text.splitlines()
            invalid_controls = sum(
                1 for character in text
                if ord(character) < 32 and character not in "\n\r\t"
            )
            metrics.update({
                "characters_checked": len(text),
                "lines_checked": len(lines),
                "empty_lines": sum(not line.strip() for line in lines),
                "control_characters": invalid_controls,
            })
            if invalid_controls:
                _append_finding(
                    findings, counts, code="control_characters", severity="warning",
                    location="document", detail=f"Found {invalid_controls} unexpected control characters."
                )
        except UnicodeError as exc:
            _append_finding(
                findings, counts, code="invalid_text_encoding", severity="error",
                location="document", detail=str(exc)[:300]
            )

    error_count = sum(1 for item in findings if item["severity"] == "error")
    warning_count = sum(1 for item in findings if item["severity"] == "warning")
    total_findings = sum(counts.values())
    status = "issues_found" if error_count else "integrity_passed"
    return {
        "schema_version": 1,
        "file_id": file_id,
        "filename": record["filename"],
        "format": parser,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "source_integrity": {
            "verified": True,
            "sha256": actual_sha,
            "byte_length": actual_length,
        },
        "scope": "structural_and_integrity",
        "status": status,
        "summary": {
            "errors": error_count,
            "warnings": warning_count,
            "findings_total": total_findings,
            "findings_returned": len(findings),
            "findings_truncated": max(0, total_findings - len(findings)),
        },
        "metrics": metrics,
        "finding_counts": dict(sorted(counts.items())),
        "findings": findings,
        "source_references": source_references,
        "external_fact_verification": {
            "status": "not_performed",
            "reason": "Claim extraction and approved independent source connectors are not enabled in this release.",
            "permission_requests": [],
        },
        "limitations": limitations,
    }
