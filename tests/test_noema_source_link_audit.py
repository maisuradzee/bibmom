from __future__ import annotations

from email.message import Message
import json
import socket
import threading
import unittest
from urllib.error import HTTPError, URLError
from urllib.request import Request

from jsonschema import Draft202012Validator, FormatChecker

from noema_core.source_link_audit import (
    SourceLinkAuditError,
    UnsafeDestinationError,
    UnsafeRedirectError,
    _SafeRedirectHandler,
    _assert_public_destination,
    citation_review_age_buckets,
    audit_catalogue_bytes,
    classify_http_status,
    collect_unique_sources,
    DEFAULT_CATALOGUE,
    render_github_summary,
)


class FakeResponse:
    def __init__(self, status: int = 200, final_url: str | None = None) -> None:
        self.status = status
        self.final_url = final_url

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def getcode(self) -> int:
        return self.status

    def geturl(self) -> str:
        return self.final_url or "https://source.example/a"


class FakeOpener:
    def __init__(self, routes: dict[str, object]) -> None:
        self.routes = routes
        self.requests: list[tuple[str, str, float]] = []
        self.lock = threading.Lock()

    def open(self, request: Request, timeout: float):
        with self.lock:
            self.requests.append((request.full_url, request.get_method(), timeout))
        route = self.routes[request.full_url]
        if isinstance(route, BaseException):
            raise route
        return route


def _catalogue() -> dict[str, object]:
    return {
        "project": "NOEMA",
        "schema_version": 2,
        "research": [
            {
                "id": "NOEMA-2026-001",
                "sources": [
                    {"title": "Source A", "url": "https://source.example/a", "accessed_at": "2026-12-01"},
                    {"title": "Source A repeated", "url": "https://source.example/a", "accessed_at": "2026-11-01"},
                ],
            },
            {
                "id": "NOEMA-2026-002",
                "sources": [
                    {"title": "Source A", "url": "https://source.example/a", "accessed_at": "2026-10-01"},
                    {"title": "Source B", "url": "https://other.example/b", "accessed_at": "2026-05-31"},
                ],
            },
        ],
    }


