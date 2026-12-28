# OnRecord

OnRecord compares public AI forecasts and keeps factual claims, plans and promises separate. Each resolved forecast counts once. The sample is selective and small for some speakers.

## Run locally

Use Python 3.10+ and the standard library. The build works offline.

```sh
python3 build.py
```

Open `dist/index.html` directly. This self-contained file includes third-party research excerpts. Keep the deployment access controlled. Serve only `dist/`. The standalone submission form exports JSON locally.

## Project map

| Path | Responsibility |
| --- | --- |
| `data/` | Versioned research inputs, source metadata, decisions and protocols |
| `onrecord/pipeline.py` | Load inputs, calculate historical statistics, apply later reviews and produce outputs |
| `onrecord/registry.py` | Combine upcoming forecasts with the original screening queue |
| `onrecord/population.py` | Analyze selection, timing and verifiability in the original sample |
| `onrecord/reviews.py` | Assign historical review rounds and select resolved forecasts |
| `onrecord/database.py` | Write SQLite in one transaction and enforce protocol versions |
| `onrecord/render.py` | Assemble templates, styles, data and scripts into one file |
| `web/` | Page templates and CSS. Feature scripts live in `web/js/` |
| `research/` | Optional network-dependent source checks, separate from the build |
| `tests/` | Python data checks and browser tests at 375 and 1280 pixels |

The browser scripts share one classic script scope for inline handlers and offline use. The load order is explicit in `render.py`. The ranking model defines batch order and baseline comparisons. Navigation runs last.

## Development

Use Node 22+ for browser tests. Set CHROMIUM to a system Chromium executable or install the bundled browser if /usr/bin/chromium is unavailable.

```sh
npm ci
npx playwright install chromium
npm test
```

The test command rebuilds the site, checks SQLite and JSON consistency, and runs all five browser suites. For Python checks alone, run `python3 -m unittest discover -s tests` after building. Use `npm run format` for frontend files and `ruff format onrecord research tests build.py` for Python.

## Data changes

Edit inputs in `data/` and rebuild. The numbered intake and evidence files identify original research rounds. The baseline intentionally precedes later review batches. The AI expansion uses `claims16.json`. Only forecast hits and misses enter the ranking. Keep speaker IDs stable and update the historical tests when adding a new review round.

Generated CSVs, ranked JSON and the SQLite register live in `artifacts/`. Keep the database across builds to retain protocol history. Increment the protocol version when changing registered rules. Neither generated directory is committed. A Git push alone does not deploy this site.

## Reproduce research checks

Run these optional commands from the repository root. Inspect generated reports before promoting any changes into the versioned inputs.

- `python3 -m research.screen_sources` screens the 30 sources listed in sources16.json. It writes fingerprints and counts to artifacts/screen16.csv and prints matching passages. The Batch is limited to opening letters capped at 3,800 characters. Interview matches include other speakers. Web pages can change.
- `python3 -m research.verify_benchmark` checks the pinned SWE-bench leaderboard. The benchmark variant and anniversary cutoff are retrospective interpretations.
- `python3 -m research.review_archive` uses curl to check 460 passages against linked sources. Normalized offsets identify the first match. Repeated matches may need manual review.

The collection pipeline and hosted submission service are outside this repository. No redistribution rights for third-party material are implied.
