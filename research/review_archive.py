import collections
import concurrent.futures as cf
import hashlib
import html
import json
import re
import subprocess

from onrecord.files import OUTPUT, rows, save


def digest(u):
    return hashlib.sha256(u.encode()).hexdigest()


def get(u):
    (OUTPUT / "archive-cache").mkdir(parents=True, exist_ok=True)
    f = (OUTPUT / "archive-cache") / digest(u)
    if not f.exists():
        raw = subprocess.run(
            ["curl", "-fsSL", "--compressed", "--max-time", "16", u],
            capture_output=True,
        )
        if raw.returncode:
            return ""
        f.write_bytes(raw.stdout)
    return f.read_text(errors="ignore")


def origin(s):
    m = re.search(r'blockquote cite="([^"]+)', s) or re.search(
        r'(https://garymarcus.substack.com/p/[^"? <]+)', s
    )
    return html.unescape(m[1]) if m else ""


def prefetch(cases):
    with cf.ThreadPoolExecutor(5) as pool:
        urls = sorted(set(r["source"] for r in cases))
        sources = dict(zip(urls, pool.map(get, urls)))
        origins = sorted(set(origin(s) for s in sources.values() if origin(s)))
        print(
            len(origins),
            collections.Counter(x.split("/")[2] for x in origins),
            flush=True,
        )
        print(sum(bool(s) for s in pool.map(get, origins)))


def norm(s):
    return re.sub("[^a-z0-9]", "", s.lower())


def clean(raw):
    if "ted.com" in raw and '"transcript":' in raw:
        try:
            return json.JSONDecoder().raw_decode(raw.split('"transcript":')[1])[0]
        except ValueError:
            pass
    return " ".join(
        html.unescape(
            re.sub(
                "<[^>]*>",
                " ",
                re.sub(r"<(style|script).*?</\1>", "", raw, flags=re.S | re.I),
            )
        ).split()
    )


def review(cases):
    import functools

    @functools.lru_cache(None)
    def page(u):
        raw = get(u)
        return norm(clean(raw)), origin(raw), digest(raw)

    notes = {
        506: "Benzinga reported on February 16, 2024 that the delayed Thrive-led tender agreement was finalized at an $86B valuation. The Guardian also reported a deal above $80B. We count the agreement as closing the named deal. This scores the direction of “unlikely” only. One outcome cannot disprove a probability. The quote is archived and direct blog access was blocked.",
        510: "Conditional fragment. The new OpenAI board retained Adam D’Angelo. The excerpt does not specify whether every member must resign.",
        507: "No threshold for how many employees would leave or by when.",
        494: "Potential overlap with the existing litigation call. No distinct filing threshold.",
        134: "Agent demo reliability overlaps an existing call without a separate test.",
        139: "No measure of what constitutes a major focus.",
        189: "List membership and cutoff unresolved.",
        520: "An election result alone cannot establish causal influence.",
        1204: "Unclear antecedent for 2026 and the year has not ended at review.",
        649: "Potential overlap with the 2022 driving forecast. No separate safety benchmark.",
        889: "Possible repetition of case 888.",
        863: "Battery production outside the AI sample.",
        985: "Battery production outside the AI sample.",
        999: "Semi production outside the AI sample.",
        28: "No observable threshold for a power struggle.",
        42: "No operational definition of pivotal.",
        1194: "No measurable threshold for technological wonders.",
    }
    for i in [1007, 1008, 1009]:
        notes[i] = "No independently specified regulator or safety acceptance test."

    def check(r):
        k = int(r["case"])
        u = r["source"]
        q = norm(r["excerpt"])
        s, o, h = page(u)
        assert q and q in s, k
        receipt = locator = qh = ""
        if r["speaker"] == "Gary Marcus":
            receipt = (
                "https://raw.githubusercontent.com/davegoldblatt/punditclaims/main/data/occurrences/"
                + u.split("/")[-1]
                + "-o1.yaml"
            )
            t = get(receipt)
            assert o and q in norm(t) and "status: exact" in t, k
            locator = re.search("excerpt_locator: (.*)", t)[1]
            qh = re.search("quote_hash: (.*)", t)[1]
        evidence = {
            506: "https://www.benzinga.com/news/24/02/37191268/openai-employees-given-green-light-to-sell-shares-at-whopping-86b-valuation-report | https://www.theguardian.com/technology/2024/feb/16/microsoft-openai-valuation-artificial-intelligence",
            510: "https://openai.com/index/sam-altman-returns-as-ceo-openai-has-a-new-initial-board/",
        }.get(k, "")
        return dict(
            case=k,
            uid=r["uid"],
            speaker=r["speaker"],
            date=r["date"],
            excerpt=r["excerpt"],
            decision="Miss" if k == 506 else "Unscored",
            note=notes.get(
                k,
                "No distinct, sufficiently specified AI outcome established from this passage.",
            ),
            source=u,
            access="Archive plus quote receipt"
            if receipt
            else "Blog"
            if "blog.samaltman.com" in u
            else "Transcript",
            normalized_match=True,
            normalized_offset=s.index(q),
            match_count=s.count(q),
            source_text_sha256=h,
            original_link=o if receipt else u,
            receipt=receipt,
            locator=locator,
            quote_hash=qh,
            evidence=evidence,
        )

    with cf.ThreadPoolExecutor(4) as pool:
        save("source-review", list(pool.map(check, cases)))


if __name__ == "__main__":
    cases = [r for r in rows("recheck") if r["second_pass"] == "Unclear"]
    prefetch(cases)
    review(cases)
