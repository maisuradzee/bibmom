"""Runtime validation for the future NOEMA off-host backup manifest.

Schema validation is deliberately separate from cryptographic verification,
decryption, provider retention checks and SQLite restore validation.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import tempfile
from pathlib import Path
from typing import Any, BinaryIO, Mapping

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SCHEMA = ROOT / "data" / "noema-backup-manifest.schema.json"
_HASH_CHUNK_BYTES = 1024 * 1024


def validate_backup_manifest(document: Any, schema_path: str | Path = DEFAULT_SCHEMA) -> None:
    """Validate one metadata document against the closed Draft 2020-12 contract."""
    path = Path(schema_path)
    schema = json.loads(path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    try:
        errors = sorted(
            validator.iter_errors(document),
            key=lambda error: (tuple(str(part) for part in error.absolute_path), error.message),
        )
    except RecursionError as exc:
        raise ValueError("backup manifest object exceeds schema validation depth") from exc
    if errors:
        details = []
        for error in errors:
            location = "/".join(str(part) for part in error.absolute_path) or "$"
            details.append(f"{location}: {error.message}")
        raise ValueError("backup manifest schema validation failed: " + "; ".join(details))


def _hash_regular_file(path: str | os.PathLike[str]) -> dict[str, int | str]:
    """Hash a regular file through one descriptor and reject obvious mutation races."""
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0)
    flags |= getattr(os, "O_NOFOLLOW", 0)
    flags |= getattr(os, "O_NONBLOCK", 0)
    try:
        descriptor = os.open(os.fspath(path), flags)
    except OSError as exc:
        raise ValueError("artifact cannot be opened safely") from exc

    try:
        before = os.fstat(descriptor)
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("artifact must be a regular file")

        digest = hashlib.sha256()
        byte_length = 0
        with os.fdopen(descriptor, "rb", closefd=False) as stream:
            while True:
                chunk = stream.read(_HASH_CHUNK_BYTES)
                if not chunk:
                    break
                digest.update(chunk)
                byte_length += len(chunk)

        after = os.fstat(descriptor)
        identity_before = (
            before.st_dev, before.st_ino, before.st_size,
            before.st_mtime_ns, before.st_ctime_ns,
        )
        identity_after = (
            after.st_dev, after.st_ino, after.st_size,
            after.st_mtime_ns, after.st_ctime_ns,
        )
        if identity_before != identity_after or byte_length != after.st_size:
            raise ValueError("artifact changed while it was being hashed")

        # The descriptor can still refer to the original inode after the caller's
        # path has been replaced. Check that the final path component still names
        # the same regular file before returning a successful verification.
        try:
            path_after = os.stat(os.fspath(path), follow_symlinks=False)
        except OSError as exc:
            raise ValueError("artifact path changed while it was being hashed") from exc
        if (
            not stat.S_ISREG(path_after.st_mode)
            or (path_after.st_dev, path_after.st_ino) != (after.st_dev, after.st_ino)
        ):
            raise ValueError("artifact path changed while it was being hashed")

        return {"sha256": digest.hexdigest(), "byte_length": byte_length}
    finally:
        os.close(descriptor)


def verify_backup_artifacts(
    document: Any,
    plaintext_path: str | os.PathLike[str],
    ciphertext_path: str | os.PathLike[str],
    schema_path: str | Path = DEFAULT_SCHEMA,
) -> dict[str, dict[str, int | str]]:
    """Validate metadata and compare both artifact files with their declared digests.

    This verifies file bytes and lengths only. It does not authenticate the
    manifest, verify its detached signature, decrypt ciphertext, inspect SQLite,
    or prove remote object versioning/retention.
    """
    validate_backup_manifest(document, schema_path)
    verified: dict[str, dict[str, int | str]] = {}

    for name, path in (
        ("plaintext", plaintext_path),
        ("ciphertext", ciphertext_path),
    ):
        actual = _hash_regular_file(path)
        expected = document[name]
        if actual["byte_length"] != expected["byte_length"]:
            raise ValueError(f"{name} artifact byte length mismatch")
        if actual["sha256"] != expected["sha256"]:
            raise ValueError(f"{name} artifact SHA-256 mismatch")
        verified[name] = actual

    return verified


_SHA256_HEX_RE = re.compile(r"^[0-9a-f]{64}$")


def open_verified_artifact(
    path: str | os.PathLike[str],
    expected_sha256: str,
    expected_byte_length: int,
    *,
    max_staged_byte_length: int,
) -> BinaryIO:
    """Return a rewound private temporary file containing the verified bytes.

    The source is opened once with O_NOFOLLOW where supported, copied to an
    anonymous temporary file while hashing, and checked for metadata mutation.
    The returned handle contains the exact byte sequence that was hashed.
    Restore callers must consume this handle and must not reopen the source path.

    The expected digest/length must come from independently trusted metadata.
    The caller must also supply an independently approved maximum staging size;
    there is deliberately no permissive default. The cap is checked before the
    source is opened and again while bytes are copied.

    This helper does not authenticate a manifest, decrypt ciphertext, verify
    remote retention, or prove a database restore. TemporaryFile may be
    disk-backed; the cap limits resource consumption but is not encryption or
    a secure-erasure guarantee.
    """
    if not isinstance(expected_sha256, str) or not _SHA256_HEX_RE.fullmatch(expected_sha256):
        raise ValueError("expected SHA-256 must be 64 lowercase hexadecimal characters")
    if (
        isinstance(expected_byte_length, bool)
        or not isinstance(expected_byte_length, int)
        or expected_byte_length < 1
    ):
        raise ValueError("expected byte length must be a positive integer")
    if (
        isinstance(max_staged_byte_length, bool)
        or not isinstance(max_staged_byte_length, int)
        or max_staged_byte_length < 1
    ):
        raise ValueError("maximum staged byte length must be a positive integer")
    if expected_byte_length > max_staged_byte_length:
        raise ValueError("artifact byte length exceeds configured staging limit")

    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0)
    flags |= getattr(os, "O_NOFOLLOW", 0)
    flags |= getattr(os, "O_NONBLOCK", 0)
    try:
        descriptor = os.open(os.fspath(path), flags)
    except OSError as exc:
        raise ValueError("artifact cannot be opened safely") from exc

    try:
        before = os.fstat(descriptor)
    except OSError as exc:
        os.close(descriptor)
        raise ValueError("artifact cannot be inspected safely") from exc
    if not stat.S_ISREG(before.st_mode):
        os.close(descriptor)
        raise ValueError("artifact must be a regular file")
    if before.st_size != expected_byte_length:
        os.close(descriptor)
        raise ValueError("artifact byte length mismatch")

    try:
        source = os.fdopen(descriptor, "rb", closefd=True)
    except OSError as exc:
        os.close(descriptor)
        raise ValueError("artifact cannot be opened safely") from exc

    staged: BinaryIO | None = None
    try:
        staged = tempfile.TemporaryFile(mode="w+b")
        digest = hashlib.sha256()
        byte_length = 0
        while True:
            chunk = source.read(_HASH_CHUNK_BYTES)
            if not chunk:
                break
            byte_length += len(chunk)
            if byte_length > expected_byte_length:
                raise ValueError("artifact byte length mismatch")
            if byte_length > max_staged_byte_length:
                raise ValueError("artifact exceeds configured staging limit")
            digest.update(chunk)
            written = staged.write(chunk)
            if written != len(chunk):
                raise OSError("short write while staging verified artifact")

        after = os.fstat(source.fileno())
        identity_before = (
            before.st_dev, before.st_ino, before.st_size,
            before.st_mtime_ns, before.st_ctime_ns,
        )
        identity_after = (
            after.st_dev, after.st_ino, after.st_size,
            after.st_mtime_ns, after.st_ctime_ns,
        )
        if identity_before != identity_after or byte_length != after.st_size:
            raise ValueError("artifact changed while it was being staged")
        if byte_length != expected_byte_length:
            raise ValueError("artifact byte length mismatch")
        if digest.hexdigest() != expected_sha256:
            raise ValueError("artifact SHA-256 mismatch")

        staged.flush()
        staged.seek(0)
        return staged
    except Exception:
        if staged is not None:
            staged.close()
        raise
    finally:
        source.close()


_MAX_MANIFEST_BYTES = 1024 * 1024
_MAX_MANIFEST_JSON_DEPTH = 64


def _check_manifest_json_nesting_depth(text: str) -> None:
    """Reject excessive container nesting before invoking the recursive JSON parser."""
    depth = 0
    in_string = False
    escaped = False
    for character in text:
        if in_string:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == '"':
                in_string = False
            continue
        if character == '"':
            in_string = True
        elif character in "[{":
            depth += 1
            if depth > _MAX_MANIFEST_JSON_DEPTH:
                raise ValueError("manifest JSON nesting exceeds maximum depth 64")
        elif character in "]}":
            if depth:
                depth -= 1


def _reject_duplicate_json_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON object key: {key}")
        result[key] = value
    return result


def _reject_nonstandard_json_constant(value: str) -> None:
    raise ValueError(f"non-standard JSON constant is not permitted: {value}")


def _load_manifest_bytes(
    manifest_bytes: bytes,
    schema_path: str | Path = DEFAULT_SCHEMA,
) -> dict[str, Any]:
    """Parse exact UTF-8 manifest bytes, reject ambiguous JSON, then validate schema."""
    if not isinstance(manifest_bytes, bytes):
        raise ValueError("manifest must be supplied as exact bytes")
    if not manifest_bytes or len(manifest_bytes) > _MAX_MANIFEST_BYTES:
        raise ValueError("manifest byte length is outside the permitted bound")
    try:
        manifest_text = manifest_bytes.decode("utf-8")
        _check_manifest_json_nesting_depth(manifest_text)
        document = json.loads(
            manifest_text,
            object_pairs_hook=_reject_duplicate_json_keys,
            parse_constant=_reject_nonstandard_json_constant,
        )
    except RecursionError as exc:
        raise ValueError("manifest JSON nesting exceeds parser limit") from exc
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("manifest is not valid UTF-8 JSON") from exc
    if not isinstance(document, dict):
        raise ValueError("manifest root must be a JSON object")
    validate_backup_manifest(document, schema_path)
    return document


def _verify_document_signature(
    document: dict[str, Any],
    manifest_bytes: bytes,
    signature_bytes: bytes,
    trusted_public_keys: Mapping[str, bytes],
) -> dict[str, str]:
    signature_metadata = document["signature"]
    if signature_metadata.get("format") != "ed25519-raw":
        raise ValueError("unsupported detached signature format")
    key_id = signature_metadata.get("signing_key_id")
    if not isinstance(key_id, str) or key_id not in trusted_public_keys:
        raise ValueError("unknown signing key identifier")
    public_key_bytes = trusted_public_keys[key_id]
    if not isinstance(public_key_bytes, bytes) or len(public_key_bytes) != 32:
        raise ValueError("trusted Ed25519 public key must contain exactly 32 bytes")
    if not isinstance(signature_bytes, bytes) or len(signature_bytes) != 64:
        raise ValueError("Ed25519 detached signature must contain exactly 64 bytes")

    try:
        from cryptography.exceptions import InvalidSignature
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    except ImportError as exc:
        raise RuntimeError(
            "Ed25519 verification requires the pinned cryptography dependency"
        ) from exc

    try:
        Ed25519PublicKey.from_public_bytes(public_key_bytes).verify(
            signature_bytes, manifest_bytes
        )
    except InvalidSignature as exc:
        raise ValueError("backup manifest signature is invalid") from exc
    except ValueError as exc:
        raise ValueError("trusted Ed25519 public key is invalid") from exc

    return {
        "signing_key_id": key_id,
        "signature_format": "ed25519-raw",
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
    }


def verify_signed_backup_manifest(
    manifest_bytes: bytes,
    signature_bytes: bytes,
    trusted_public_keys: Mapping[str, bytes],
    schema_path: str | Path = DEFAULT_SCHEMA,
) -> dict[str, Any]:
    """Return the strictly parsed manifest only after its exact-byte signature verifies.

    The caller must supply public keys from a separately trusted source. The
    returned manifest is safe to use as signed metadata, but the signature does
    not establish freshness, revocation state, provider retention or that this
    is the newest backup generation.
    """
    document = _load_manifest_bytes(manifest_bytes, schema_path)
    signature_result = _verify_document_signature(
        document, manifest_bytes, signature_bytes, trusted_public_keys
    )
    return {"manifest": document, "signature": signature_result}


def verify_backup_manifest_signature(
    manifest_bytes: bytes,
    signature_bytes: bytes,
    trusted_public_keys: Mapping[str, bytes],
    schema_path: str | Path = DEFAULT_SCHEMA,
) -> dict[str, str]:
    """Verify a detached Ed25519 signature over the exact UTF-8 manifest bytes."""
    return verify_signed_backup_manifest(
        manifest_bytes, signature_bytes, trusted_public_keys, schema_path
    )["signature"]


def verify_signed_backup_artifacts(
    manifest_bytes: bytes,
    signature_bytes: bytes,
    trusted_public_keys: Mapping[str, bytes],
    plaintext_path: str | os.PathLike[str],
    ciphertext_path: str | os.PathLike[str],
    schema_path: str | Path = DEFAULT_SCHEMA,
) -> dict[str, Any]:
    """Authenticate the exact manifest bytes before checking both artifact digests.

    This verifies a detached Ed25519 signature and local byte integrity only. It
    does not decrypt the ciphertext, authenticate provider metadata, prove
    retention/object immutability, validate SQLite contents, or perform a restore.
    """
    verified = verify_signed_backup_manifest(
        manifest_bytes, signature_bytes, trusted_public_keys, schema_path
    )
    artifacts = verify_backup_artifacts(
        verified["manifest"], plaintext_path, ciphertext_path, schema_path
    )
    return {"signature": verified["signature"], "artifacts": artifacts}
