"""Import public reference data into a local SQLite database."""

import argparse
import hashlib
import json
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Context, DecimalException
from pathlib import Path
from urllib.error import HTTPError
from xml.etree import ElementTree

from gold_sources import GOLD_SOURCES
from p0_data_source_probe import (
    ECB,
    FED,
    open_source,
    read_exchange_rates,
    read_press_releases,
    read_source_body,
)


ADAPTER_VERSION = "1"
MAX_RECORDS = 1_000
SCHEMA = """
CREATE TABLE IF NOT EXISTS batches (
    id INTEGER PRIMARY KEY,
    mode TEXT NOT NULL CHECK (mode IN ('sample', 'live')),
    ingested_at_utc TEXT NOT NULL,
    adapter_version TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS source_runs (
    batch_id INTEGER NOT NULL REFERENCES batches(id),
    source TEXT NOT NULL,
    url TEXT NOT NULL,
    collected_at_utc TEXT NOT NULL,
    http_status INTEGER,
    body_sha256 TEXT,
    records_seen INTEGER,
    versions_added INTEGER,
    error TEXT,
    last_success_batch_id INTEGER REFERENCES batches(id),
    PRIMARY KEY (batch_id, source)
);
CREATE TABLE IF NOT EXISTS record_versions (
    id INTEGER PRIMARY KEY,
    mode TEXT NOT NULL,
    source TEXT NOT NULL,
    record_key TEXT NOT NULL,
    data_json TEXT NOT NULL,
    first_batch_id INTEGER NOT NULL,
    UNIQUE (mode, source, record_key, data_json),
    FOREIGN KEY (first_batch_id, source) REFERENCES source_runs(batch_id, source)
);
CREATE TABLE IF NOT EXISTS source_records (
    batch_id INTEGER NOT NULL,
    source TEXT NOT NULL,
    version_id INTEGER NOT NULL REFERENCES record_versions(id),
    PRIMARY KEY (batch_id, source, version_id),
    FOREIGN KEY (batch_id, source) REFERENCES source_runs(batch_id, source)
);
"""


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def normalize_fx(body):
    return {
        f"EUR/USD:{day.isoformat()}": {
            "observation_date": day.isoformat(),
            "pair": "EUR/USD",
            "usd_per_eur": str(rate.normalize(Context(prec=len(rate.as_tuple().digits)))),
            "calendar_timezone": "Europe/Frankfurt",
        }
        for day, rate in read_exchange_rates(ElementTree.fromstring(body)).items()
    }


def normalize_rss(body):
    records = {}
    for url, published in read_press_releases(ElementTree.fromstring(body)):
        record = {
            "source_url": url,
            "published_utc": published.astimezone(timezone.utc).isoformat(),
            "source_utc_offset": published.strftime("%z"),
        }
        if url in records and records[url] != record:
            raise ValueError("Conflicting versions of one RSS link in the same response")
        records[url] = record
    return records


@dataclass
class Collection:
    source: str
    url: str
    collected_at: str = ""
    http_status: int | None = None
    body_sha256: str | None = None
    records: dict | None = None
    error: str | None = None


def collect(source, url, normalize, sample_path):
    result = Collection(source, url)
    try:
        if sample_path is None:
            with open_source(url) as response:
                result.http_status = response.status
                if response.status != 200:
                    raise ValueError("Unexpected HTTP status")
                body = read_source_body(response)
        else:
            with sample_path.open("rb") as sample:
                body = read_source_body(sample)
        result.collected_at = utc_now()
        result.body_sha256 = hashlib.sha256(body).hexdigest()
        records = normalize(body)
        if len(records) > MAX_RECORDS:
            raise ValueError("Too many records in response")
        result.records = records
    except HTTPError as error:
        result.http_status = error.code
        result.error = "HTTPError"
    except (OSError, ElementTree.ParseError, ValueError, KeyError, DecimalException) as error:
        result.error = type(error).__name__
    if not result.collected_at:
        result.collected_at = utc_now()
    return result


def save_source(db, batch_id, mode, collection):
    source = collection.source
    records = collection.records
    last_success = batch_id
    if records is None:
        (last_success,) = db.execute(
            """SELECT MAX(source_runs.batch_id)
               FROM source_runs JOIN batches ON batches.id = source_runs.batch_id
               WHERE mode = ? AND source = ? AND error IS NULL""",
            (mode, source),
        ).fetchone()
    db.execute(
        """INSERT INTO source_runs
           (batch_id, source, url, collected_at_utc, http_status, body_sha256, error,
            records_seen, last_success_batch_id)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (batch_id, source, collection.url, collection.collected_at, collection.http_status,
         collection.body_sha256, collection.error, None if records is None else len(records),
         last_success),
    )
    added = None
    if records is not None:
        versions = [
            (mode, source, key, json.dumps(data, sort_keys=True))
            for key, data in records.items()
        ]
        added = db.executemany(
            """INSERT INTO record_versions (mode, source, record_key, data_json, first_batch_id)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT (mode, source, record_key, data_json) DO NOTHING""",
            ((*version, batch_id) for version in versions),
        ).rowcount
        db.executemany(
            """INSERT INTO source_records (batch_id, source, version_id)
               SELECT ?, source, id FROM record_versions
               WHERE mode = ? AND source = ? AND record_key = ? AND data_json = ?""",
            ((batch_id, *version) for version in versions),
        )
        db.execute(
            "UPDATE source_runs SET versions_added = ? WHERE batch_id = ? AND source = ?",
            (added, batch_id, source),
        )
    return {
        "source": source,
        "http_status": collection.http_status,
        "records_seen": None if records is None else len(records),
        "versions_added": added,
        "error": collection.error,
        "last_success_batch_id": last_success,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path, help="SQLite database path")
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--samples", type=Path, metavar="DIR", help="directory with ecb.xml and fed.xml")
    inputs.add_argument("--live", action="store_true", help="fetch both public sources once")
    parser.add_argument("--include-gold", action="store_true", help="also collect optional gold sources")
    args = parser.parse_args()
    mode = "live" if args.live else "sample"
    required_sources = (
        ("ecb", ECB, normalize_fx, "ecb.xml"),
        ("federal-reserve", FED, normalize_rss, "fed.xml"),
    )
    sources = required_sources + GOLD_SOURCES if args.include_gold else required_sources
    collections = [
        collect(source, url, normalize, None if args.live else args.samples / filename)
        for source, url, normalize, filename in sources
    ]

    with closing(sqlite3.connect(args.db)) as db:
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript(SCHEMA)
        with db:
            db.execute("BEGIN IMMEDIATE")
            batch_id = db.execute(
                "INSERT INTO batches (mode, ingested_at_utc, adapter_version) VALUES (?, ?, ?)",
                (mode, utc_now(), ADAPTER_VERSION),
            ).lastrowid
            results = [save_source(db, batch_id, mode, collection) for collection in collections]

    print(json.dumps({"batch_id": batch_id, "mode": mode, "sources": results}, ensure_ascii=False))
    return int(any(result["error"] is not None for result in results[:len(required_sources)]))


if __name__ == "__main__":
    raise SystemExit(main())
