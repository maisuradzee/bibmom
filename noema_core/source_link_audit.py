"""Conservative, metadata-only availability checks for cited NOEMA sources.

The audit issues HEAD requests only. It does not download source content, assess
claim truth, grant reuse rights, or infer whether a source is current.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, timezone
from email.message import Message
import hashlib
import ipaddress
import json
from pathlib import Path
import socket
import ssl
import threading
import time
from typing import Any, Mapping
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qsl, urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CATALOGUE = ROOT / "data" / "research.json"
USER_AGENT = "NOEMA-Source-Link-Audit/1.0 (+https://github.com/maisuradzee/bibmom)"
MAX_UNIQUE_URLS = 2_000


class SourceLinkAuditError(ValueError):
    """Raised when the public catalogue cannot be safely audited."""


class UnsafeRedirectError(URLError):
    """Raised when a source attempts an unsafe redirect."""


class UnsafeDestinationError(URLError):
    """Raised when a source resolves to a non-public network address."""


def _assert_public_destination(host: str, port: int | None = None) -> None:
    """Reject localhost and DNS results that are not globally routable."""
    normalized = host.rstrip(".").lower()
    if normalized in {"localhost", "localhost.localdomain"} or normalized.endswith(
        (".localhost", ".local", ".internal", ".test", ".invalid")
    ):
        raise UnsafeDestinationError("non-public hostnames are blocked")

    try:
        addresses = [ipaddress.ip_address(normalized)]
    except ValueError:
        try:
            records = socket.getaddrinfo(
                normalized,
                port or 443,
                type=socket.SOCK_STREAM,
            )
        except socket.gaierror:
            raise
        addresses = []
        for record in records:
            address_text = record[4][0].split("%", 1)[0]
            try:
                addresses.append(ipaddress.ip_address(address_text))
            except ValueError as exc:
                raise UnsafeDestinationError("DNS returned an invalid IP address") from exc

    if not addresses or any(not address.is_global for address in addresses):
        raise UnsafeDestinationError("source resolves to a non-public network address")


class _SafeRedirectHandler(HTTPRedirectHandler):
    """Follow ordinary public redirects, but never downgrade HTTPS to HTTP."""

    def __init__(self, *, enforce_public_hosts: bool = True) -> None:
        super().__init__()
        self.enforce_public_hosts = enforce_public_hosts

    max_repeats = 2
    max_redirections = 5

    def redirect_request(
        self,
        req: Request,
        fp: Any,
        code: int,
        msg: str,
        headers: Message,
        newurl: str,
    ) -> Request | None:
        destination = urljoin(req.full_url, newurl)
        old = urlsplit(req.full_url)
        new = urlsplit(destination)
        if (
            new.scheme.lower() not in {"http", "https"}
            or not new.hostname
            or new.username is not None
            or new.password is not None
        ):
            raise UnsafeRedirectError("redirect target is not an allowed HTTP(S) URL")
        if old.scheme.lower() == "https" and new.scheme.lower() != "https":
            raise UnsafeRedirectError("HTTPS-to-HTTP redirect is blocked")
        if self.enforce_public_hosts:
            _assert_public_destination(new.hostname, new.port)
        # URL fragments identify a browser-side location and are never sent to the server.
        destination = new._replace(fragment="").geturl()
        return super().redirect_request(req, fp, code, msg, headers, destination)


def _validate_url(value: Any, context: str) -> tuple[str, str]:
    if not isinstance(value, str) or not value or len(value) > 2_048:
        raise SourceLinkAuditError(f"{context} must be a bounded absolute HTTP(S) URL")
    try:
        parsed = urlsplit(value)
        _ = parsed.port
    except ValueError as exc:
        raise SourceLinkAuditError(f"{context} has an invalid URL authority") from exc
    if (
        parsed.scheme.lower() not in {"http", "https"}
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
    ):
        raise SourceLinkAuditError(f"{context} must be HTTP(S), without embedded credentials")
    if parsed.port not in (None, 80, 443):
        raise SourceLinkAuditError(f"{context} uses a non-standard port")
    sensitive_query_keys = {
        "token", "access_token", "auth", "authorization", "key", "api_key",
        "apikey", "secret", "password", "signature", "sig", "credential",
    }
    try:
        query_keys = {key.strip().lower() for key, _ in parse_qsl(parsed.query, keep_blank_values=True)}
    except ValueError as exc:
        raise SourceLinkAuditError(f"{context} has an invalid query string") from exc
    if query_keys & sensitive_query_keys:
        raise SourceLinkAuditError(f"{context} contains a credential-like query parameter")
    # Fragments are not part of an HTTP request. Drop them for endpoint deduplication.
    request_url = parsed._replace(fragment="").geturl()
    return request_url, parsed.hostname.lower()


def collect_unique_sources(catalogue: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Collect unique source URLs with the research IDs that cite each URL."""
    if not isinstance(catalogue, Mapping) or catalogue.get("project") != "NOEMA":
        raise SourceLinkAuditError("catalogue project must be NOEMA")
    studies = catalogue.get("research")
    if not isinstance(studies, list):
        raise SourceLinkAuditError("catalogue research must be an array")

    collected: dict[str, dict[str, int]] = {}
    for index, study in enumerate(studies):
        if not isinstance(study, Mapping):
            raise SourceLinkAuditError(f"research[{index}] must be an object")
        study_id = study.get("id")
        if not isinstance(study_id, str) or not study_id.strip():
            raise SourceLinkAuditError(f"research[{index}].id must be non-empty")
        sources = study.get("sources", [])
        if not isinstance(sources, list):
            raise SourceLinkAuditError(f"{study_id}.sources must be an array")
        for source_index, source in enumerate(sources):
            if not isinstance(source, Mapping):
                raise SourceLinkAuditError(f"{study_id}.sources[{source_index}] must be an object")
            url, _ = _validate_url(source.get("url"), f"{study_id}.sources[{source_index}].url")
            by_study = collected.setdefault(url, {})
            by_study[study_id] = by_study.get(study_id, 0) + 1

    if not collected:
        raise SourceLinkAuditError("catalogue contains no source URLs to audit")
    if len(collected) > MAX_UNIQUE_URLS:
        raise SourceLinkAuditError(f"catalogue exceeds the {MAX_UNIQUE_URLS} unique URL limit")

    return [
        {
            "url": url,
            "study_ids": sorted(study_citations),
            "citation_count": sum(study_citations.values()),
        }
        for url, study_citations in sorted(collected.items())
    ]


