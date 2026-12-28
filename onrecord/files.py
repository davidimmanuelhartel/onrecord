"""Repository paths and file formats shared by the offline build and research tools."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
WEB = ROOT / "web"
OUTPUT = ROOT / "artifacts"
SITE = ROOT / "dist"


def load(filename):
    return json.loads((DATA / filename).read_text(encoding="utf-8"))


def rows(name):
    with (DATA / f"{name}.csv").open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def save(name, items):
    OUTPUT.mkdir(exist_ok=True)
    with (OUTPUT / f"{name}.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=items[0])
        w.writeheader()
        w.writerows(items)
