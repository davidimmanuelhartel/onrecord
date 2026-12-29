"""Offline snapshot pipeline. Keep statistics scoped to their original cohort."""

import json
from .international import collect_research, export_research

from .database import write_database
from .files import OUTPUT, load, rows, save
from .population import assess
from .registry import load_registry
from .render import render
from .reviews import apply_reviews


def calculate_baseline(db):
    records = db["watch"]
    # A descriptive statistic over curated records, independent of score filters.
    db["verifiability"] = []
    for k, v in db["views"].items():
        history = [d["result"] for d in db["data"] if d["id"] == k]
        current = [r["status"] for r in records if r["speaker"] == v["name"]]
        assert set(history) <= {"Hit", "Miss", "Excluded"}
        assert set(current) <= {"Scheduled", "Needs protocol", "Source pending"}
        resolved = history.count("Hit") + history.count("Miss")
        scheduled = current.count("Scheduled")
        for group, n, total in [
            (
                "Combined",
                resolved + scheduled,
                len(history) + scheduled + current.count("Needs protocol"),
            ),
            ("Historical", resolved, len(history)),
            ("Open", scheduled, scheduled + current.count("Needs protocol")),
        ]:
            db["verifiability"].append(
                dict(
                    speaker=v["name"],
                    group=group,
                    checkable=n,
                    total=total,
                    percent=round(100 * n / total, 1) if total else None,
                )
            )
    db["selection"] = assess(db)

    save("verifiability", db["verifiability"])


def build():
    records, latest, screening = load_registry()
    db = load("dataset.json")
    db.update(
        leads=rows("discovery"),
        monitor=load("monitor.json"),
        latestIds=[r["uid"] for r in latest],
        watch=records,
        screening=[{k: v for k, v in r.items() if k != "context"} for r in screening],
    )
    by_name = {v["name"]: k for k, v in db["views"].items()}
    for d in db["data"]:
        if d["id"] == "S" and d["name"] == "Sam Altman":
            d["id"] = "A"
        assert d["id"] == by_name[d["name"]]
    db["aiReview"] = rows("semantic-comparison")
    db["recheck"] = rows("recheck-rates")

    calculate_baseline(db)
    q = load("queue.json")
    db["audit"] = load("audit.json")
    apply_reviews(db)
    db["coverage"] = {
        "run": q["run"],
        "reports": q["reports"],
        "counts": {
            k: [
                sum(
                    v["person"] == k and v["signal"] == s for v in q["entries"].values()
                )
                for s in ["forecast", "fact"]
            ]
            for k in db["views"]
        },
    }

    db["research"] = collect_research(db)
    export_research(db["research"])
    write_database(db, screening)
    save("new-forecasts", latest)
    save("watchlist", records)
    save("watchlist-audit", screening)
    (OUTPUT / "ranked-current.json").write_text(
        json.dumps(db["data"], indent=1, ensure_ascii=False), encoding="utf-8"
    )
    render(db)
