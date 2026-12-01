from __future__ import annotations

import io
import json
import tempfile
import unittest
from pathlib import Path

from noema_core.file_intake import FileIntakeError, FileIntakeStore, audit_uploaded_file


class NoemaFileIntakeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="noema-intake-test-")
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.store = FileIntakeStore(root / "private")
        self.database = root / "jobs.sqlite3"

    def upload(self, name: str, content: bytes):
        return self.store.save_upload(
            io.BytesIO(content),
            content_length=len(content),
            filename=name,
            content_type="application/octet-stream",
        )

    def test_csv_audit_checks_full_rows_headers_empty_values_and_duplicates(self) -> None:
        uploaded = self.upload(
            "measurements.csv",
            b"station,value,value\nA,10,10\nA,10,10\nB,not-a-number\n",
        )
        report = audit_uploaded_file(self.store, uploaded.file_id)

        self.assertTrue(report["source_integrity"]["verified"])
        self.assertEqual(report["source_integrity"]["byte_length"], uploaded.byte_length)
        self.assertEqual(report["metrics"]["rows_checked"], 3)
        self.assertGreater(report["finding_counts"]["duplicate_header"], 0)
        self.assertGreater(report["finding_counts"]["row_width_mismatch"], 0)
        self.assertGreater(report["finding_counts"]["duplicate_row"], 0)
        self.assertEqual(report["status"], "issues_found")
        self.assertEqual(report["scope"], "structural_and_integrity")
        self.assertEqual(report["external_fact_verification"]["status"], "not_performed")

    def test_json_duplicate_keys_and_non_finite_numbers_are_flagged(self) -> None:
        duplicate = self.upload("duplicate.json", b'{"value": 1, "value": 2}')
        duplicate_report = audit_uploaded_file(self.store, duplicate.file_id)
        self.assertEqual(duplicate_report["finding_counts"]["invalid_json"], 1)

        non_finite = self.upload("non-finite.json", b'{"value": NaN}')
        finite_report = audit_uploaded_file(self.store, non_finite.file_id)
        self.assertEqual(finite_report["finding_counts"]["invalid_json"], 1)

    def test_https_source_references_are_discovered_without_being_fetched(self) -> None:
        uploaded = self.upload(
            "references.md",
            b"Source: https://example.org/dataset,\nAgain: https://example.org/dataset\n"
            b"Credential URL: https://user:secret@example.org/private\n",
        )
        report = audit_uploaded_file(self.store, uploaded.file_id)
        references = report["source_references"]

        self.assertEqual(references["found_count"], 1)
        self.assertEqual(references["items"][0]["url"], "https://example.org/dataset")
        self.assertEqual(references["items"][0]["status"], "owner_review_required")
        self.assertEqual(report["external_fact_verification"]["status"], "not_performed")

    def test_jsonl_checks_each_record(self) -> None:
        uploaded = self.upload("records.jsonl", b'{"id":1}\nnot-json\n{"id":2}\n')
        report = audit_uploaded_file(self.store, uploaded.file_id)
        self.assertEqual(report["metrics"]["lines_checked"], 3)
        self.assertEqual(report["metrics"]["valid_records"], 2)
        self.assertEqual(report["finding_counts"]["invalid_jsonl_record"], 1)

    def test_xml_dtd_and_entity_declarations_are_blocked(self) -> None:
        uploaded = self.upload(
            "document.xml",
            b'<!DOCTYPE root [<!ENTITY x "unsafe">]><root>&x;</root>',
        )
        report = audit_uploaded_file(self.store, uploaded.file_id)
        self.assertEqual(report["finding_counts"]["xml_dtd_blocked"], 1)
        self.assertEqual(report["status"], "issues_found")

    def test_report_is_saved_and_reverified_by_hash(self) -> None:
        uploaded = self.upload("notes.txt", "alpha\nbeta\n".encode())
        report = audit_uploaded_file(self.store, uploaded.file_id)
        digest = self.store.save_report(uploaded.file_id, report)

        self.assertEqual(len(digest), 64)
        self.assertEqual(self.store.get_report(uploaded.file_id)["file_id"], uploaded.file_id)
        self.assertEqual(self.store.get_file(uploaded.file_id).status, "succeeded")

        report_path = self.store.reports_dir / f"{uploaded.file_id}.json"
        report_path.write_text("{}", encoding="utf-8")
        with self.assertRaises(FileIntakeError):
            self.store.get_report(uploaded.file_id)

    def test_source_object_tampering_is_detected(self) -> None:
        uploaded = self.upload("records.csv", b"id,value\n1,10\n")
        object_path = self.store.objects_dir / f"{uploaded.file_id}.csv"
        object_path.write_bytes(b"id,value\n1,999\n")
        with self.assertRaises(FileIntakeError):
            audit_uploaded_file(self.store, uploaded.file_id)

    def test_upload_rejects_unknown_formats_empty_files_and_oversized_payloads(self) -> None:
        with self.assertRaises(FileIntakeError):
            self.upload("program.exe", b"not permitted")
        with self.assertRaises(FileIntakeError):
            self.store.save_upload(
                io.BytesIO(b""),
                content_length=0,
                filename="empty.txt",
            )
        with self.assertRaises(FileIntakeError):
            FileIntakeStore(
                Path(self.temp.name) / "tiny",
                max_upload_bytes=4,
            ).save_upload(
                io.BytesIO(b"12345"),
                content_length=5,
                filename="large.txt",
            )

    def test_licensed_source_access_requires_owner_decision_and_audits_it(self) -> None:
        uploaded = self.upload("source.txt", b"source metadata")
        request = self.store.create_access_request(
            file_id=uploaded.file_id,
            resource_url="https://example.org/data",
            source_class="licensed",
            scopes=["read_metadata", "read_content"],
            purpose="Verify source data provenance",
            rationale="A cited source is needed to compare the uploaded table.",
        )
        self.assertEqual(request["status"], "pending")
        self.assertEqual(request["approved_scopes"], [])

        approved = self.store.decide_access_request(
            request["request_id"],
            decision="approve",
            approved_scopes=["read_metadata"],
            expires_in_days=7,
            actor="owner",
        )
        self.assertEqual(approved["status"], "approved")
        self.assertEqual(approved["approved_scopes"], ["read_metadata"])
        self.assertGreater(approved["expires_at"], approved["decided_at"])

        audit = self.store.verify_permission_audit()
        self.assertTrue(audit["valid"])
        self.assertEqual(audit["event_count"], 2)

    def test_access_requests_cannot_bypass_unknown_classes_or_add_permissions(self) -> None:
        uploaded = self.upload("source.txt", b"source metadata")
        with self.assertRaises(FileIntakeError):
            self.store.create_access_request(
                file_id=uploaded.file_id,
                resource_url="https://example.org/data",
                source_class="unknown",
                scopes=["read_content"],
                purpose="Test",
                rationale="Test",
            )

        request = self.store.create_access_request(
            file_id=uploaded.file_id,
            resource_url="https://example.org/data",
            source_class="user_authorized",
            scopes=["read_content"],
            purpose="Test",
            rationale="Test",
        )
        with self.assertRaises(FileIntakeError):
            self.store.decide_access_request(
                request["request_id"],
                decision="approve",
                approved_scopes=["write", "read_content"],
            )
        denied = self.store.decide_access_request(
            request["request_id"], decision="deny"
        )
        self.assertEqual(denied["status"], "denied")
        self.assertEqual(denied["approved_scopes"], [])


if __name__ == "__main__":
    unittest.main()
