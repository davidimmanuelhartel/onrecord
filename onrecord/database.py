"""Write one atomic SQLite snapshot, retaining versioned protocols."""

import json
import sqlite3
from contextlib import closing

from .files import OUTPUT
from .international import replace_research


def write_database(db, audit):
    records = db["watch"]
    history = db["data"]
    claims = db["claims"]
    targeted = db["testCases"]
    with closing(sqlite3.connect(OUTPUT / "forecast-register.sqlite")) as con, con:
        con.execute("BEGIN")
        persist_protocols(con, records)
        replace_registry(con, records, audit)
        replace_reviews(con, claims, targeted)
        replace_history(con, history)
        replace_research(con, db["research"])


def persist_protocols(con, records):
    con.execute(
        "CREATE TABLE IF NOT EXISTS protocols (uid TEXT, version TEXT, registered TEXT, rules TEXT, PRIMARY KEY(uid,version))"
    )
    for r in records:
        rules = json.dumps(
            {
                k: r[k]
                for k in ("title", "deadline", "test", "proof", "status", "source")
            },
            sort_keys=True,
        )
        con.execute(
            "INSERT OR IGNORE INTO protocols VALUES (?,?,?,?)",
            (r["uid"], r["version"], r["registered"], rules),
        )
        if con.execute(
            "SELECT rules,registered FROM protocols WHERE uid=? AND version=?",
            (r["uid"], r["version"]),
        ).fetchone() != (rules, r["registered"]):
            raise ValueError("Increment the protocol version before changing a rule")


def replace_registry(con, records, audit):
    for table, rs in [("candidates", audit), ("watchlist", records)]:
        cols = ",".join(
            '"' + k + '" TEXT' + (" PRIMARY KEY" if k == "uid" else "") for k in rs[0]
        )
        con.execute(f"CREATE TABLE IF NOT EXISTS {table} ({cols})")
        existing = {r[1] for r in con.execute(f"PRAGMA table_info({table})")}
        for col in rs[0].keys() - existing:
            con.execute(f'ALTER TABLE {table} ADD COLUMN "{col}" TEXT')
        con.execute(f"DELETE FROM {table}")
        con.executemany(
            f"INSERT INTO {table} ("
            + ",".join(chr(34) + c + chr(34) for c in rs[0])
            + ") VALUES ("
            + ",".join("?" * len(rs[0]))
            + ")",
            [tuple(r[col] for col in rs[0]) for r in rs],
        )
    con.execute("CREATE INDEX IF NOT EXISTS deadlines ON watchlist(status, deadline)")


def replace_reviews(con, claims, targeted):
    con.execute(
        "CREATE TABLE IF NOT EXISTS expanded_claims(speaker TEXT,kind TEXT,status TEXT,record TEXT)"
    )
    con.execute("DELETE FROM expanded_claims")
    con.executemany(
        "INSERT INTO expanded_claims VALUES(?,?,?,?)",
        [(r["name"], r["kind"], r["result"], json.dumps(r)) for r in claims],
    )
    con.execute(
        "CREATE TABLE IF NOT EXISTS targeted_review (uid TEXT PRIMARY KEY,decision TEXT,deadline TEXT,record TEXT)"
    )
    con.execute("DELETE FROM targeted_review")
    con.executemany(
        "INSERT OR REPLACE INTO targeted_review VALUES(?,?,?,?)",
        [(r["uid"], r["result"], r["deadline"], json.dumps(r)) for r in targeted],
    )


def replace_history(con, history):
    con.execute(
        "CREATE TABLE IF NOT EXISTS history (speaker TEXT, made TEXT, outcome_year INTEGER, status TEXT, title TEXT, assessment TEXT, sources TEXT, evidence TEXT)"
    )
    con.execute("DELETE FROM history")
    con.executemany(
        "INSERT INTO history VALUES (?,?,?,?,?,?,?,?)",
        [
            (
                d["name"],
                d["made"],
                d["year"],
                d["result"],
                d["forecast"],
                d["assessment"],
                json.dumps(d["sources"]),
                json.dumps(d["evidence"]),
            )
            for d in history
        ],
    )
    assert con.execute(
        "SELECT COUNT(*) FROM history WHERE status IN ('Hit','Miss')"
    ).fetchone()[0] == sum(d["result"] in ("Hit", "Miss") for d in history)
