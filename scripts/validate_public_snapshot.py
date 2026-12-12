"""Reject incomplete, sample, or unexpected data before serving a snapshot."""

import argparse
import json
from datetime import datetime
from pathlib import Path

from export_research_snapshot import FIELDS


def validate(snapshot):
    if set(snapshot) - {"batch", "sources", "workflow_url"}:
        raise ValueError("Unexpected snapshot fields")
    batch = snapshot["batch"]
    if set(batch) != {"id", "mode", "ingested_at_utc"} or batch["mode"] != "live":
        raise ValueError("Expected a live ingestion batch")
    if datetime.fromisoformat(batch["ingested_at_utc"]).utcoffset() is None:
        raise ValueError("Missing ingestion time zone")
    sources = snapshot["sources"]
    if set(sources) != set(FIELDS):
        raise ValueError("Snapshot must contain the four public sources")
    for name, fields in FIELDS.items():
        source = sources[name]
        if set(source) != {"attempt", "evidence", "records"}:
            raise ValueError(f"{name}: unexpected source fields")
        attempt, evidence, records = source["attempt"], source["evidence"], source["records"]
        if set(attempt) != {"batch_id", "url", "collected_at_utc", "http_status", "error", "last_success_batch_id"}:
            raise ValueError(f"{name}: unexpected attempt fields")
        if not evidence or set(evidence) != {
            "batch_id", "collected_at_utc", "body_sha256", "adapter_version", "records_seen",
        }:
            raise ValueError(f"{name}: missing or unexpected evidence")
        if (
            attempt["http_status"] != 200 or attempt["error"] is not None
            or attempt["batch_id"] != batch["id"]
            or attempt["last_success_batch_id"] != batch["id"]
            or evidence["batch_id"] != batch["id"]
            or not records or len(records) != evidence["records_seen"]
        ):
            raise ValueError(f"{name}: incomplete or failed collection")
        allowed = set(fields) | {"version_id", "first_batch_id"}
        for record in records:
            if name == "gold-quote" and "first_ingested_at_utc" in record:
                if datetime.fromisoformat(record["first_ingested_at_utc"]).utcoffset() is None:
                    raise ValueError("Gold quote is missing the database time zone")
                if set(record) == allowed | {"first_ingested_at_utc"}:
                    continue
            if set(record) != allowed:
                raise ValueError(f"{name}: unexpected record fields")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    args = parser.parse_args()
    try:
        validate(json.loads(args.snapshot.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        parser.exit(1, "Rejected snapshot: expected a complete live batch from the public sources.\n")
    print("Validated live snapshot from all four public sources.")


if __name__ == "__main__":
    main()
