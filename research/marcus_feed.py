"""Incremental, review-only capture of public Marcus on AI RSS entries via Feedly."""

import argparse
import csv
from datetime import datetime, timezone
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urlencode

# Both stream identifiers are served over HTTPS. They have overlapping windows.
STREAMS = tuple(f"feed/{scheme}://garymarcus.substack.com/feed" for scheme in ("https", "http"))
API = "https://cloud.feedly.com/v3/streams/contents?"
POST = re.compile(r"https://garymarcus\.substack\.com/p/[a-z0-9-]+")
TIME = re.compile(
    r"\b(?:20[2-9]\d|(?:next|this|coming|within|in|by|before|during|over|than) "
    r"(?:(?:the|a|an|few|another|coming|next|end of|\d+|one|two|three|five|ten) )*"
    r"(?:days?|weeks?|months?|years?|decades?)|at the open|tomorrow|"
    r"(?:on |by )?(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)|"
    r"incoming congress|by the end)\b", re.I)
FUTURE = re.compile(
    r"\b(?:will|won[’']t|shall|might|going to|predict\w*|expect\w*|forecast\w*|"
    r"bet|doubt|anticipate|likely|unlikely|plan to|could|cannot possibly)\b", re.I)


def digest(s):
    return sha256(s.encode()).hexdigest()


def norm(text):
    return re.sub("[^a-z0-9]", "", text.lower())


def download(stream):
    url = API + urlencode({"streamId": stream, "count": 100})
    raw = subprocess.check_output(
        ["curl", "-fsSL", "--proto", "=https", "--compressed", "--max-time", "25", url],
        stderr=subprocess.PIPE)
    return json.loads(raw)


def paragraphs(body):
    body = re.sub(r"<(script|style|blockquote|figure)\b[^>]*>.*?</\1>", " ", body,
                  flags=re.I | re.S)
    for part in re.split(r"</(?:p|li|h[1-6]|figcaption)>", body, flags=re.I):
        text = " ".join(unescape(re.sub("<[^>]+>", "", part)).split())
        if text:
            yield text


def parse_entry(item, stream, now):
    url = item["originId"]
    if (item["author"] != "Gary Marcus" or not POST.fullmatch(url)
            or item["origin"]["streamId"] != stream
            or item["alternate"][0]["href"] != url
            or item.get("canonicalUrl", url) != url):
        raise ValueError("unverified attribution or URL")
    published = datetime.fromtimestamp(item["published"] / 1000, timezone.utc)
    if published > now or published.year < 2022:
        raise ValueError("date outside monitor range")
    parts = list(paragraphs(item["content"]["content"]))
    if not parts:
        raise ValueError("no text")
    cut = bool(re.search(r"read more\s*$|upgrade to (?:a )?paid|continue reading",
                         parts[-1], re.I))
    snippets = {}
    for number, p in enumerate(parts, 1):
        for sentence in re.split(r"(?<=[.!?])\s+", p):
            if TIME.search(sentence) or FUTURE.search(sentence):
                # Search signals only. The author may be quoting another speaker.
                key = digest(norm(sentence))
                snippets.setdefault(key, dict(paragraph=number, excerpt=sentence[:380],
                                               clipped=len(sentence) > 380,
                                               timed=bool(TIME.search(sentence))))
    return dict(url=url, title=item["title"], published=published.isoformat(),
                stream=stream, partial=cut, text_hash=digest("\n".join(parts)),
                snippets=snippets)


def read_csv(path):
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def baseline(project):
    data = project / "data" if (project / "data/queue.json").exists() else project
    known = {}
    def add(text, where):
        if text:
            known[digest(norm(text))] = where
    for row in json.loads((data / "queue.json").read_text())["entries"].values():
        if row["person"] == "G":
            add(row["excerpt"], "queue")
    for row in read_csv(data / "discovery.csv"):
        if row["person"] == "G":
            add(row["excerpt"], "discovery")
    for row in json.loads((data / "dataset.json").read_text())["data"]:
        if row["id"] == "G":
            for key in ("forecast", "locator", "excerpt"):
                add(row.get(key), "dataset")
    for row in read_csv(project / "watchlist.csv") + read_csv(project / "artifacts/watchlist.csv"):
        if row["speaker"] == "Gary Marcus":
            add(row["excerpt"], "watchlist")
    return known


