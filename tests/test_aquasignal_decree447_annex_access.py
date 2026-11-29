from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/noema-006/decree-447-annex-access-2026-11-29.json"
SCHEMA = ROOT / "data/noema-006/decree-447-annex-access.schema.json"


def load_data():
    return json.loads(DATA.read_text(encoding="utf-8"))


def test_annex_access_record_matches_closed_schema():
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(load_data())


def test_official_listing_is_not_misreported_as_retrieved_content():
    data = load_data()
    assert data["source_availability_status"] == "linked_on_official_matsne_page"
    assert data["attachment"]["reported_size_bytes"] == 46049
    assert data["content"]["bytes_obtained"] is False
    assert data["content"]["sha256"] is None
    assert data["content"]["extracted_text_obtained"] is False


def test_reader_and_download_failures_do_not_claim_server_outage():
    data = load_data()
    outcomes = {x["method"]: x["outcome"] for x in data["retrieval_attempts"]}
    assert outcomes["web_reader"] == "unsupported_content_type"
    assert outcomes["container_download"] == "failed_without_transport_metadata"
    assert "server unavailable" not in " ".join(x["detail"].lower() for x in data["retrieval_attempts"])


def test_secondary_annex_transcription_cannot_drive_production_schedule():
    data = load_data()
    assert data["secondary_transcription"]["evidence_status"] == "secondary_transcription_only"
    assert data["secondary_transcription"]["production_schedule_use_allowed"] is False
    assert data["operational_use_status"] == "blocked_pending_primary_payload_review"