def citation_review_age_buckets(
    catalogue: Mapping[str, Any],
    *,
    as_of: date,
) -> dict[str, int]:
    """Count citation review dates; this is not publisher-content freshness."""
    buckets = {
        "0_30_days": 0,
        "31_90_days": 0,
        "91_180_days": 0,
        "over_180_days": 0,
        "missing": 0,
        "future": 0,
    }
    for study in catalogue["research"]:
        for source in study.get("sources", []):
            accessed_at = source.get("accessed_at")
            if accessed_at is None:
                buckets["missing"] += 1
                continue
            if not isinstance(accessed_at, str):
                raise SourceLinkAuditError("source.accessed_at must be an ISO date when present")
            try:
                reviewed_on = date.fromisoformat(accessed_at)
            except ValueError as exc:
                raise SourceLinkAuditError("source.accessed_at must be an ISO date when present") from exc
            if reviewed_on.isoformat() != accessed_at:
                raise SourceLinkAuditError("source.accessed_at must use canonical YYYY-MM-DD format")
            age_days = (as_of - reviewed_on).days
            if age_days < 0:
                buckets["future"] += 1
            elif age_days <= 30:
                buckets["0_30_days"] += 1
            elif age_days <= 90:
                buckets["31_90_days"] += 1
            elif age_days <= 180:
                buckets["91_180_days"] += 1
            else:
                buckets["over_180_days"] += 1
    return buckets


def classify_http_status(status: int) -> str:
    """Classify endpoint response without equating access denial to source failure."""
    if 200 <= status <= 299:
        return "reachable"
    if status in (401, 403):
        return "access_limited"
    if status in (404, 410):
        return "not_found"
    if status in (405, 501):
        return "head_unsupported"
    if status == 429:
        return "rate_limited"
    if 500 <= status <= 599:
        return "server_error"
    if 300 <= status <= 399:
        return "redirect_error"
    return "http_error"


def _error_category(exc: BaseException) -> tuple[str, str]:
    if isinstance(exc, UnsafeDestinationError):
        return "unsafe_destination", type(exc).__name__
    if isinstance(exc, UnsafeRedirectError):
        return "redirect_blocked", type(exc).__name__
    reason: Any = exc.reason if isinstance(exc, URLError) else exc
    if isinstance(reason, (TimeoutError, socket.timeout)):
        return "timeout", type(reason).__name__
    if isinstance(reason, ssl.SSLError):
        return "tls_error", type(reason).__name__
    if isinstance(reason, socket.gaierror):
        return "dns_error", type(reason).__name__
    if isinstance(exc, URLError):
        return "connection_error", type(reason).__name__
    return "request_error", type(exc).__name__


