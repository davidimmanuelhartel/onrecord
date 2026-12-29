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

Edit inputs in `data/` and rebuild. The numbered intake and evidence files identify original research rounds. The baseline intentionally precedes later review batches. The AI expansion uses `claims16.json`. Only forecast hits and misses enter the historical pilot. The combined ranking also counts resolved facts. Keep speaker IDs stable and update the historical tests when adding a new review round.

Generated CSVs, ranked JSON and the SQLite register live in `artifacts/`. Keep the database across builds to retain protocol history. Increment the protocol version when changing registered rules. Neither generated directory is committed.

## Deploy to Vercel

In the existing Vercel project for `onrecord.davidhartel.com`, connect
`davidimmanuelhartel/onrecord` under **Settings → Git**. Use the repository root
and set **Settings → Environments → Production** to track `main`.

Once connected, pushes to `main` trigger the build and Python tests in
`vercel.json`. Vercel serves only `dist/`. Other Git branches skip the build.
The local preview, database and CSV exports stay outside the published directory.

## Reproduce research checks

Run these optional commands from the repository root. Inspect generated reports before promoting any changes into the versioned inputs.

- `python3 -m research.screen_sources` screens the 30 sources listed in sources16.json. It writes fingerprints and counts to artifacts/screen16.csv and prints matching passages. The Batch is limited to opening letters capped at 3,800 characters. Interview matches include other speakers. Web pages can change.
- `python3 -m research.verify_benchmark` checks the pinned SWE-bench leaderboard. The benchmark variant and anniversary cutoff are retrospective interpretations.
- `python3 -m research.review_archive` uses curl to check 460 passages against linked sources. Normalized offsets identify the first match. Repeated matches may need manual review.

The collection pipeline and hosted submission service are outside this repository. No redistribution rights for third-party material are implied.

## Follow-up search for 15 AI speakers

Run `python3 -m research.forecast_search` with Poppler’s `pdftotext` installed.
Use `--cache DIR` to read raw downloads named by source key. The command
writes a fresh inventory and candidate excerpts to `artifacts/` only.

- `data/forecast-screen.csv` records 580 speaker and source pairs. 541 yielded
  enough text for screening, with 538 distinct text hashes. Others were missing
  or too short after extraction. Shared interviews and mirrors can recur.
- The screen searches CEO turns on earnings calls, TED transcripts, the opening
  5,600 characters of newsletter letters, PDFs and selected public pages.
  It flags sentences with timing and prediction terms. It misses some forecasts
  and includes interviewers, quotes, and page navigation. Editors also looked
  beyond the flagged sentences. Counts are search signals, not forecasts.
- `data/forecast-search.json` contains the selected checks. Match the exact
  passage to its speaker, check dates, distinguish plans from predictions,
  and look for the same event in prior reviews before adding another record.
  Each financial period or product outcome counts once per speaker. Scope
  includes AI infrastructure and related businesses. Annual guidance can overlap
  quarterly guidance. Scheduled events are much easier to observe than broad
  technology trends. The five forecast categories describe this mix without
  changing scores. Some outcomes use company reporting or self-assessments.
- `data/forecast-leads.csv` keeps selected unresolved or excluded statements
  and follow-up criteria separate from the ranking and the forecast register.
  Neither file is a census of all statements by these speakers.

## International review

Open `#statements` for the combined AI sample. The original forecast-only
pilot stays available at `#rankings`. The expanded view includes the pilot's
hits and misses, resolved personal facts from the previous review, and the
additional records in `data/research17.json`. Each counts once. The display
threshold of 30 is applied after filtering and is not a statistical guarantee.
Product announcements are overrepresented. Company publications can document
a launch without independently validating claims about performance.

Politics and Business are marked “Coming soon” in `dist/index.html`.
The public page only embeds AI research. Open `artifacts/preview.html`
locally to review both spaces with the same build. Keep this preview out of deployments.

At `#politics`, US promise titles and labels come from the PolitiFact archives.
Kept share divides kept promises by all listed records, including missing
labels. German and Danish items are selected English summaries of CORRECTIV
and TjekDet checks. Never compare their verdict mix to promise completion.

At `#business`, executive disclosures are checked against the reporting
company's own tables or partner lists. The macroeconomic tab uses European
Commission AMECO archives. OVGD and PCPH are annual percentage changes in
real GDP and the private consumption deflator. ZUTN is the unemployment rate.
Each spring or autumn observation targets the next calendar year and uses
autumn 2025 as the revised reference. Missing archives are omitted.
The mean absolute error weights each vintage equally.

Run `python -m research.check_international` with internet access to recheck
the recorded US archives and economic estimates. Investigate changes before
editing the snapshot. The command does not evaluate personal statements.
The offline build writes CSV exports under `artifacts/` and stores the same
four collections in the SQLite table `research_records`.

## Marcus on AI public RSS review

Run `python3 build.py` first for the current watchlist and then run
`python3 -m research.marcus_feed`. The latter reads the public Feedly
streams for both historical feed identifiers over HTTPS. This is a rolling
window. Neither the number of items returned nor the absence of a truncation
marker proves full coverage. The two streams represent the same publisher.

Retain `artifacts/marcus/archive.json` between runs. The collector stores
metadata, fingerprints and short candidate passages, and exports a post
index, signal CSV and status report beside the archive. For the existing
monitor at `/workspace/monitor.py`, use the same command with
`--project /workspace --out /workspace/marcus`. That monitor invokes the
collector automatically. Generated files stay local.

Review changes to the article hash even when there are no new sentences.
Check speaker, surrounding text, time, conditions and semantic overlap.
A lexical signal can be someone else's words. The paragraph numbers refer
to extracted text, and a clipped passage needs the source for context.
Treat the annual list as incomplete if the public excerpt stops before it.
No signals are automatically registered, published or scored.
