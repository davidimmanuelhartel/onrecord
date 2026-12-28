# OnRecord

Explore AI forecasts by Gary Marcus, Sam Altman and Elon Musk. Open index.html locally or run `python3 build.py` from this directory to rebuild the dashboard and SQLite register from the included research snapshots. The build uses the Python standard library. The hosted submission service and upstream collection pipeline are outside this snapshot.

## Reading the results

Every resolved call has equal weight. The score is hits divided by hits plus misses. Scope, evidence coverage and sample sizes vary. This is a selected historical sample and cannot establish general trustworthiness.

The latest stage adds a single directional miss for Marcus. Case 506 in source-review.csv is documented by a public quote receipt. Direct access to the original blog was blocked. The reported tender agreement is the decision point. A probability cannot be falsified by one outcome. Select the preceding review stage to omit this call. The verifiability analysis is a separate earlier snapshot.

## Audit and development

Edit dashboard.html, register.html and register.js before rebuilding. decisions14.py imports the reviewed CSV. fetch14.py is an optional network-dependent recheck using curl, with editorial decisions recorded in code. Normalized offsets are zero-based in the cleaned lowercase ASCII alphanumeric text. They identify the first match. Repeated matches may need manual disambiguation.

The four *check.cjs scripts use Node, Playwright and Chromium at /usr/bin/chromium. Run each with Node after building.

Keep this repository private pending a rights and privacy review. It includes third-party excerpts and research queues. No redistribution license is granted for those materials. Do not serve the repository root publicly.

## AI expansion

`python3 screen16.py` screens the 30 documents in sources16.json and writes source fingerprints and sentence counts to screen16.csv. Redirect standard output to a local file for the matching passages. The Batch is limited to opening letters, capped at 3,800 characters. Multi-speaker transcripts include questions and other participants. Automated matches are leads only. The sample includes twelve NVIDIA calls and ten Ng letters, with much less source coverage for the other speakers. Web pages can change.

claims16.json contains separate editorial decisions from targeted reading, including statements outside the timing filter. Only four hit or miss records enter the historical leaderboard. The other categories are stored in the expanded_claims table alongside the reviewed forecasts. Run `python3 verify16.py` to reproduce the dated SWE-bench comparison from a pinned leaderboard snapshot. The deadline and benchmark variant are retrospective interpretations. Historical verification panels are unchanged.
