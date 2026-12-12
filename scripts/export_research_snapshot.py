"""Export a read-only snapshot of public research data for the dashboard."""

import argparse
import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import NamedTemporaryFile


FIELDS = {
    "ecb": ("observation_date", "usd_per_eur", "calendar_timezone"),
    "federal-reserve": ("published_utc", "source_url", "source_utc_offset"),
    "gold-quote": ("updated_utc", "usd_per_ounce"),
    "gold-news": ("published_date", "title", "source_url"),
}


def export_source(db, batch_id, source):
    attempt = db.execute(
        """SELECT batch_id, url, collected_at_utc, http_status, error, last_success_batch_id
           FROM source_runs WHERE batch_id = ? AND source = ?""",
        (batch_id, source),
    ).fetchone()
    if attempt is None:
        return None
    evidence = None
    records = []
    success = attempt["last_success_batch_id"]
    if success is not None:
        evidence = dict(db.execute(
            """SELECT batch_id, collected_at_utc, body_sha256, adapter_version, records_seen
               FROM source_runs JOIN batches ON batches.id = source_runs.batch_id
               WHERE batch_id = ? AND source = ?""",
            (success, source),
        ).fetchone())
        versions = db.execute(
            """SELECT record_versions.id, data_json, first_batch_id
               FROM source_records JOIN record_versions ON record_versions.id = version_id
               WHERE source_records.batch_id = ? AND source_records.source = ?""",
            (success, source),
        )
        for version in versions:
            data = json.loads(version["data_json"])
            records.append({
                **{name: data[name] for name in FIELDS[source]},
                "version_id": version["id"],
                "first_batch_id": version["first_batch_id"],
            })
        time_field = FIELDS[source][0]
        records.sort(key=lambda record: (record[time_field], record["version_id"]), reverse=True)
    return {
        "attempt": dict(attempt),
        "evidence": evidence,
        "records": records,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--mode", choices=("sample", "live"), default="live")
    args = parser.parse_args()

    with closing(sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")
        batch = db.execute(
            "SELECT id, mode, ingested_at_utc FROM batches WHERE mode = ? ORDER BY id DESC LIMIT 1",
            (args.mode,),
        ).fetchone()
        if batch is None:
            parser.exit(1, f"No {args.mode} batch found.\n")
        sources = {}
        for source in FIELDS:
            exported = export_source(db, batch["id"], source)
            if exported is not None:
                sources[source] = exported

    snapshot = {"batch": dict(batch), "sources": sources}
    if os.environ.get("GITHUB_ACTIONS") == "true":
        repository = os.environ["GITHUB_REPOSITORY"]
        run_id = int(os.environ["GITHUB_RUN_ID"])
        snapshot["workflow_url"] = f"https://github.com/{repository}/actions/runs/{run_id}"

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=args.output.parent, delete=False) as output:
        temporary = Path(output.name)
        try:
            json.dump(snapshot, output, ensure_ascii=False, allow_nan=False, indent=2)
            output.write("\n")
            output.close()
            temporary.replace(args.output)
        finally:
            temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
