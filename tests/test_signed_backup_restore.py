from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from noema_core.jobs import InvalidJob, JobQueue
from noema_core.verified_restore import restore_from_signed_backup


KEY_ID = "synthetic-signed-restore-key"


class SignedBackupRestoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="noema-signed-restore-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.live_db = self.root / "live.sqlite3"
        self.queue = JobQueue(self.live_db)
        job = self.queue.enqueue(
            "system.signed-restore-test",
            {"revision": 1, "fixture": "synthetic"},
            idempotency_key="signed-restore-test-v1",
            actor="test",
            now=100.0,
        )
        claimed = self.queue.claim_next("test-worker", now=100.0)
        assert claimed is not None
        self.job = self.queue.complete(
            job.job_id,
            "test-worker",
            claimed.lease_token,
            {"ok": True},
            now=101.0,
        )
        self.plaintext_path = self.root / "backup.sqlite3"
        self.snapshot = self.queue.backup_to(self.plaintext_path)
        self.ciphertext = b"synthetic ciphertext fixture; no real encryption is performed"
        self.ciphertext_path = self.root / "backup.sqlite3.age"
        self.ciphertext_path.write_bytes(self.ciphertext)

        self.private_key = Ed25519PrivateKey.generate()
        self.public_key = self.private_key.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
        self.trusted_keys = {KEY_ID: self.public_key}
        self.manifest_bytes = self._manifest_bytes()
        self.signature_bytes = self.private_key.sign(self.manifest_bytes)

    def _manifest_bytes(self) -> bytes:
        document = {
            "format_version": 1,
            "backup_id": "noema-0123456789abcdef0123456789abcdef",
            "created_at_utc": "2026-11-29T00:00:00Z",
            "application_commit": "50aac5e905fcf09b13c433acd82824d56c5d9231",
            "database_schema_version": 1,
            "sqlite_version": sqlite3.sqlite_version,
            "plaintext": {
                "sha256": self.snapshot.sha256,
                "byte_length": self.snapshot.byte_length,
            },
            "ciphertext": {
                "sha256": hashlib.sha256(self.ciphertext).hexdigest(),
                "byte_length": len(self.ciphertext),
            },
            "queue_job_count": self.snapshot.job_count,
            "audit_event_count": self.snapshot.audit_event_count,
            "audit_last_hash": self.snapshot.audit_last_hash,
            "encryption": {
                "format": "age-v1",
                "recipient_key_ids": ["synthetic-recipient-01"],
            },
            "signature": {
                "format": "ed25519-raw",
                "signing_key_id": KEY_ID,
            },
            "object_version_id": "synthetic-object-version-01",
            "retention_policy_id": "synthetic-retention-policy-30d",
        }
        return json.dumps(document, sort_keys=True, separators=(",", ":")).encode("utf-8")

    def _signed_manifest(self, **changes) -> tuple[bytes, bytes]:
        document = json.loads(self.manifest_bytes)
        document.update(changes)
        payload = json.dumps(document, sort_keys=True, separators=(",", ":")).encode("utf-8")
        return payload, self.private_key.sign(payload)

    def restore(self, destination: Path, **overrides):
        arguments = {
            "manifest_bytes": self.manifest_bytes,
            "signature_bytes": self.signature_bytes,
            "trusted_public_keys": self.trusted_keys,
            "plaintext_path": self.plaintext_path,
            "ciphertext_path": self.ciphertext_path,
            "destination_path": destination,
            "max_total_temporary_bytes": self.snapshot.byte_length * 3,
        }
        arguments.update(overrides)
        return restore_from_signed_backup(**arguments)

    def test_signed_restore_verifies_both_artifacts_and_restores_integrity(self) -> None:
        destination = self.root / "restored.sqlite3"
        result = self.restore(destination)
        restored = JobQueue(destination)
        self.assertEqual(result.backup_id, "noema-0123456789abcdef0123456789abcdef")
        self.assertEqual(result.signing_key_id, KEY_ID)
        self.assertEqual(result.manifest_sha256, hashlib.sha256(self.manifest_bytes).hexdigest())
        self.assertEqual(result.plaintext_sha256, self.snapshot.sha256)
        self.assertEqual(result.ciphertext_sha256, hashlib.sha256(self.ciphertext).hexdigest())
        self.assertEqual(result.snapshot.path, str(destination.resolve()))
        self.assertEqual(restored.get(self.job.job_id).status, "succeeded")
        self.assertTrue(restored.integrity_check()["valid"])

    def test_signed_database_metadata_must_match_staged_sqlite_before_destination_creation(self) -> None:
        cases = {
            "database_schema_version": 2,
            "queue_job_count": self.snapshot.job_count + 1,
            "audit_event_count": self.snapshot.audit_event_count + 1,
            "audit_last_hash": "f" * 64,
        }
        for field, value in cases.items():
            with self.subTest(field=field):
                manifest_bytes, signature_bytes = self._signed_manifest(**{field: value})
                destination = self.root / f"mismatch-{field}.sqlite3"
                with self.assertRaisesRegex((InvalidJob, ValueError), field):
                    self.restore(
                        destination,
                        manifest_bytes=manifest_bytes,
                        signature_bytes=signature_bytes,
                    )
                self.assertFalse(destination.exists())

    def test_wrong_trusted_key_fails_before_destination_creation(self) -> None:
        wrong_key = Ed25519PrivateKey.generate().public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
        destination = self.root / "wrong-key.sqlite3"
        with self.assertRaisesRegex(ValueError, "signature is invalid"):
            self.restore(destination, trusted_public_keys={KEY_ID: wrong_key})
        self.assertFalse(destination.exists())

    def test_manifest_tampering_fails_before_destination_creation(self) -> None:
        destination = self.root / "tampered-manifest.sqlite3"
        with self.assertRaisesRegex(ValueError, "signature is invalid"):
            self.restore(destination, manifest_bytes=self.manifest_bytes + b" ")
        self.assertFalse(destination.exists())

    def test_tampered_plaintext_is_rejected(self) -> None:
        self.plaintext_path.write_bytes(self.plaintext_path.read_bytes() + b"tamper")
        destination = self.root / "tampered-plain.sqlite3"
        with self.assertRaisesRegex(ValueError, "plaintext artifact byte length mismatch"):
            self.restore(destination)
        self.assertFalse(destination.exists())

    def test_tampered_ciphertext_is_rejected_before_restore(self) -> None:
        self.ciphertext_path.write_bytes(self.ciphertext + b"tamper")
        destination = self.root / "tampered-cipher.sqlite3"
        with self.assertRaisesRegex(ValueError, "ciphertext artifact byte length mismatch"):
            self.restore(destination)
        self.assertFalse(destination.exists())

    def test_budget_is_checked_before_artifact_reads(self) -> None:
        destination = self.root / "budget.sqlite3"
        with patch("noema_core.verified_restore.verify_backup_artifacts") as verify_artifacts:
            with self.assertRaisesRegex(InvalidJob, "temporary-storage budget"):
                self.restore(
                    destination,
                    max_total_temporary_bytes=self.snapshot.byte_length * 2,
                )
        verify_artifacts.assert_not_called()
        self.assertFalse(destination.exists())

    def test_path_swap_after_verification_restores_only_staged_signed_bytes(self) -> None:
        replacement = self.root / "replacement.bin"
        replacement.write_bytes(b"attacker-controlled replacement")
        from noema_core import verified_restore

        real_open = verified_restore.open_verified_artifact

        @contextmanager
        def stage_then_replace(*args, **kwargs):
            with real_open(*args, **kwargs) as staged:
                os.replace(replacement, self.plaintext_path)
                yield staged

        destination = self.root / "path-swap.sqlite3"
        with patch(
            "noema_core.verified_restore.open_verified_artifact",
            side_effect=stage_then_replace,
        ):
            result = self.restore(destination)
        restored = JobQueue(destination)
        self.assertEqual(restored.get(self.job.job_id).status, "succeeded")
        self.assertEqual(result.snapshot.path, str(destination.resolve()))
        self.assertEqual(self.plaintext_path.read_bytes(), b"attacker-controlled replacement")

    def test_existing_destination_is_never_overwritten(self) -> None:
        destination = self.root / "existing.sqlite3"
        destination.write_text("preserve", encoding="utf-8")
        with self.assertRaises(InvalidJob):
            self.restore(destination)
        self.assertEqual(destination.read_text(encoding="utf-8"), "preserve")


if __name__ == "__main__":
    unittest.main()
