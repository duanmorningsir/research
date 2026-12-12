import json
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "p0"


class PipelineTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.db = Path(temporary.name) / "p0.sqlite"
        self.samples = Path(temporary.name) / "samples"
        shutil.copytree(FIXTURES, self.samples)

    def run_import(self, expected_exit=0, include_gold=False):
        command = [sys.executable, "-B", str(ROOT / "scripts" / "p0_data_pipeline.py"),
                   "--db", str(self.db), "--samples", str(self.samples)]
        if include_gold:
            command.append("--include-gold")
        process = subprocess.run(
            command, capture_output=True, text=True, check=False,
        )
        self.assertEqual(process.returncode, expected_exit, process.stderr)
        report = json.loads(process.stdout)
        self.assertEqual(report["mode"], "sample")
        return report

    def query(self, sql, parameters=()):
        with closing(sqlite3.connect(self.db)) as db:
            return db.execute(sql, parameters).fetchall()

    def snapshot(self, batch_id):
        rows = self.query(
            """SELECT record_key, data_json
               FROM source_records JOIN record_versions ON record_versions.id = version_id
               WHERE batch_id = ?""",
            (batch_id,),
        )
        return {key: json.loads(data) for key, data in rows}

    def test_normalization_and_repeat_import(self):
        first = self.run_import()
        self.assertEqual([source["versions_added"] for source in first["sources"]], [2, 1])
        records = self.snapshot(first["batch_id"])
        self.assertEqual(records["EUR/USD:2026-12-11"]["usd_per_eur"], "1.082")
        self.assertEqual(records["https://www.federalreserve.gov/example/release"], {
            "source_url": "https://www.federalreserve.gov/example/release",
            "published_utc": "2026-12-11T16:00:00+00:00",
            "source_utc_offset": "-0500",
        })

        second = self.run_import()
        self.assertEqual([source["versions_added"] for source in second["sources"]], [0, 0])
        self.assertEqual(self.snapshot(second["batch_id"]), records)
        self.assertEqual(self.query("SELECT COUNT(*) FROM record_versions"), [(3,)])
        self.assertEqual(self.query("SELECT COUNT(*) FROM source_runs WHERE http_status IS NULL"), [(4,)])

    def test_one_source_failure_preserves_last_success_and_recovery(self):
        first = self.run_import()
        broken = self.samples / "ecb.xml"
        broken.write_text("<invalid", encoding="utf-8")

        failed = self.run_import(expected_exit=1)
        ecb, fed = failed["sources"]
        self.assertEqual(ecb["error"], "ParseError")
        self.assertEqual(ecb["last_success_batch_id"], first["batch_id"])
        self.assertIsNone(fed["error"])
        self.assertEqual(fed["last_success_batch_id"], failed["batch_id"])
        self.assertEqual(self.query("SELECT COUNT(*) FROM record_versions"), [(3,)])
        self.assertEqual(len(self.snapshot(failed["batch_id"])), 1)
        self.assertEqual(len(self.snapshot(ecb["last_success_batch_id"])), 3)

        shutil.copyfile(FIXTURES / "ecb.xml", broken)
        recovered = self.run_import()
        ecb = recovered["sources"][0]
        self.assertEqual(ecb["last_success_batch_id"], recovered["batch_id"])
        self.assertEqual(ecb["versions_added"], 0)

    def test_corrected_rate_retains_previous_snapshot(self):
        first = self.run_import()
        sample = self.samples / "ecb.xml"
        sample.write_text(sample.read_text(encoding="utf-8").replace("1.0820", "1.0830"), encoding="utf-8")
        corrected = self.run_import()

        key = "EUR/USD:2026-12-11"
        self.assertEqual(self.snapshot(first["batch_id"])[key]["usd_per_eur"], "1.082")
        self.assertEqual(self.snapshot(corrected["batch_id"])[key]["usd_per_eur"], "1.083")
        self.assertEqual(corrected["sources"][0]["versions_added"], 1)
        self.assertEqual(self.query("SELECT COUNT(*) FROM record_versions WHERE record_key = ?", (key,)), [(2,)])

    def test_dashboard_export_uses_last_success_for_failed_source(self):
        first = self.run_import()
        (self.samples / "ecb.xml").write_text("<invalid", encoding="utf-8")
        failed = self.run_import(expected_exit=1)
        output = self.db.with_name("snapshot.json")
        subprocess.run(
            [sys.executable, "-B", str(ROOT / "scripts" / "export_research_snapshot.py"),
             "--db", str(self.db), "--output", str(output), "--mode", "sample"],
            check=True,
        )
        snapshot = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(snapshot["batch"]["id"], failed["batch_id"])
        ecb = snapshot["sources"]["ecb"]
        self.assertEqual(ecb["attempt"]["error"], "ParseError")
        self.assertEqual(ecb["evidence"]["batch_id"], first["batch_id"])
        self.assertEqual(len(ecb["records"]), 2)
        self.assertEqual(ecb["records"][0]["usd_per_eur"], "1.082")
        news = snapshot["sources"]["federal-reserve"]
        self.assertEqual(news["evidence"]["batch_id"], failed["batch_id"])
        self.assertEqual(len(news["records"]), 1)

    def test_gold_sources_replay_and_quote_failure(self):
        first = self.run_import(include_gold=True)
        replay = self.run_import(include_gold=True)
        self.assertEqual([row["versions_added"] for row in first["sources"]][2:], [1, 1])
        self.assertEqual([row["versions_added"] for row in replay["sources"]][2:], [0, 0])

        (self.samples / "gold-quote.json").write_text(
            '{"symbol":"XAU","currency":"USD","price":NaN,"updatedAt":"2026-12-04T16:30:00Z"}',
            encoding="utf-8",
        )
        failed = self.run_import(include_gold=True)
        output = self.db.with_name("gold-snapshot.json")
        subprocess.run(
            [sys.executable, "-B", str(ROOT / "scripts" / "export_research_snapshot.py"),
             "--db", str(self.db), "--output", str(output), "--mode", "sample"],
            check=True,
        )
        sources = json.loads(output.read_text(encoding="utf-8"))["sources"]
        quote = sources["gold-quote"]
        self.assertEqual(quote["attempt"]["error"], "ValueError")
        self.assertEqual(quote["evidence"]["batch_id"], replay["batch_id"])
        self.assertEqual(quote["records"][0]["usd_per_ounce"], "3210.25")
        news = sources["gold-news"]
        self.assertEqual(news["evidence"]["batch_id"], failed["batch_id"])
        self.assertEqual(news["records"][0]["published_date"], "2026-12-03")
        self.assertNotIn("body", news["records"][0])


if __name__ == "__main__":
    unittest.main()
