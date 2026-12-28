import hashlib
import re

from .files import load, rows, save


def pool(db):
    q = load("queue.json")["entries"]
    omit = {
        r["uid"]
        for r in rows("review")
        if r["decision"] in ("fact_only", "repeat", "pilot_overlap")
        or r["screen"] == "Grouped"
    }
    omit.update(
        r["uid"]
        for r in rows("evidence-review")
        if r["exact_prior_uid"] or r["decision"] in ("fact_only", "repeat")
    )
    for f in ["forecast-review", "individual-review", "external-review"]:
        omit.update(
            r["uid"] for r in rows(f) if r["status"] in ("Grouped", "Related excerpt")
        )
    omit.update(
        r["uid"]
        for r in db["screening"]
        if r["status"] in ("Grouped", "Related excerpt")
    )
    focused = {r["uid"] for r in rows("forecast-review")}
    out = {}
    seen = set()

    def add(uid, name, text, status, source, origin):
        key = (name, re.sub("[^a-z0-9]", "", text.lower()))
        if uid in out or (status == "Unknown" and key in seen):
            return
        seen.add(key)
        out[uid] = dict(
            uid=uid,
            speaker=name,
            status=status,
            origin=origin,
            excerpt=text,
            source=source,
        )

    for d in db["data"]:
        add(
            d.get("candidate", "pilot-" + str(len(out))),
            d["name"],
            d["forecast"],
            d["result"],
            d["sources"][0],
            "History",
        )
    for r in db["watch"]:
        if r["status"] != "Source pending":
            add(
                r["uid"],
                r["speaker"],
                r["excerpt"],
                r["status"],
                r["source"],
                "Register",
            )
    assert len(out) == len(db["data"]) + sum(
        r["status"] != "Source pending" for r in db["watch"]
    )
    for r in rows("review"):
        u = r["uid"]
        if u in omit:
            continue
        if (
            q[u]["signal"] == "forecast"
            or r["model_type"] == "forecast"
            or u in focused
        ):
            add(u, r["speaker"], r["excerpt"], "Unknown", r["source"], "Queue")
    for r in db["leads"]:
        if re.search(
            r"\b(will|would|won’t|expect|predict\w*|going to|next|might|may|shall|bet|by 20\d\d|this decade|in a decade)\b|’ll\b",
            r["excerpt"],
            re.I,
        ):
            add(
                r["uid"],
                db["views"][r["person"]]["name"],
                r["excerpt"],
                "Unknown",
                r["url"],
                "Discovery",
            )
    return list(out.values())


def draw(a):
    for n in ["Elon Musk", "Sam Altman", "Gary Marcus"]:
        yield from sorted(
            [r for r in a if r["status"] == "Unknown" and r["speaker"] == n],
            key=lambda r: hashlib.sha256(("audit-v1" + r["uid"]).encode()).digest(),
        )[:40]


future = re.compile(
    r"\b(will|won't|going to|predict(?:s|ion)?|expect(?:s|ed)?|anticipate|likely|unlikely|forecast|plan(?:s)? to|shall|bet|soon|never|by 20\d\d|next (?:year|week|month|quarter))\b|'ll\b",
    re.I,
)


def flag(t):
    t = t.lower().replace("’", "'").strip("“” ")
    return bool(future.search(t) and not t.endswith("?"))


def assess(db):
    a = pool(db)
    reviews = {r["uid"]: r["audit"] for r in rows("sample-audit")}
    for r in a:
        r["cue"] = int(flag(r["excerpt"]))
        r["audit"] = reviews.get(r["uid"], "")
    db["timing"] = timing(a)
    save("population-audit", a)
    report = []
    for v in db["views"].values():
        name = v["name"]
        subset = [r for r in a if r["speaker"] == name]
        base = next(
            r
            for r in db["verifiability"]
            if r["speaker"] == name and r["group"] == "Combined"
        )
        n = base["checkable"]
        c = base["total"]
        assert sum(r["status"] != "Unknown" for r in subset) == c
        assert sum(r["status"] in ["Hit", "Miss", "Scheduled"] for r in subset) == n
        for group in ["Captured", "Cue"]:
            group_rows = [
                r
                for r in subset
                if group == "Captured" or r["cue"] or r["status"] != "Unknown"
            ]
            size = len(group_rows)
            # Unknown candidates are never labelled as misses or untestable.
            report.append(
                dict(
                    speaker=name,
                    group=group,
                    checkable=n,
                    total=size,
                    percent=round(100 * n / size, 2),
                    selected=c,
                    selected_rate=base["percent"],
                    unknown=size - c,
                    excluded_or_pending=c - n,
                    gap_pp=round(100 * n / c - 100 * n / size, 2),
                    upper=round(100 * (n + size - c) / size, 2),
                )
            )
    save("selection", report)
    return report


# Compare original wording only. Never infer a horizon from an editorial title.
horizon = re.compile(
    r"\b(?:by|before|until|through|in|during|for|end of|early|late|mid)[ -]+(?:the (?:end|start) of )?(?:20\d\d|q[1-4]|jan\w*|feb\w*|march|april|may|june|july|august|sept\w*|oct\w*|nov\w*|dec\w*)\b|\b(?:next|this|coming|within|in) (?:the )?(?:(?:\d+|one|two|three|four|five|six|ten|a) )?(?:days?|weeks?|months?|years?|decades?|quarters?)\b|\b(?:q[1-4]|tomorrow|year.end)\b",
    re.I,
)


def timing(a):
    raw = {r["uid"]: r["excerpt"] for r in rows("review")}
    out = []
    for r in a:
        t = raw.get(r["uid"], r["excerpt"] if r["origin"] != "History" else "")
        r["time_marker"] = int(bool(horizon.search(t))) if t else ""
        r["original_excerpt"] = t
    for s in sorted({r["speaker"] for r in a}):
        allrows = [r for r in a if r["speaker"] == s and r["time_marker"] != ""]
        chosen = [r for r in allrows if r["status"] != "Unknown"]

        def pct(rs):
            return 100 * sum(r["time_marker"] for r in rs) / len(rs)

        out.append(
            dict(
                speaker=s,
                selected_n=len(chosen),
                selected_marked=sum(r["time_marker"] for r in chosen),
                selected_rate=round(pct(chosen), 1),
                all_n=len(allrows),
                all_marked=sum(r["time_marker"] for r in allrows),
                all_rate=round(pct(allrows), 1),
                gap=round(pct(chosen) - pct(allrows), 1),
            )
        )
    save("timing", out)
    return out
