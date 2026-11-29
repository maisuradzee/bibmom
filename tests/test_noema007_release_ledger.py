from __future__ import annotations

import json
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

from noema_core.noema007_release_ledger import (
    BatchIdentityConflict,
    PopulationFamilyAlreadyReleased,
    ReleaseLedgerError,
    SQLiteAggregateReleaseLedger,
)


def kwargs(batch_id="batch-1", family="family-1", **overrides):
    values = {
        "batch_id": batch_id,
        "protected_population_family_id": family,
        "source_digest": "1" * 64,
        "query_digest": "2" * 64,
        "cohort_digest": "3" * 64,
        "output_digest": "4" * 64,
        "approval_reference_digest": "5" * 64,
        "committed_at_utc": "2026-11-29T05:00:00Z",
    }
    values.update(overrides)
    return values


class ReleaseLedgerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "ledger.sqlite3"
        self.ledger = SQLiteAggregateReleaseLedger(self.db)

    def tearDown(self):
        self.temp.cleanup()

    def test_first_release_and_exact_retry_are_idempotent(self):
        first = self.ledger.commit_release(**kwargs())
        retry = self.ledger.commit_release(**kwargs(committed_at_utc="2026-11-29T06:00:00Z"))
        self.assertEqual(first.status, "committed")
        self.assertEqual(retry.status, "idempotent_retry")
        self.assertEqual(first.batch_digest, retry.batch_digest)
        rows = self.ledger.list_committed()
        self.assertEqual(len(rows), 1)
        root = Path(__file__).resolve().parents[1]
        schema = json.loads((root / "data/noema-007/release-ledger-record.schema.json").read_text())
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(rows[0])

    def test_distinct_batch_for_same_family_is_blocked(self):
        self.ledger.commit_release(**kwargs())
        with self.assertRaises(PopulationFamilyAlreadyReleased):
            self.ledger.commit_release(**kwargs(batch_id="batch-2", output_digest="6" * 64))
        self.assertEqual(len(self.ledger.list_committed()), 1)

    def test_same_batch_id_with_changed_metadata_is_blocked(self):
        self.ledger.commit_release(**kwargs())
        with self.assertRaises(BatchIdentityConflict):
            self.ledger.commit_release(**kwargs(output_digest="6" * 64))

    def test_invalid_digests_identifiers_and_timestamps_fail_closed(self):
        with self.assertRaisesRegex(ReleaseLedgerError, "SHA-256"):
            self.ledger.commit_release(**kwargs(source_digest="not-a-digest"))
        with self.assertRaisesRegex(ReleaseLedgerError, "opaque identifier"):
            self.ledger.commit_release(**kwargs(family="name@example.com"))
        with self.assertRaisesRegex(ReleaseLedgerError, "UTC timestamp"):
            self.ledger.commit_release(**kwargs(committed_at_utc="2026-11-29T09:00:00+04:00"))
        self.assertEqual(self.ledger.list_committed(), [])

    def test_concurrent_distinct_batches_allow_exactly_one_commit(self):
        workers = 8
        barrier = threading.Barrier(workers)

        def submit(index):
            barrier.wait(timeout=5)
            try:
                return self.ledger.commit_release(
                    **kwargs(
                        batch_id="batch-" + str(index),
                        family="shared-family",
                        output_digest=format(index, "064x"),
                    )
                ).status
            except PopulationFamilyAlreadyReleased:
                return "blocked"

        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(submit, range(workers)))
        self.assertEqual(results.count("committed"), 1)
        self.assertEqual(results.count("blocked"), workers - 1)
        self.assertEqual(len(self.ledger.list_committed()), 1)

    def test_unrelated_population_families_can_commit(self):
        self.ledger.commit_release(**kwargs(batch_id="batch-a", family="family-a"))
        self.ledger.commit_release(
            **kwargs(batch_id="batch-b", family="family-b", output_digest="6" * 64)
        )
        self.assertEqual(len(self.ledger.list_committed()), 2)


if __name__ == "__main__":
    unittest.main()
