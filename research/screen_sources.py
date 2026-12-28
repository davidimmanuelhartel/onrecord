"""Re-run the dated-lead screen on the selected expansion corpus. No automatic scoring."""

import csv
import hashlib
import html
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

from onrecord.files import OUTPUT, load

cue = re.compile(
    r"\b(?:will|won’t|won't|going to|probably|expect\w*|predict\w*|plan to|promise\w*|commit\w*|we[’']ll|on track|forecast\w*|my guess|in another year)\b",
    re.I,
)
time = re.compile(
    r"\b(?:20[0123]\d|q[1-4]|quarter|this year|next year|months?|years?|second half|by the end|in another year)\b",
    re.I,
)


def screen(item):
    name, url = item
    if len(sys.argv) > 1:
        s = Path(sys.argv[1], hashlib.sha256(url.encode()).hexdigest()).read_text()
    else:
        raw = urlopen(url, timeout=25).read().decode(errors="replace")
        if "ted.com" in url:
            t = json.JSONDecoder().raw_decode(raw.split('"transcriptData":')[1])[0]
            s = " ".join(
                x["text"] for p in t["translation"]["paragraphs"] for x in p["cues"]
            )
        else:
            s = html.unescape(
                re.sub(
                    "<[^>]*>",
                    " ",
                    re.sub(r"<(script|style).*?</\1>", "", raw, flags=re.S | re.I),
                )
            )
    s = " ".join(s.split())
    if len(s) < 1000:
        raise ValueError(url)
    if "the-batch" in url:
        s = s.split("Dear friends,")[1].split("Keep learning")[0][:3800]
    hits = [
        x for x in re.split(r"(?<=[.!?])\s+", s) if cue.search(x) and time.search(x)
    ]
    return [name, url, hashlib.sha256(s.encode()).hexdigest(), len(hits), hits]


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as pool:
        rows = list(pool.map(screen, load("sources16.json")))
    OUTPUT.mkdir(exist_ok=True)
    with open(OUTPUT / "screen16.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["speaker", "url", "text_sha256", "dated_sentence_matches"])
        for row in rows:
            w.writerow(row[:-1])
    for name, url, _, _, hits in rows:
        for x in hits:
            print(name, url, x, sep="\t")
