"""Apply editorial decisions only after calculating the original cohort statistics."""

from .files import load, rows, save


def outcome(r):
    return dict(
        id={"Sam Altman": "A", "Gary Marcus": "G", "Elon Musk": "M"}[r["speaker"]],
        name=r["speaker"],
        made=r["date"][:7],
        year=int(r["deadline"][:4]),
        result=r["result"],
        category=r["category"],
        forecast=r["forecast"],
        assessment=r["assessment"],
        sources=list(filter(None, [r["source"], r["original_link"]])),
        evidence=r["evidence"],
        candidate=r["uid"],
        locator=r["date"] + " · " + r["excerpt"],
        batch="Targeted review",
    )


def source_review():
    audit = rows("source-review")
    assert len({r["uid"] for r in audit}) == 460
    (r,) = [r for r in audit if r["decision"] == "Miss"]
    assert r["case"] == "506" and r["quote_hash"].startswith("3b211a")
    return [
        dict(
            id="G",
            name=r["speaker"],
            made="2023-11",
            year=2024,
            result="Miss",
            category="Markets",
            forecast="OpenAI’s proposed secondary share sale at an $86B valuation led by Thrive was unlikely to close.",
            assessment=r["note"],
            sources=[r["original_link"], r["source"], r["receipt"]],
            evidence=r["evidence"].split(" | "),
            candidate=r["uid"],
            locator="2023-11-20 · paragraph 4 via PunditClaims · " + r["excerpt"],
            batch="Original source review",
        )
    ]


def load_expansion():
    # Only the original expansion belongs to the historical forecast pilot.
    pilot = load("claims16.json")
    claims = (
        pilot + load("ai-additions.json") + load("ai-reviews.json")
        + load("forecast-search.json")
    )
    speakers = {r["id"]: r["name"] for r in claims}
    assert all(speakers[r["id"]] == r["name"] for r in claims)
    added = [r for r in pilot if r["result"] in ("Hit", "Miss")]
    assert all(r["kind"] == "Forecast" and r["evidence"] and r["year"] for r in added)
    assert len({(r["name"], r["forecast"]) for r in claims}) == len(claims)

    return claims, speakers, added


def assign_batches(db):
    original = load("initial.json")["entries"]
    for row in db["data"]:
        uid = row.get("candidate")
        for key, batch in [
            ("round6", "External review"),
            ("round5", "Source checks"),
            ("round4", "Forecast review"),
            ("round3", "Evidence review"),
        ]:
            if uid in db.get(key, []):
                row["batch"] = (
                    "Q3 2026" if key == "round6" and row["year"] == 2026 else batch
                )
                break
        else:
            row["batch"] = (
                "Pilot"
                if "candidate" not in row
                else "Original queue"
                if uid in original
                else "New sources"
            )


def apply_reviews(db):
    assign_batches(db)
    targeted = load("evidence13.json")
    save(
        "targeted-review",
        [dict(r, evidence=" | ".join(r["evidence"])) for r in targeted],
    )
    results = [outcome(r) for r in targeted if r["result"] in ("Hit", "Miss")]
    seen = {r.get("candidate") for r in db["data"]}
    for row in results + source_review():
        if row["candidate"] in seen:
            raise ValueError("Duplicate scored candidate")
        seen.add(row["candidate"])
        db["data"].append(row)
    claims, speakers, added = load_expansion()
    db["data"].extend(added)
    db.update(claims=claims, speakers=speakers, testCases=targeted)