class _HostThrottle:
    """Apply a per-host start interval while allowing different hosts in parallel."""

    def __init__(self, delay_seconds: float) -> None:
        self.delay_seconds = delay_seconds
        self._registry_lock = threading.Lock()
        self._host_locks: dict[str, threading.Lock] = {}
        self._last_started: dict[str, float] = {}

    def wait(self, host: str) -> None:
        with self._registry_lock:
            lock = self._host_locks.setdefault(host, threading.Lock())
        with lock:
            now = time.monotonic()
            previous = self._last_started.get(host)
            if previous is not None:
                remaining = self.delay_seconds - (now - previous)
                if remaining > 0:
                    time.sleep(remaining)
            self._last_started[host] = time.monotonic()


def _check_one(
    item: dict[str, Any],
    *,
    opener: Any,
    timeout_seconds: float,
    throttle: _HostThrottle,
    enforce_public_hosts: bool,
) -> dict[str, Any]:
    url, host = _validate_url(item["url"], "source.url")
    parsed = urlsplit(url)
    throttle.wait(host)
    request = Request(
        url,
        method="HEAD",
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "*/*",
            "Accept-Encoding": "identity",
        },
    )
    started = time.perf_counter()
    try:
        if enforce_public_hosts:
            _assert_public_destination(host, parsed.port)
        with opener.open(request, timeout=timeout_seconds) as response:
            status = int(response.getcode())
            final_url = response.geturl()
        category = classify_http_status(status)
        return {
            **item,
            "host": host,
            "status": category,
            "http_status": status,
            "final_url": final_url,
            "redirected": final_url != url,
            "response_ms": round((time.perf_counter() - started) * 1000, 1),
            "error_class": None,
        }
    except HTTPError as exc:
        category = classify_http_status(int(exc.code))
        try:
            final_url = exc.geturl() or url
        except Exception:
            final_url = url
        return {
            **item,
            "host": host,
            "status": category,
            "http_status": int(exc.code),
            "final_url": final_url,
            "redirected": final_url != url,
            "response_ms": round((time.perf_counter() - started) * 1000, 1),
            "error_class": type(exc).__name__,
        }
    except Exception as exc:
        category, error_class = _error_category(exc)
        return {
            **item,
            "host": host,
            "status": category,
            "http_status": None,
            "final_url": url,
            "redirected": False,
            "response_ms": round((time.perf_counter() - started) * 1000, 1),
            "error_class": error_class,
        }


def audit_catalogue_bytes(
    catalogue_bytes: bytes,
    *,
    timeout_seconds: float = 8.0,
    max_workers: int = 4,
    per_host_delay_seconds: float = 0.5,
    generated_at: str | None = None,
    opener: Any | None = None,
) -> dict[str, Any]:
    """Audit only cited URLs; one HEAD request per unique URL, no content download."""
    if not isinstance(catalogue_bytes, bytes):
        raise SourceLinkAuditError("catalogue_bytes must be bytes")
    if not 1 <= timeout_seconds <= 60:
        raise SourceLinkAuditError("timeout_seconds must be between 1 and 60")
    if not isinstance(max_workers, int) or isinstance(max_workers, bool) or not 1 <= max_workers <= 16:
        raise SourceLinkAuditError("max_workers must be an integer between 1 and 16")
    if not 0 <= per_host_delay_seconds <= 10:
        raise SourceLinkAuditError("per_host_delay_seconds must be between 0 and 10")
    try:
        catalogue = json.loads(catalogue_bytes.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise SourceLinkAuditError("catalogue must be valid UTF-8 JSON") from exc

    inventory = collect_unique_sources(catalogue)
    try:
        generated_datetime = (
            datetime.now(timezone.utc)
            if generated_at is None
            else datetime.fromisoformat(generated_at.replace("Z", "+00:00"))
        )
    except (AttributeError, TypeError, ValueError) as exc:
        raise SourceLinkAuditError("generated_at must be an ISO-8601 timestamp") from exc
    if generated_datetime.tzinfo is None:
        raise SourceLinkAuditError("generated_at must include a timezone")
    generated_datetime = generated_datetime.astimezone(timezone.utc)
    generated_at_utc = generated_datetime.isoformat().replace("+00:00", "Z")
    review_age_buckets = citation_review_age_buckets(
        catalogue,
        as_of=generated_datetime.date(),
    )
    enforce_public_hosts = opener is None
    selected_opener = (
        opener
        if opener is not None
        else build_opener(_SafeRedirectHandler(enforce_public_hosts=True))
    )
    throttle = _HostThrottle(per_host_delay_seconds)
    results: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="noema-source-head") as pool:
        futures = [
            pool.submit(
                _check_one,
                item,
                opener=selected_opener,
                timeout_seconds=timeout_seconds,
                throttle=throttle,
                enforce_public_hosts=enforce_public_hosts,
            )
            for item in inventory
        ]
        for future in as_completed(futures):
            results.append(future.result())

    results.sort(key=lambda item: item["url"])
    counts: dict[str, int] = {}
    for result in results:
        counts[result["status"]] = counts.get(result["status"], 0) + 1

    catalogue_sha256 = hashlib.sha256(catalogue_bytes).hexdigest()
    return {
        "schema_version": 1,
        "generated_at_utc": generated_at_utc,
        "citation_review_age_buckets": review_age_buckets,
        "audit_scope": (
            "HEAD-only availability check of URLs already cited in the public catalogue; "
            "no source body downloaded and no claim, licence, or reuse right verified"
        ),
        "catalogue_sha256": catalogue_sha256,
        "catalogue_study_count": len(catalogue["research"]),
        "source_citation_count": sum(len(study.get("sources", [])) for study in catalogue["research"]),
        "unique_url_count": len(inventory),
        "unique_host_count": len({item["host"] for item in results}),
        "status_counts": dict(sorted(counts.items())),
        "results": results,
    }


