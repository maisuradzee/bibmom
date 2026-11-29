"""Local transactional reference ledger for NOEMA-007 aggregate releases.

This single-host SQLite prototype stores metadata digests only. It is not a
distributed ledger, differential-privacy mechanism, approval authenticator or
rollback-resistant control plane.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import math
import re
import sqlite3
from pathlib import Path
from typing import Literal


class ReleaseLedgerError(ValueError):
    """Base validation or release-policy error."""


class PopulationFamilyAlreadyReleased(ReleaseLedgerError):
    """A distinct batch already consumed this protected population family."""


class BatchIdentityConflict(ReleaseLedgerError):
    """A batch identifier was reused with different metadata."""


_HEX_256 = re.compile(r"^[0-9a-f]{64}$")
_OPAQUE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS noema007_release_ledger (
    batch_id TEXT PRIMARY KEY,
    protected_population_family_id TEXT NOT NULL UNIQUE,
    source_digest TEXT NOT NULL CHECK(length(source_digest) = 64),
    query_digest TEXT NOT NULL CHECK(length(query_digest) = 64),
    cohort_digest TEXT NOT NULL CHECK(length(cohort_digest) = 64),
    output_digest TEXT NOT NULL CHECK(length(output_digest) = 64),
    approval_reference_digest TEXT NOT NULL CHECK(length(approval_reference_digest) = 64),
    batch_digest TEXT NOT NULL CHECK(length(batch_digest) = 64),
    committed_at_utc TEXT NOT NULL
);
"""


@dataclass(frozen=True)
class ReleaseCommit:
    status: Literal["committed", "idempotent_retry"]
    batch_id: str
    protected_population_family_id: str
    batch_digest: str
    committed_at_utc: str


def _validate_id(value: object, field: str) -> str:
    if not isinstance(value, str) or not _OPAQUE_ID.fullmatch(value):
        raise ReleaseLedgerError(field + " must be a bounded opaque identifier")
    return value


def _validate_digest(value: object, field: str) -> str:
    if not isinstance(value, str) or not _HEX_256.fullmatch(value):
        raise ReleaseLedgerError(field + " must be a lowercase SHA-256 hex digest")
    return value


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _validate_timestamp(value: object) -> str:
    if not isinstance(value, str) or not value.endswith("Z"):
        raise ReleaseLedgerError("committed_at_utc must be an ISO-8601 UTC timestamp ending in Z")
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise ReleaseLedgerError("committed_at_utc must be a valid ISO-8601 timestamp") from exc
    if parsed.utcoffset() != timezone.utc.utcoffset(parsed):
        raise ReleaseLedgerError("committed_at_utc must use UTC")
    return value


