"""Restore a SQLite backup from the exact bytes returned by the verifier.

The caller must obtain the expected digest/length from independently trusted
metadata (for example, after detached-signature verification). This wrapper
stages the verified bytes into a private named file because SQLite opens its
source by pathname. It never reopens the original, mutable source path.
"""
from __future__ import annotations

import hashlib
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

from .backup_manifest import open_verified_artifact, verify_backup_artifacts, verify_signed_backup_manifest
from .jobs import DatabaseSnapshot, InvalidJob, JobQueue

_COPY_CHUNK_BYTES = 1024 * 1024


def restore_from_verified_artifact(
    source_path: str | os.PathLike[str],
    destination_path: str | os.PathLike[str],
    *,
    expected_sha256: str,
    expected_byte_length: int,
    max_total_temporary_bytes: int,
    busy_timeout_ms: int = 30_000,
    expected_database_metadata: Mapping[str, int | str] | None = None,
) -> DatabaseSnapshot:
    """Restore only the byte sequence that passed open_verified_artifact.

    Peak temporary storage is conservatively budgeted as three artifact-sized
    copies: the anonymous verified handle, this private named staging file and
    JobQueue's own atomic SQLite snapshot. The caller must approve that budget.
    This is local staging only; it does not authenticate metadata, decrypt an
    artifact, or provide off-host rollback protection.
    """
    if isinstance(expected_byte_length, bool) or not isinstance(expected_byte_length, int) or expected_byte_length < 1:
        raise InvalidJob("expected_byte_length must be a positive integer")
    if isinstance(max_total_temporary_bytes, bool) or not isinstance(max_total_temporary_bytes, int) or max_total_temporary_bytes < 1:
        raise InvalidJob("max_total_temporary_bytes must be a positive integer")
    if expected_byte_length * 3 > max_total_temporary_bytes:
        raise InvalidJob("verified restore would exceed the approved total temporary-storage budget")
    if isinstance(busy_timeout_ms, bool) or not isinstance(busy_timeout_ms, int) or not 1 <= busy_timeout_ms <= 120_000:
        raise InvalidJob("busy_timeout_ms must be between 1 and 120000")

    source = Path(source_path).expanduser()
    destination = JobQueue._new_destination_path(destination_path)
    if source.resolve() == destination:
        raise InvalidJob("Restore source and destination must be different files")

    with open_verified_artifact(
        source,
        expected_sha256,
        expected_byte_length,
        max_staged_byte_length=expected_byte_length,
    ) as verified:
        destination.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(
            prefix=f".{destination.name}.verified-",
            dir=destination.parent,
        ) as temporary_name:
            temporary_directory = Path(temporary_name)
            if os.name == "posix":
                os.chmod(temporary_directory, 0o700)
            staged_path = temporary_directory / "verified-source.sqlite3"
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
            flags |= getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
            descriptor = os.open(staged_path, flags, 0o600)
            try:
                if os.name == "posix":
                    os.fchmod(descriptor, 0o600)
                target_handle = os.fdopen(descriptor, "wb", closefd=True)
            except Exception:
                try:
                    os.close(descriptor)
                except OSError:
                    pass
                raise
            digest = hashlib.sha256()
            byte_length = 0
            with target_handle as target:
                verified.seek(0)
                while True:
                    chunk = verified.read(_COPY_CHUNK_BYTES)
                    if not chunk:
                        break
                    byte_length += len(chunk)
                    if byte_length > expected_byte_length:
                        raise InvalidJob("verified staging copy exceeds expected byte length")
                    written = target.write(chunk)
                    if written != len(chunk):
                        raise OSError("short write while copying verified restore bytes")
                    digest.update(chunk)
                target.flush()
                os.fsync(target.fileno())
            if byte_length != expected_byte_length or digest.hexdigest() != expected_sha256:
                raise InvalidJob("private restore staging copy failed digest/length verification")
            if expected_database_metadata is not None:
                report = JobQueue._verify_database_file(
                    staged_path,
                    busy_timeout_ms=busy_timeout_ms,
                )
                if not report["valid"]:
                    raise InvalidJob("staged SQLite database failed integrity validation")
                manifest_to_report = {
                    "queue_job_count": "job_count",
                    "audit_event_count": "audit_event_count",
                    "audit_last_hash": "audit_last_hash",
                }
                for manifest_key, report_key in manifest_to_report.items():
                    if expected_database_metadata.get(manifest_key) != report[report_key]:
                        raise InvalidJob(
                            f"signed manifest {manifest_key} does not match staged SQLite metadata"
                        )
            return JobQueue.restore_from_backup(
                staged_path,
                destination,
                busy_timeout_ms=busy_timeout_ms,
            )



