"""Merge registered protocols and later intakes without changing the historical sample."""

import re

from .files import load
from .files import rows as read_rows


def load_registry():
    rows = {
        int(r["index"]): r
        for r in read_rows("external-review")
        if r["status"] == "Open"
    }
    config = load("protocols.json")
    plans = {int(i): p for i, p in config["plans"].items()}
    dup = {int(i): v for i, v in config["duplicates"].items()}
    flags = {int(i): v for i, v in config["flags"].items()}
    for i, p in plans.items():
        if rows[i]["uid"] != p["uid"]:
            raise ValueError(f"Stale protocol for row {i}")
    audit = []
    for i, r in rows.items():
        s = r["excerpt"]
        p = plans.get(i)
        if p:
            status = p["status"]
            note = p["test"]
        elif i in dup:
            status = "Related excerpt"
            note = "See " + plans[dup[i]]["title"]
        elif i in flags:
            status = "Undefined test"
            note = flags[i]
        elif r["prior_flag"] == "Scope flag":
            status = "Scope review"
            note = r["assessment"]
        elif re.search(r"\b(202[6-9]|20[3-9]\d|decade)\b", s) or (
            r["date"][:4] == "2025" and "next year" in s.lower()
        ):
            status = "Undefined test"
            note = "No finite, clear and unconditional AI outcome established from this wording."
        elif re.search(
            "202[0-5]|this year|this quarter|next year|next month|next week|within (a|the next) (few months|year)",
            s,
            re.I,
        ):
            status = "Earlier date signal"
            note = "Check past dates and context before any retrospective decision."
        elif r["prior_flag"] == "Context needed":
            status = "Context needed"
            note = r["assessment"]
        else:
            status = "No confirmed deadline"
            note = (
                "No independently testable future deadline confirmed. "
                + r["assessment"]
            )
        audit.append(
            dict(
                index=i,
                uid=r["uid"],
                speaker=r["speaker"],
                made=r["date"],
                status=status,
                reason=note,
                linked_uid=plans[dup[i]]["uid"] if i in dup else "",
                excerpt=s,
                source=r["source"],
                locator=r["locator"],
                origin=r["archive_origin"],
                context=r["context"],
            )
        )

    latest = load("intake15.json")
    incoming = load("intake7.json") + load("intake8.json") + latest
    for r in incoming:
        assert (
            r["test"]
            and r["proof"]
            and (
                r["deadline"] > r["registered"]
                or (
                    r["status"] == "Needs protocol"
                    and not r["deadline"]
                    and not r["review"]
                )
            )
        )
    assert len({r["uid"] for r in list(plans.values()) + incoming}) == len(plans) + len(
        incoming
    )
    records = sorted(
        list(plans.values()) + incoming, key=lambda d: (d["deadline"], d["made"])
    )
    return records, latest, audit