def write_csv(path, rows, fields):
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8-sig", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: "'" + v if isinstance(v, str) and v.startswith(("=", "+", "-", "@"))
                             else v for k, v in row.items()})
    tmp.replace(path)


def capture(project, out, fetch=download, now=None):
    now = now or datetime.now(timezone.utc)
    out.mkdir(exist_ok=True, parents=True)
    state = out / "archive.json"
    previous = json.loads(state.read_text()) if state.exists() else {}
    current, errors = {}, []
    for stream in STREAMS:
        try:
            response = fetch(stream)
            if response["id"] != stream or not response["items"]:
                raise ValueError("unexpected or empty stream")
            for item in response["items"]:
                try:
                    post = parse_entry(item, stream, now)
                except (KeyError, IndexError, TypeError, ValueError, OverflowError) as err:
                    errors.append(f"{stream} skipped item {err}")
                    continue
                current.setdefault(post["url"], post)
        except (OSError, subprocess.SubprocessError, KeyError, TypeError, ValueError) as err:
            errors.append(f"{stream} {err}")
    today = now.date().isoformat()
    changed = 0
    for url, post in current.items():
        old = previous.get(url, {})
        post["first_seen"] = old.get("first_seen", today)
        post["last_seen"] = today
        post["last_changed"] = (old.get("last_changed", post["first_seen"])
                                if old.get("text_hash") == post["text_hash"] else today)
        for key, snippet in post["snippets"].items():
            earlier = old.get("snippets", {}).get(key)
            snippet["first_seen"] = (earlier.get("first_seen", post["first_seen"])
                                     if earlier else today)
        if old and old["text_hash"] != post["text_hash"]:
            changed += 1
            if post["partial"] and not old["partial"]:
                current[url] = dict(old, last_seen=today)
                errors.append(f"retained longer version of {url}")
    merged = previous | current
    known = baseline(project)
    seen = {key for p in previous.values() for key in p["snippets"]}
    inventory, leads = [], {}
    for p in sorted(merged.values(), key=lambda p: p["published"]):
        inventory.append({k: v for k,v in p.items() if k != "snippets"})
        for key, snippet in p["snippets"].items():
            leads.setdefault(key, dict(uid=key, published=p["published"], source=p["url"],
                                        partial=p["partial"], **snippet,
                                        exact_match=known.get(key, "")))
    report = dict(checked=today, retrieved=len(current), archived=len(merged),
                  new_posts=len(current.keys()-previous.keys()), changed_posts=changed,
                  partial=sum(p["partial"] for p in current.values()),
                  latest=max((p["published"] for p in current.values()), default=None),
                  signals=len(leads), new_signals=len(leads.keys()-seen-known.keys()),
                  errors=errors)
    if current:
        newest = datetime.fromisoformat(report["latest"])
        report["days_since_publication"] = (now - newest).days
        report["window_overlap"] = len(previous.keys() & current.keys())
        if previous and not report["window_overlap"]:
            errors.append("No overlap with saved feed window. Check for missing posts.")
        write_csv(out / "posts.csv", inventory, list(inventory[0]))
        write_csv(out / "signals.csv", leads.values(),
                  "uid published source partial paragraph excerpt clipped timed first_seen exact_match".split())
        tmp = state.with_suffix(".tmp")
        tmp.write_text(json.dumps(merged, ensure_ascii=False, indent=1))
        tmp.replace(state)
    (out / "status.json").write_text(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    print(json.dumps(capture(args.project, args.out or args.project / "artifacts/marcus")))