def render_github_summary(report: Mapping[str, Any]) -> str:
    """Create a compact, safe Markdown summary for GitHub Actions."""
    counts = report.get("status_counts", {})
    order = (
        "reachable",
        "access_limited",
        "head_unsupported",
        "rate_limited",
        "not_found",
        "server_error",
        "timeout",
        "tls_error",
        "dns_error",
        "connection_error",
        "redirect_blocked",
        "unsafe_destination",
        "redirect_error",
        "http_error",
        "request_error",
    )
    lines = [
        "# NOEMA cited-source link audit",
        "",
        f"- Run time (UTC): {report.get('generated_at_utc', 'unknown')}",
        f"- Catalogue studies: {report.get('catalogue_study_count', 0)}",
        f"- Source citations: {report.get('source_citation_count', 0)}",
        f"- Unique URLs checked: {report.get('unique_url_count', 0)}",
        f"- Unique hosts: {report.get('unique_host_count', 0)}",
        "- Method: HEAD only; no response body downloaded",
        "",
        "| Endpoint result | Count |",
        "|---|---:|",
    ]
    for category in order:
        if counts.get(category, 0):
            lines.append(f"| {category} | {counts[category]} |")
    review_ages = report.get("citation_review_age_buckets", {})
    lines.extend(
        [
            "",
            "### Citation review age (accessed_at; not source-content freshness)",
            "",
            "| Review age | Citation count |",
            "|---|---:|",
            f"| 0–30 days | {review_ages.get('0_30_days', 0)} |",
            f"| 31–90 days | {review_ages.get('31_90_days', 0)} |",
            f"| 91–180 days | {review_ages.get('91_180_days', 0)} |",
            f"| Over 180 days | {review_ages.get('over_180_days', 0)} |",
            f"| Missing date | {review_ages.get('missing', 0)} |",
            f"| Future date | {review_ages.get('future', 0)} |",
            "",
            "This review-age measure records when NOEMA last accessed a cited source. It does not report the publisher's content-update date.",
            "",
            "This is an endpoint-availability signal only. Access restrictions, unsupported HEAD methods, "
            "timeouts and server errors do not establish that the cited evidence is false or invalid. "
            "The audit does not verify factual correctness, source currency, licences or reuse rights.",
            "",
        ]
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run a conservative HEAD-only audit of cited NOEMA source URLs.")
    parser.add_argument("--catalogue", type=Path, default=DEFAULT_CATALOGUE)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--summary", type=Path)
    parser.add_argument("--timeout", type=float, default=8.0)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--per-host-delay", type=float, default=0.5)
    args = parser.parse_args(argv)

    try:
        catalogue_bytes = args.catalogue.read_bytes()
        report = audit_catalogue_bytes(
            catalogue_bytes,
            timeout_seconds=args.timeout,
            max_workers=args.workers,
            per_host_delay_seconds=args.per_host_delay,
        )
    except (OSError, SourceLinkAuditError) as exc:
        parser.error(str(exc))

    encoded = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(encoded, encoding="utf-8")
    summary = render_github_summary(report)
    if args.summary:
        args.summary.parent.mkdir(parents=True, exist_ok=True)
        with args.summary.open("a", encoding="utf-8") as stream:
            stream.write(summary)
            stream.write("\n")
    print(
        "NOEMA source-link audit complete: "
        f"{report['unique_url_count']} unique URLs; "
        f"{report['status_counts'].get('reachable', 0)} reachable; "
        f"{sum(value for key, value in report['status_counts'].items() if key != 'reachable')} need review."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
