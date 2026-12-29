"""Recheck imported verdicts and projections. Never silently change the published snapshot."""

import html
import io
import re
import sys
import zipfile
from functools import lru_cache
from urllib.request import urlopen

from onrecord.files import load


@lru_cache(None)
def download(url):
    with urlopen(url, timeout=60) as response:
        return response.read()


def promises(url):
    page = download(url).decode()
    pattern = r'<a href="([^"]*)" class="pf-statement-quote pf-bf-bg-(.*?) [^>]*>(.*?)</a>'
    for link, label, title in re.findall(pattern, page, re.S):
        title = html.unescape(re.sub("<[^>]+>", "", title)).strip()
        yield link, (title, label.removeprefix("promise-").capitalize() or "Unrated")


@lru_cache(None)
def series(url):
    archive = zipfile.ZipFile(io.BytesIO(download(url)))
    if "ameco0.zip" in archive.namelist():
        archive = zipfile.ZipFile(io.BytesIO(archive.read("ameco0.zip")))
    result = {}
    for file in archive.namelist():
        if not file.lower().endswith(".txt"):
            continue
        lines = archive.read(file).decode("latin1").splitlines()
        header = lines[0].strip().split(";")
        for line in lines[1:]:
            code = line.partition(";")[0]
            if code[:3] in ("DNK", "DEU", "USA") and code.endswith(
                (".1.1.0.0.OVGD", ".1.0.0.0.ZUTN", ".3.1.0.0.PCPH")
            ):
                result[code] = dict(zip(header, line.strip().split(";")))
    return result


def estimate(url, country, metric, year):
    row, = [values for code, values in series(url).items()
            if code.startswith(country + ".") and code.endswith("." + metric)]

    def level(y):
        return float(row[str(y)].replace(",", "."))

    if metric == "ZUTN":
        return round(level(year), 3)
    return round(100 * (level(year) / level(year - 1) - 1), 3)


def verify(snapshot):
    failures = []
    archives = {}
    for country, _, text, label, link, archive in snapshot["politics"]:
        if country == "USA":
            archives.setdefault(archive, {})[link] = (text, label)
    for url, expected in archives.items():
        current = dict(promises(url))
        failures.extend(key for key in expected.keys() | current.keys()
                        if expected.get(key) != current.get(key))
    for c, m, year, f, a, source, ref, season in snapshot["business"]:
        if (estimate(source, c, m, year), estimate(ref, c, m, year)) != (f, a):
            failures.append(f"{c} {m} {season} {year}")
    return failures


if __name__ == "__main__":
    changed = verify(load("research17.json"))
    print(f"{len(changed)} changes detected", *changed, sep="\n")
    sys.exit(bool(changed))
