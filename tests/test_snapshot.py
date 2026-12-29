"""The database, ranked export and embedded application must describe one build."""

import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from onrecord.database import write_database
from onrecord.files import OUTPUT, SITE


class SnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        page = (SITE / "index.html").read_text(encoding="utf-8")
        cls.db = json.loads(page.split('id="snapshot">')[1].split("</script>")[0])

    def test_research(self):
        import csv
        preview = (OUTPUT / "preview.html").read_text(encoding="utf-8")
        research = json.loads(preview.split('id="snapshot">')[1].split("</script>")[0])["research"]
        self.assertEqual(self.db["research"], {"ai": research["ai"]})
        files = {"ai": "ai-statements", "politics": "politics",
                 "business": "economy", "voices": "leaders"}
        with closing(sqlite3.connect(OUTPUT / "forecast-register.sqlite")) as con:
            for name, file in files.items():
                rows = con.execute(
                    "SELECT record FROM research_records WHERE collection=? ORDER BY rowid",
                    (name,),
                )
                self.assertEqual([json.loads(r[0]) for r in rows], research[name])
                with (OUTPUT / (file + ".csv")).open(encoding="utf-8-sig") as src:
                    self.assertEqual(len(list(csv.DictReader(src))), len(research[name]))
        checks = research["ai"]
        self.assertEqual(len({(r[0], r[3]) for r in checks}), len(checks))
        self.assertEqual(len({r[0] for r in checks}), 22)
        self.assertTrue(all(r[6] and r[7] for r in checks))
        promises = [r[4] for r in research["politics"] if r[0] == "USA"]
        self.assertEqual(len(set(promises)), len(promises))
        self.assertTrue(all(r[0] in ("USA", "DNK", "DEU") for r in research["business"]))

    def test_additional_ai_statements(self):
        rows = [r for r in self.db["claims"] if r["batch"] == "AI statements"]
        self.assertEqual({r["name"] for r in rows}, {
            "Sundar Pichai", "Satya Nadella", "Tim Cook", "Lisa Su", "Andy Jassy",
            "Simon Willison", "Sebastian Raschka",
        })
        checks = {(r[0], r[3]): r for r in self.db["research"]["ai"]}
        for row in rows:
            self.assertTrue(row["locator"] and row["sources"] and row["evidence"])
            check = checks[row["name"], row["forecast"]]
            self.assertEqual(check[4], row["result"])
            self.assertEqual(check[6:], row["sources"] + row["evidence"])
            self.assertNotIn(row, self.db["data"])

    def test_statement_samples(self):
        from collections import Counter

        rows = self.db["research"]["ai"]
        counts = Counter(r[0] for r in rows)
        self.assertEqual(sum(n >= 30 for n in counts.values()), 10)
        self.assertEqual(counts["Sundar Pichai"], 30)
        self.assertEqual(counts["Simon Willison"], 31)
        self.assertEqual(counts["Sebastian Raschka"], 30)
        self.assertEqual(len({r[6] for r in rows if r[0] == "Sebastian Raschka"}), 30)
        for row in rows:
            self.assertIn(row[4], {"Forecast": {"Hit", "Miss"},
                                   "Fact": {"Supported", "Contradicted"}}[row[2]])

    def test_forecast_search(self):
        from collections import Counter
        from onrecord.files import rows

        checks = [r for r in self.db["claims"] if r["batch"] == "Forecast search"]
        published = {(r[0], r[3]): r for r in self.db["research"]["ai"]}
        corpus = rows("forecast-screen")
        indexed = {(r["speaker"], r["url"]) for r in corpus if r["status"] == "screened"}
        self.assertEqual({r["name"] for r in checks}, {r["speaker"] for r in corpus})
        self.assertEqual(len({r["name"] for r in checks}), 15)
        self.assertEqual(Counter(r["kind"] for r in checks), {"Forecast": 64, "Fact": 93})
        self.assertEqual(len({r["key"] for r in corpus}), len(corpus))
        for row in checks:
            self.assertTrue(row["locator"] and row["sources"] and row["evidence"])
            self.assertIn((row["name"], row["sources"][0]), indexed)
            self.assertNotIn(row, self.db["data"])
            if row["kind"] == "Forecast":
                self.assertGreaterEqual(row["year"], int(row["made"][:4]))
                self.assertTrue(row["category"])
            check = published[row["name"], row["forecast"]]
            self.assertEqual(check[4:], [row["result"], row["assessment"],
                                         *row["sources"], *row["evidence"]])
        for lead in rows("forecast-leads"):
            self.assertIn((lead["speaker"], lead["source"]), indexed)
            self.assertNotIn((lead["speaker"], lead["claim"]), published)
            self.assertTrue(lead["reason"] and lead["status"])

    def test_history(self):
        history = self.db["data"]
        self.assertEqual(
            history,
            json.loads((OUTPUT / "ranked-current.json").read_text(encoding="utf-8")),
        )
        with closing(sqlite3.connect(OUTPUT / "forecast-register.sqlite")) as con:
            self.assertEqual(
                list(
                    con.execute(
                        "SELECT speaker,title,status FROM history ORDER BY rowid"
                    )
                ),
                [(r["name"], r["forecast"], r["result"]) for r in history],
            )
            for table, key in [
                ("watchlist", "watch"),
                ("candidates", "screening"),
                ("expanded_claims", "claims"),
                ("targeted_review", "testCases"),
            ]:
                self.assertEqual(
                    con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0],
                    len(self.db[key]),
                )

    def test_only_resolved_forecasts_affect_ranking(self):
        included = [r for r in self.db["data"] if r["batch"] == "AI expansion"]
        self.assertEqual(
            included,
            [
                r
                for r in self.db["claims"]
                if r["batch"] == "AI expansion"
                and r["kind"] == "Forecast" and r["result"] in ("Hit", "Miss")
            ],
        )

    def test_protocol_change_requires_a_version(self):
        with (
            tempfile.TemporaryDirectory() as temp,
            patch("onrecord.database.OUTPUT", Path(temp)),
        ):
            write_database(self.db, self.db["screening"])
            altered = dict(
                self.db, watch=[dict(r, test="changed") for r in self.db["watch"]]
            )
            with self.assertRaisesRegex(ValueError, "protocol version"):
                write_database(altered, self.db["screening"])
            write_database(self.db, self.db["screening"])
