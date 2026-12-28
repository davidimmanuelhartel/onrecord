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
                if r["kind"] == "Forecast" and r["result"] in ("Hit", "Miss")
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
