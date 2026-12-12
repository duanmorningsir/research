import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from export_research_snapshot import FIELDS
from validate_public_snapshot import validate


def complete_snapshot():
    collected = "2026-12-12T13:06:18+00:00"
    sources = {}
    for name, fields in FIELDS.items():
        sources[name] = {
            "attempt": {
                "batch_id": 1,
                "url": "https://example.org/feed",
                "collected_at_utc": collected,
                "http_status": 200,
                "error": None,
                "last_success_batch_id": 1,
            },
            "evidence": {
                "batch_id": 1, "collected_at_utc": collected, "body_sha256": "0" * 64,
                "adapter_version": "1", "records_seen": 1,
            },
            "records": [{**dict.fromkeys(fields, "sample"), "version_id": 1, "first_batch_id": 1}],
        }
    return {"batch": {"id": 1, "mode": "live", "ingested_at_utc": collected}, "sources": sources}


class PublicSnapshotTest(unittest.TestCase):
    def test_complete_live_snapshot_is_accepted(self):
        validate(complete_snapshot())

    def test_gold_quote_accepts_database_ingestion_time(self):
        snapshot = complete_snapshot()
        record = snapshot["sources"]["gold-quote"]["records"][0]
        record["first_ingested_at_utc"] = "2026-12-12T13:06:18+00:00"
        validate(snapshot)
        record["first_ingested_at_utc"] = "2026-12-12T13:06:18"
        with self.assertRaises(ValueError):
            validate(snapshot)

    def test_fixture_mode_is_rejected(self):
        snapshot = complete_snapshot()
        snapshot["batch"]["mode"] = "sample"
        with self.assertRaises(ValueError):
            validate(snapshot)

    def test_source_failure_is_rejected_even_with_records(self):
        snapshot = complete_snapshot()
        snapshot["sources"]["gold-quote"]["attempt"]["error"] = "HTTPError"
        with self.assertRaises(ValueError):
            validate(snapshot)

    def test_unexpected_record_field_is_rejected(self):
        snapshot = complete_snapshot()
        snapshot["sources"]["gold-news"]["records"][0]["body"] = "private content"
        with self.assertRaises(ValueError):
            validate(snapshot)