@dataclass(frozen=True)
class SignedBackupRestoreResult:
    """Result of a locally verified restore from signed backup metadata."""

    snapshot: DatabaseSnapshot
    backup_id: str
    signing_key_id: str
    manifest_sha256: str
    plaintext_sha256: str
    ciphertext_sha256: str


def restore_from_signed_backup(
    manifest_bytes: bytes,
    signature_bytes: bytes,
    trusted_public_keys: Mapping[str, bytes],
    plaintext_path: str | os.PathLike[str],
    ciphertext_path: str | os.PathLike[str],
    destination_path: str | os.PathLike[str],
    *,
    max_total_temporary_bytes: int,
    busy_timeout_ms: int = 30_000,
    schema_path: str | Path | None = None,
) -> SignedBackupRestoreResult:
    """Verify signed metadata and both artifacts, then restore the signed plaintext.

    The public keys must be provisioned independently of the manifest and
    backup object. The function verifies the exact manifest bytes, hashes both
    plaintext and ciphertext artifacts against that signed manifest, and then
    passes the signed plaintext digest/length to the lower-level restore path,
    which stages and re-verifies the exact bytes it consumes.

    This does not decrypt ciphertext, authenticate provider object versions or
    retention, prove freshness/newest-generation status, manage key revocation,
    or establish off-host disaster-recovery readiness. The ciphertext is
    integrity-checked but is not used as the SQLite restore input.
    """
    if (
        isinstance(max_total_temporary_bytes, bool)
        or not isinstance(max_total_temporary_bytes, int)
        or max_total_temporary_bytes < 1
    ):
        raise InvalidJob("max_total_temporary_bytes must be a positive integer")
    if (
        isinstance(busy_timeout_ms, bool)
        or not isinstance(busy_timeout_ms, int)
        or not 1 <= busy_timeout_ms <= 120_000
    ):
        raise InvalidJob("busy_timeout_ms must be between 1 and 120000")

    effective_schema = schema_path or Path(__file__).resolve().parents[1] / "data" / "noema-backup-manifest.schema.json"
    verified = verify_signed_backup_manifest(
        manifest_bytes,
        signature_bytes,
        trusted_public_keys,
        schema_path=effective_schema,
    )
    manifest = verified["manifest"]
    if manifest["database_schema_version"] != 1:
        raise InvalidJob("signed backup database_schema_version is not supported by this restore implementation")
    plaintext = manifest["plaintext"]
    expected_sha256 = plaintext["sha256"]
    expected_byte_length = plaintext["byte_length"]
    if expected_byte_length * 3 > max_total_temporary_bytes:
        raise InvalidJob(
            "verified restore would exceed the approved total temporary-storage budget"
        )

    artifacts = verify_backup_artifacts(
        manifest,
        plaintext_path,
        ciphertext_path,
        schema_path=effective_schema,
    )
    snapshot = restore_from_verified_artifact(
        plaintext_path,
        destination_path,
        expected_sha256=expected_sha256,
        expected_byte_length=expected_byte_length,
        max_total_temporary_bytes=max_total_temporary_bytes,
        busy_timeout_ms=busy_timeout_ms,
        expected_database_metadata={
            "queue_job_count": manifest["queue_job_count"],
            "audit_event_count": manifest["audit_event_count"],
            "audit_last_hash": manifest["audit_last_hash"],
        },
    )
    return SignedBackupRestoreResult(
        snapshot=snapshot,
        backup_id=manifest["backup_id"],
        signing_key_id=verified["signature"]["signing_key_id"],
        manifest_sha256=verified["signature"]["manifest_sha256"],
        plaintext_sha256=artifacts["plaintext"]["sha256"],
        ciphertext_sha256=artifacts["ciphertext"]["sha256"],
    )
