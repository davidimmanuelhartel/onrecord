"""Combine personal checks without importing excluded rows or counting forecasts twice."""

import json

from .files import load, save


def collect_research(db):
    result = load("research17.json")
    forecasts = [d for d in db["data"] if d["result"] in ("Hit", "Miss")]
    # The pilot already contains the resolved forecasts from its expansion.
    supplemental = [
        d for d in db["claims"]
        if d["result"] in ("Supported", "Contradicted")
        or (d["result"] in ("Hit", "Miss") and d["batch"] != "AI expansion")
    ]
    earlier = [
        [d["name"], d["made"], d.get("kind", "Forecast"), d["forecast"],
         d["result"], d["assessment"], *d["sources"], *d["evidence"]]
        for d in forecasts + supplemental
    ]
    result["ai"] = earlier + result["ai"]
    return result


def export_research(result):
    save("ai-statements", [
        dict(speaker=n, date=d, kind=k, statement=t, result=r,
             context=q, source=u, evidence=" | ".join(e))
        for n,d,k,t,r,q,u,*e in result["ai"]
    ])
    save("politics", [
        dict(country=c, speaker=n, statement=t, verdict=r, source=u, archive=v)
        for c,n,t,r,u,v in result["politics"]
    ])
    save("leaders", [
        dict(country=c, speaker=n, fiscal_year=y, statement=t, source=u, report=v)
        for c,n,y,t,u,v in result["voices"]
    ])
    save("economy", [
        dict(country=c, indicator=m, target_year=y, season=s,
             forecast=f, revised=r, absolute_error_pp=round(abs(f-r),3),
             forecast_archive=u, reference_archive=v)
        for c,m,y,f,r,u,v,s in result["business"]
    ])


def replace_research(con, research):
    con.execute("CREATE TABLE IF NOT EXISTS research_records "
                "(collection TEXT, subject TEXT, record TEXT)")
    con.execute("DELETE FROM research_records")
    for key, rows in research.items():
        subject = 1 if key in ("voices", "politics") else 0
        con.executemany("INSERT INTO research_records VALUES(?,?,?)",
                        [(key, r[subject], json.dumps(r, ensure_ascii=False)) for r in rows])
