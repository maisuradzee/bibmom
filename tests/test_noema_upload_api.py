from __future__ import annotations

import io
import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from http.client import HTTPConnection
from pathlib import Path
from urllib.parse import quote

from noema_core.file_intake import FileIntakeStore
from noema_core.jobs import JobQueue
from noema_core.service import build_service
from noema_core.upload_api import build_handler


class NoemaUploadApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="noema-api-test-")
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.store = FileIntakeStore(root / "intake")
        self.queue = JobQueue(root / "jobs.sqlite3")
        handler = build_handler(
            store=self.store,
            queue=self.queue,
            token="test-token-with-more-than-32-characters",
            allowed_origins={"https://noema.example"},
        )
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.server.daemon_threads = True
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self._shutdown_server)
        self.port = self.server.server_address[1]

    def _shutdown_server(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def request(self, method: str, path: str, *, body: bytes = b"", headers=None):
        connection = HTTPConnection("127.0.0.1", self.port, timeout=5)
        connection.request(method, path, body=body, headers=headers or {})
        response = connection.getresponse()
        data = response.read()
        result = (response.status, response.headers, data)
        connection.close()
        return result

    def test_health_is_public_but_file_routes_require_bearer_token(self) -> None:
        status, _, body = self.request("GET", "/health")
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(body)["healthy"])

        status, _, _ = self.request("GET", "/api/v1/files")
        self.assertEqual(status, 401)

    def test_upload_is_queued_and_report_can_be_retrieved(self) -> None:
        content = b"code,value\nA,1\nB,2\n"
        status, _, body = self.request(
            "POST",
            "/api/v1/files",
            body=content,
            headers={
                "Authorization": "Bearer test-token-with-more-than-32-characters",
                "Content-Length": str(len(content)),
                "Content-Type": "text/csv",
                "X-Filename": quote("observations.csv"),
            },
        )
        self.assertEqual(status, 202)
        result = json.loads(body)
        self.assertEqual(result["status"], "queued")

        service = build_service(
            db_path=self.queue.db_path,
            intake_dir=self.store.root_dir,
            worker_id="api-test-worker",
            self_check_interval_seconds=3600,
        )
        outcome = service.worker.run_once()
        self.assertEqual(outcome.outcome, "succeeded")
        stored = self.store.get_file(result["file_id"])
        self.assertEqual(stored.status, "succeeded")

        status, _, body = self.request(
            "GET",
            f"/api/v1/files/{result['file_id']}/report",
            headers={"Authorization": "Bearer test-token-with-more-than-32-characters"},
        )
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(body)["report"]["source_integrity"]["verified"])

    def test_permission_request_waits_for_owner_action(self) -> None:
        content = b"source data"
        uploaded = self.store.save_upload(
            io.BytesIO(content),
            content_length=len(content),
            filename="source.txt",
        )
        body = json.dumps({
            "file_id": uploaded.file_id,
            "resource_url": "https://example.org/source",
            "source_class": "licensed",
            "scopes": ["read_metadata"],
            "purpose": "Check source",
            "rationale": "Read source metadata with owner consent.",
        }).encode()
        status, _, response_body = self.request(
            "POST",
            "/api/v1/permissions",
            body=body,
            headers={
                "Authorization": "Bearer test-token-with-more-than-32-characters",
                "Content-Length": str(len(body)),
                "Content-Type": "application/json",
            },
        )
        self.assertEqual(status, 201)
        permission = json.loads(response_body)["request"]
        self.assertEqual(permission["status"], "pending")


if __name__ == "__main__":
    unittest.main()