class SQLiteAggregateReleaseLedger:
    """Fail-closed, one-distinct-batch-per-family ledger for local prototyping.

    The family ID must be assigned by a trusted planner and remain stable
    across overlapping cohorts, windows and snapshots. This class cannot
    prove that assignment is correct.
    """

    def __init__(self, database_path: str | Path, *, timeout_seconds: float = 10.0):
        if not isinstance(timeout_seconds, (int, float)) or not math.isfinite(timeout_seconds) or timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be finite and positive")
        self.database_path = str(database_path)
        self.timeout_seconds = float(timeout_seconds)
        Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        connection = self._connect()
        try:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.executescript(_SCHEMA)
        finally:
            connection.close()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(
            self.database_path,
            timeout=self.timeout_seconds,
            isolation_level=None,
        )
        connection.execute("PRAGMA busy_timeout = " + str(int(self.timeout_seconds * 1000)))
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA synchronous = FULL")
        return connection

    @staticmethod
    def _batch_digest(fields: dict[str, str]) -> str:
        canonical = "\n".join(key + "=" + fields[key] for key in sorted(fields)).encode("utf-8")
        return hashlib.sha256(canonical).hexdigest()

    def commit_release(
        self,
        *,
        batch_id: str,
        protected_population_family_id: str,
        source_digest: str,
        query_digest: str,
        cohort_digest: str,
        output_digest: str,
        approval_reference_digest: str,
        committed_at_utc: str | None = None,
    ) -> ReleaseCommit:
        fields = {
            "batch_id": _validate_id(batch_id, "batch_id"),
            "protected_population_family_id": _validate_id(
                protected_population_family_id, "protected_population_family_id"
            ),
            "source_digest": _validate_digest(source_digest, "source_digest"),
            "query_digest": _validate_digest(query_digest, "query_digest"),
            "cohort_digest": _validate_digest(cohort_digest, "cohort_digest"),
            "output_digest": _validate_digest(output_digest, "output_digest"),
            "approval_reference_digest": _validate_digest(
                approval_reference_digest, "approval_reference_digest"
            ),
        }
        timestamp = _validate_timestamp(committed_at_utc or _utc_now())
        digest_fields = {key: value for key, value in fields.items() if key != "batch_id"}
        batch_digest = self._batch_digest(digest_fields)
        connection = self._connect()
        try:
            connection.execute("BEGIN IMMEDIATE")
            existing = connection.execute(
                "SELECT batch_id, protected_population_family_id, source_digest, query_digest, "
                "cohort_digest, output_digest, approval_reference_digest, batch_digest, committed_at_utc "
                "FROM noema007_release_ledger WHERE batch_id = ?",
                (fields["batch_id"],),
            ).fetchone()
            if existing:
                stored = {
                    "batch_id": existing[0],
                    "protected_population_family_id": existing[1],
                    "source_digest": existing[2],
                    "query_digest": existing[3],
                    "cohort_digest": existing[4],
                    "output_digest": existing[5],
                    "approval_reference_digest": existing[6],
                    "batch_digest": existing[7],
                }
                if stored == {**fields, "batch_digest": batch_digest}:
                    connection.execute("COMMIT")
                    return ReleaseCommit(
                        "idempotent_retry",
                        fields["batch_id"],
                        fields["protected_population_family_id"],
                        batch_digest,
                        existing[8],
                    )
                raise BatchIdentityConflict("batch_id already exists with different release metadata")

            family = connection.execute(
                "SELECT batch_id FROM noema007_release_ledger "
                "WHERE protected_population_family_id = ?",
                (fields["protected_population_family_id"],),
            ).fetchone()
            if family:
                raise PopulationFamilyAlreadyReleased(
                    "a distinct batch is already committed for this protected population family"
                )

            connection.execute(
                "INSERT INTO noema007_release_ledger "
                "(batch_id, protected_population_family_id, source_digest, query_digest, "
                "cohort_digest, output_digest, approval_reference_digest, batch_digest, committed_at_utc) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    fields["batch_id"],
                    fields["protected_population_family_id"],
                    fields["source_digest"],
                    fields["query_digest"],
                    fields["cohort_digest"],
                    fields["output_digest"],
                    fields["approval_reference_digest"],
                    batch_digest,
                    timestamp,
                ),
            )
            connection.execute("COMMIT")
            return ReleaseCommit(
                "committed",
                fields["batch_id"],
                fields["protected_population_family_id"],
                batch_digest,
                timestamp,
            )
        except sqlite3.IntegrityError as exc:
            if connection.in_transaction:
                connection.execute("ROLLBACK")
            raise PopulationFamilyAlreadyReleased(
                "protected population family is already committed"
            ) from exc
        except Exception:
            if connection.in_transaction:
                connection.execute("ROLLBACK")
            raise
        finally:
            connection.close()

    def list_committed(self) -> list[dict[str, str]]:
        connection = self._connect()
        try:
            rows = connection.execute(
                "SELECT batch_id, protected_population_family_id, source_digest, query_digest, "
                "cohort_digest, output_digest, approval_reference_digest, batch_digest, committed_at_utc "
                "FROM noema007_release_ledger ORDER BY committed_at_utc, batch_id"
            ).fetchall()
        finally:
            connection.close()
        keys = (
            "batch_id",
            "protected_population_family_id",
            "source_digest",
            "query_digest",
            "cohort_digest",
            "output_digest",
            "approval_reference_digest",
            "batch_digest",
            "committed_at_utc",
        )
        return [dict(zip(keys, row)) for row in rows]
