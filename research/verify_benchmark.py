"""Audit the archived public Verified leaderboard at the interview anniversary."""

import json
import sys
from pathlib import Path
from urllib.request import urlopen

from onrecord.files import load


def main():
    claims = load("claims16.json")
    url = next(
        r["evidence"][1] for r in claims if r["id"] == "D" and r["result"] == "Miss"
    )
    raw = (
        Path(sys.argv[1]).read_bytes()
        if len(sys.argv) > 1
        else urlopen(url, timeout=30).read()
    )
    board = next(r for r in json.loads(raw)["leaderboards"] if r["name"] == "Verified")
    rows = [r for r in board["results"] if r.get("date") and r["date"] <= "2025-11-11"]
    best = max(rows, key=lambda r: r["resolved"])
    print(len(rows), best["name"], best["date"], best["resolved"])
    assert len(rows) == 152 and best["resolved"] == 78.8


if __name__ == "__main__":
    main()