class NoemaSourceLinkAuditTests(unittest.TestCase):
    def test_current_public_catalogue_has_a_valid_monitoring_inventory(self) -> None:
        catalogue = json.loads(DEFAULT_CATALOGUE.read_text(encoding="utf-8"))
        inventory = collect_unique_sources(catalogue)
        expected_citations = sum(len(study.get("sources", [])) for study in catalogue["research"])
        self.assertEqual(sum(item["citation_count"] for item in inventory), expected_citations)
        self.assertEqual(len({item["url"] for item in inventory}), len(inventory))
        self.assertTrue(all(item["study_ids"] for item in inventory))

    def test_inventory_deduplicates_urls_but_preserves_all_citations(self) -> None:
        inventory = collect_unique_sources(_catalogue())
        self.assertEqual(len(inventory), 2)
        first = inventory[0]
        self.assertEqual(first["url"], "https://other.example/b")
        second = inventory[1]
        self.assertEqual(second["url"], "https://source.example/a")
        self.assertEqual(second["study_ids"], ["NOEMA-2026-001", "NOEMA-2026-002"])
        self.assertEqual(second["citation_count"], 3)

    def test_inventory_rejects_unknown_or_private_url_forms(self) -> None:
        for url in (
            "file:///etc/passwd",
            "https://user:password@source.example/private",
            "https://",
        ):
            with self.subTest(url=url):
                catalogue = _catalogue()
                catalogue["research"][0]["sources"][0]["url"] = url
                with self.assertRaises(SourceLinkAuditError):
                    collect_unique_sources(catalogue)

    def test_credential_query_parameters_and_nonstandard_ports_are_rejected(self) -> None:
        for url in (
            "https://source.example/report?token=secret",
            "https://source.example/report?api_key=secret",
            "https://source.example/report?signature=secret",
            "https://source.example:8443/report",
        ):
            with self.subTest(url=url):
                catalogue = {
                    "project": "NOEMA",
                    "research": [{"id": "NOEMA-2026-013", "sources": [{"url": url}]}],
                }
                with self.assertRaises(SourceLinkAuditError):
                    collect_unique_sources(catalogue)

    def test_url_fragments_are_removed_only_for_endpoint_checks(self) -> None:
        catalogue = {
            "project": "NOEMA",
            "research": [
                {
                    "id": "NOEMA-2026-003",
                    "sources": [
                        {"url": "https://docs.example/guide#section-a"},
                        {"url": "https://docs.example/guide#section-b"},
                        {"url": "https://docs.example/guide"},
                    ],
                }
            ],
        }
        inventory = collect_unique_sources(catalogue)
        self.assertEqual(len(inventory), 1)
        self.assertEqual(inventory[0]["url"], "https://docs.example/guide")
        self.assertEqual(inventory[0]["citation_count"], 3)

    def test_citation_review_age_reports_missing_future_and_invalid_dates(self) -> None:
        from datetime import date

        catalogue = {
            "project": "NOEMA",
            "research": [{
                "id": "NOEMA-2026-014",
                "sources": [
                    {"url": "https://a.example", "accessed_at": "2026-11-30"},
                    {"url": "https://b.example", "accessed_at": "2027-01-01"},
                    {"url": "https://c.example"},
                ],
            }],
        }
        buckets = citation_review_age_buckets(catalogue, as_of=date(2026, 12, 1))
        self.assertEqual(buckets, {
            "0_30_days": 1,
            "31_90_days": 0,
            "91_180_days": 0,
            "over_180_days": 0,
            "missing": 1,
            "future": 1,
        })
        catalogue["research"][0]["sources"][0]["accessed_at"] = "01-12-2026"
        with self.assertRaises(SourceLinkAuditError):
            citation_review_age_buckets(catalogue, as_of=date(2026, 12, 1))

    def test_http_status_classification_does_not_call_restricted_sources_missing(self) -> None:
        expectations = {
            200: "reachable",
            204: "reachable",
            301: "redirect_error",
            401: "access_limited",
            403: "access_limited",
            404: "not_found",
            405: "head_unsupported",
            410: "not_found",
            429: "rate_limited",
            500: "server_error",
            501: "head_unsupported",
            503: "server_error",
        }
        for code, expected in expectations.items():
            with self.subTest(code=code):
                self.assertEqual(classify_http_status(code), expected)

    def test_audit_uses_head_only_and_counts_endpoint_results(self) -> None:
        catalogue = _catalogue()
        routes = {
            "https://other.example/b": FakeResponse(200, "https://other.example/b"),
            "https://source.example/a": HTTPError(
                "https://source.example/a", 404, "Not Found", Message(), None
            ),
        }
        opener = FakeOpener(routes)
        report = audit_catalogue_bytes(
            json.dumps(catalogue).encode("utf-8"),
            timeout_seconds=3,
            max_workers=2,
            per_host_delay_seconds=0,
            generated_at="2026-12-01T00:00:00Z",
            opener=opener,
        )
        self.assertEqual(report["generated_at_utc"], "2026-12-01T00:00:00Z")
        self.assertEqual(report["catalogue_study_count"], 2)
        self.assertEqual(report["source_citation_count"], 4)
        self.assertEqual(report["citation_review_age_buckets"], {
            "0_30_days": 2,
            "31_90_days": 1,
            "91_180_days": 0,
            "over_180_days": 1,
            "missing": 0,
            "future": 0,
        })
        self.assertEqual(report["unique_url_count"], 2)
        self.assertEqual(report["status_counts"], {"not_found": 1, "reachable": 1})
        self.assertEqual({method for _, method, _ in opener.requests}, {"HEAD"})
        self.assertEqual({timeout for _, _, timeout in opener.requests}, {3})

    def test_403_is_reported_as_access_limited_and_not_unavailable(self) -> None:
        url = "https://restricted.example/report"
        opener = FakeOpener({
            url: HTTPError(url, 403, "Forbidden", Message(), None),
        })
        catalogue = {
            "project": "NOEMA",
            "research": [{"id": "NOEMA-2026-010", "sources": [{"url": url}]}],
        }
        report = audit_catalogue_bytes(
            json.dumps(catalogue).encode("utf-8"),
            per_host_delay_seconds=0,
            opener=opener,
        )
        self.assertEqual(report["status_counts"], {"access_limited": 1})
        self.assertEqual(report["results"][0]["http_status"], 403)

    def test_non_public_source_destination_is_recorded_without_request(self) -> None:
        from unittest.mock import patch

        url = "https://private.example/report"
        fake_opener = FakeOpener({url: FakeResponse(200, url)})
        catalogue = {
            "project": "NOEMA",
            "research": [{"id": "NOEMA-2026-012", "sources": [{"url": url}]}],
        }
        with (
            patch("noema_core.source_link_audit._assert_public_destination",
                  side_effect=UnsafeDestinationError("private network blocked")),
            patch("noema_core.source_link_audit.build_opener", return_value=fake_opener),
        ):
            report = audit_catalogue_bytes(
                json.dumps(catalogue).encode("utf-8"),
                per_host_delay_seconds=0,
            )
        self.assertEqual(report["status_counts"], {"unsafe_destination": 1})
        self.assertEqual(fake_opener.requests, [])
        self.assertEqual(report["results"][0]["error_class"], "UnsafeDestinationError")

    def test_timeout_is_a_review_signal_not_a_false_404(self) -> None:
        url = "https://slow.example/report"
        opener = FakeOpener({url: URLError(socket.timeout("timed out"))})
        catalogue = {
            "project": "NOEMA",
            "research": [{"id": "NOEMA-2026-011", "sources": [{"url": url}]}],
        }
        report = audit_catalogue_bytes(
            json.dumps(catalogue).encode("utf-8"),
            per_host_delay_seconds=0,
            opener=opener,
        )
        self.assertEqual(report["status_counts"], {"timeout": 1})
        self.assertIsNone(report["results"][0]["http_status"])

    def test_non_public_ip_destinations_are_blocked(self) -> None:
        for address in (
            "127.0.0.1",
            "10.0.0.8",
            "169.254.169.254",
            "192.168.1.2",
            "::1",
            "fc00::1",
        ):
            with self.subTest(address=address):
                with self.assertRaises(UnsafeDestinationError):
                    _assert_public_destination(address)

    def test_localhost_and_internal_hostnames_are_blocked(self) -> None:
        for host in ("localhost", "service.local", "db.internal", "local.test"):
            with self.subTest(host=host):
                with self.assertRaises(UnsafeDestinationError):
                    _assert_public_destination(host)

    def test_dns_results_must_all_be_publicly_routable(self) -> None:
        from unittest.mock import patch

        public_record = (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))
        private_record = (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("10.0.0.4", 443))
        with patch("noema_core.source_link_audit.socket.getaddrinfo", return_value=[public_record]):
            _assert_public_destination("public.example")
        with patch("noema_core.source_link_audit.socket.getaddrinfo", return_value=[public_record, private_record]):
            with self.assertRaises(UnsafeDestinationError):
                _assert_public_destination("mixed.example")

    def test_https_redirect_cannot_downgrade_to_http(self) -> None:
        handler = _SafeRedirectHandler()
        request = Request("https://source.example/start")
        with self.assertRaises(UnsafeRedirectError):
            handler.redirect_request(
                request,
                None,
                302,
                "Found",
                Message(),
                "http://source.example/final",
            )

    def test_https_redirect_to_https_is_allowed(self) -> None:
        # DNS enforcement is covered separately; this unit test isolates redirect semantics.
        handler = _SafeRedirectHandler(enforce_public_hosts=False)
        request = Request("https://source.example/start")
        redirected = handler.redirect_request(
            request,
            None,
            302,
            "Found",
            Message(),
            "https://cdn.example/final",
        )
        self.assertIsNotNone(redirected)
        self.assertEqual(redirected.full_url, "https://cdn.example/final")

    def test_report_matches_the_published_closed_json_schema(self) -> None:
        from pathlib import Path

        schema_path = Path(__file__).resolve().parents[1] / "data" / "noema-source-link-audit.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        opener = FakeOpener({
            "https://other.example/b": FakeResponse(200, "https://other.example/b"),
            "https://source.example/a": FakeResponse(204, "https://source.example/a"),
        })
        report = audit_catalogue_bytes(
            json.dumps(_catalogue()).encode("utf-8"),
            per_host_delay_seconds=0,
            generated_at="2026-12-01T00:00:00Z",
            opener=opener,
        )
        errors = list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(report))
        self.assertEqual(errors, [])

    def test_scheduled_workflow_is_read_only_and_keeps_report_as_artifact(self) -> None:
        from pathlib import Path

        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github" / "workflows" / "noema-source-link-audit.yml").read_text(encoding="utf-8")
        self.assertIn('cron: "17 6 * * 1"', workflow)
        self.assertIn("workflow_dispatch", workflow)
        self.assertIn("permissions:", workflow)
        self.assertIn("contents: read", workflow)
        self.assertIn("retention-days: 90", workflow)
        self.assertIn("--per-host-delay 0.5", workflow)
        self.assertNotIn("contents: write", workflow)
        self.assertNotIn("GITHUB_TOKEN", workflow)

    def test_https_redirect_private_destination_is_blocked(self) -> None:
        from unittest.mock import patch

        handler = _SafeRedirectHandler()
        request = Request("https://source.example/start")
        with patch(
            "noema_core.source_link_audit._assert_public_destination",
            side_effect=UnsafeDestinationError("private redirect blocked"),
        ):
            with self.assertRaises(UnsafeDestinationError):
                handler.redirect_request(
                    request,
                    None,
                    302,
                    "Found",
                    Message(),
                    "https://private.example/final",
                )

    def test_summary_explains_what_a_link_audit_does_not_prove(self) -> None:
        summary = render_github_summary({
            "generated_at_utc": "2026-12-01T00:00:00Z",
            "catalogue_study_count": 81,
            "source_citation_count": 376,
            "unique_url_count": 255,
            "unique_host_count": 68,
            "status_counts": {"reachable": 250, "access_limited": 5},
            "citation_review_age_buckets": {
                "0_30_days": 300,
                "31_90_days": 50,
                "91_180_days": 20,
                "over_180_days": 4,
                "missing": 1,
                "future": 1,
            },
        })
        self.assertIn("HEAD only", summary)
        self.assertIn("does not verify factual correctness", summary)
        self.assertIn("Citation review age", summary)
        self.assertIn("20", summary)
        self.assertIn("250", summary)

    def test_audit_rejects_invalid_worker_and_timeout_limits(self) -> None:
        from noema_core.source_link_audit import audit_catalogue_bytes

        raw = json.dumps(_catalogue()).encode("utf-8")
        with self.assertRaises(SourceLinkAuditError):
            audit_catalogue_bytes(raw, max_workers=0, opener=FakeOpener({}))
        with self.assertRaises(SourceLinkAuditError):
            audit_catalogue_bytes(raw, timeout_seconds=0, opener=FakeOpener({}))


if __name__ == "__main__":
    unittest.main()
