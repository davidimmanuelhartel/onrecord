"""Recheck forecast leads against public sources. The offline ranking never reads leads."""

import argparse
import csv
import hashlib
import html
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

from onrecord.files import OUTPUT, rows

CUE = re.compile(
    r"\b(?:will|won[’']t|going to|probably|expect\w*|predict\w*|plan to|promise\w*|"
    r"commit\w*|we[’']ll|on track|forecast\w*|my guess|anticipate|likely|should|"
    r"coming|can expect|slated|begin|preparing|ahead of|starting)\b", re.I
)
TIME = re.compile(
    r"\b(?:20[0123]\d|q[1-4]|quarters?|this year|next year|months?|years?|second half|"
    r"by the end|in another year|this fall|next week|next summer|January|February|"
    r"March|April|May|June|July|August|September|October|November|December|later this|"
    r"next generation)\b", re.I
)


def plain(source):
    source = re.sub(r"<(script|style).*?</\1>", "", source, flags=re.I | re.S)
    return " ".join(html.unescape(re.sub("<[^>]*>", " ", source)).split())


def extract(raw, item):
    mode = item["format"]
    if mode == "pdf":
        return " ".join(subprocess.run(
            ["pdftotext", "-layout", "-", "-"], input=raw,
            stdout=subprocess.PIPE, check=True, timeout=30
        ).stdout.decode().split())
    source = raw.decode(errors="replace")
    if mode == "call":
        # Stop at the last transcript line before site navigation.
        end = source.rfind('class="transcript-sentence"')
        if end == -1:
            return ""
        source = source[:end] + source[end:].split("</span>")[0]
        parts = re.split(
            '<div class="text-lg font-bold text-default md:text-xl">([^<]+)</div>',
            source,
        )
        surname = item["speaker"].split()[-1]
        return " ".join(
            plain(body) for heading, body in zip(parts[1::2], parts[2::2])
            if surname in heading.split()
        )
    if mode == "ted":
        payload = json.JSONDecoder().raw_decode(source.split('"transcriptData":')[1])[0]
        return " ".join(" ".join(
            c["text"] for p in payload["translation"]["paragraphs"] for c in p["cues"]
        ).split())
    text = plain(source)
    if mode == "letter":
        text = text.partition("Dear friends,")[2]
        text = re.split(r"Keep learning|A MESSAGE FROM DEEPLEARNING.AI", text)[0][:5600]
    return text


def screen(item, cache):
    record = {k: item[k] for k in ("key", "speaker", "format", "url")}
    try:
        if cache:
            raw = (cache / item["key"]).read_bytes()
        else:
            with urlopen(item["url"], timeout=25) as response:
                raw = response.read()
        body = extract(raw, item)
        if len(body) < 450:
            return dict(record, status="insufficient text"), []
    except FileNotFoundError:
        return dict(record, status="unavailable"), []
    except (OSError, ValueError, IndexError, KeyError, subprocess.SubprocessError) as exc:
        return dict(record, status=type(exc).__name__), []
    sentences = re.split(r"(?<=[.!?]) (?=[A-Z0-9])", body)
    matches = [
        (item["key"], i, line) for i, line in enumerate(sentences)
        if CUE.search(line) and TIME.search(line)
    ]
    return dict(record, status="screened", sentences=len(sentences), cues=len(matches),
                sha256=hashlib.sha256(body.encode()).hexdigest()), matches


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="Local raw files named by source key")
    args = parser.parse_args()
    OUTPUT.mkdir(exist_ok=True)
    with (
        ThreadPoolExecutor(4) as pool,
        (OUTPUT / "forecast-screen.csv").open("w", newline="") as log,
        (OUTPUT / "forecast-matches.csv").open("w", newline="") as leads,
    ):
        writer = csv.DictWriter(log, fieldnames=[
            "key", "speaker", "format", "url", "status", "sentences", "cues", "sha256"
        ], lineterminator="\n")
        writer.writeheader()
        candidates = csv.writer(leads)
        candidates.writerow(["key", "sentence", "unverified_text"])
        for record, matches in pool.map(
            lambda item: screen(item, args.cache), rows("forecast-screen")
        ):
            writer.writerow(record)
            candidates.writerows(matches)


if __name__ == "__main__":
    main()
