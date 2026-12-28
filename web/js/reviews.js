function reviewCases(speaker) {
  const esc = (t) =>
    t.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
  show(
    "<label>TARGETED REVIEW · 28 DEC 2026</label><h2>" +
      (speaker || "Eleven forecasts revisited") +
      "</h2><p>2 hits · 4 misses · 3 open · 2 not due across all speakers. Only hits and misses enter the latest ranking.</p><p>Two Musk calls said “good chance”. We grade the dated events under the original rules. Leaving both out gives Musk 12/37 (32.4%) instead of 12/39 (30.8%).</p>" +
      testCases
        .filter((r) => !speaker || r.speaker === speaker)
        .map(
          (r) =>
            `<div class="line evidence13"><b class="${r.result === "Not due" ? "" : r.result}">${r.result}</b> · ${r.speaker} · Due ${r.deadline}<h3>${esc(r.forecast)}</h3><p>${esc(r.assessment)}</p><small>Decision rule</small><p>${esc(r.rule)}</p><blockquote>${esc(r.excerpt)}</blockquote><small>Statement · ${r.date}</small>${links([r.source, r.original_link].filter(Boolean))}<small>Evidence and sources checked</small>${links(r.evidence)}</div>`,
        )
        .join(""),
  );
}
function sourceReview() {
  const d = data.find((x) => x.batch === "Original source review");
  show(
    `<label>SOURCE REVIEW · 460 EXCERPTS</label><h2>Gary Marcus · 28/28 → 28/29</h2><p>We matched 160 archived Marcus quotations, 267 Musk passages and 33 Altman passages to their linked texts after normalization. The 459 unscored cases include vague statements, possible repeats and unclear references.</p><h3>Miss · OpenAI secondary sale</h3><p>${d.locator}</p><p>${d.assessment}</p><p>Statement · ${links(d.sources)}</p><p>Outcome · ${links(d.evidence)}</p><h3>How sensitive is the ranking?</h3><p>Exclude this qualified call and Marcus stays at 100%. Also exclude the two Musk “good chance” misses and Musk rises to 12/37 (32.4%). Altman stays at 21/25 (84%). The order holds either way.</p>`,
  );
}
function auditView() {
  show(
    `<label>REVIEW LOG · ALL SOURCES</label><h2>From candidates to results</h2><p>External review · 1,165 open records. Each was searched against 26,456 passages from 1,660 dated articles. Five later sources per record were ranked by text and semantic similarity. Similarity can surface unrelated reports or repetitions. Only separately verified outcomes enter the scores.</p><div class=line><b>9 newly scored · 7 hits · 2 misses</b><p>Two additional hits through 2025 bring the comparable total to 79. Seven outcomes through September 2026 bring it to 86. Both views compare with the previous 77. Two duplicate transcripts were grouped and 1,154 entries remain open.</p><p>Five of the nine additions cover Tesla. The Cybercab design, production site and production quarter are distinct but correlated. Marcus statements use secondary archive quotes. The annual 2026 figures are partial. Attention still uses 2025 pageviews.</p><button class=pill onclick="stage.value='7';topic.value='';period.value='2015';draw();historyView('',true)">See all new reviews</button></div><div class=line><b>Earlier 7,811 records · 9 of 150 had a testable component</b><p>In a random sample of 150, eight factual claims and one forecast had a plausible test. Estimated share 6% (95% Wilson interval 3.2–11.0%). One reviewer assessed excerpts in isolation. Context could change the result. Testability does not establish truth.</p></div><h3>All review rounds</h3><p> A reviewer still needs to check what the speaker meant, the deadline and the outcome. These counts cover the full batch regardless of dashboard filters.</p>` +
      ["original", "expanded"]
        .map((key, i) => {
          const r = audit[key];
          return `<div class=line><b>${i ? "Additional sources" : "Original queue"} · ${num(r.total)} candidates</b><p>${num(r.compared)} matched an evidence passage for automated comparison. ${r.similar} had a close textual neighbor. These groups can overlap.</p><b>${r.verdicts.Hit} hits · ${r.verdicts.Miss || 0} misses · ${r.verdicts.Excluded} exclusions</b><small>${r.decisions.pilot_overlap} pilot overlaps · ${r.decisions.repeat || 0} additional repeats · ${r.decisions.fact_only} separate fact checks</small></div>`;
        })
        .join("") +
      `<p>Models can mistake different dates or products for contradictions. Their labels never count as verdicts. The sample is selective and no second editorial review has taken place. Changes are in percentage points (pp).</p><button class=pill onclick="stage.value='7';topic.value='';period.value='2015';draw();historyView('',true)">Review latest decisions</button>`,
  );
}
function coverageView() {
  show(
    "<label>ALTMAN &amp; MARCUS · " +
      monitor.date +
      "</label><h2>Source coverage</h2><div class=line><b>" +
      monitor.sources +
      " pages and feeds with matching text</b><p>Sam Altman · " +
      monitor.counts.A +
      " leads &nbsp; / &nbsp; Gary Marcus · " +
      monitor.counts.G +
      " leads</p><p>We scan dated extracts from 2022 onward in the Altman blog, Rev, Singju Post and PunditClaims. We also try the Marcus newsletter. Exact text matches are suppressed. These cumulative leads include past events, tentative statements and possible repeats.</p><details><summary>Unavailable or unmatched sources (" +
      monitor.failed.length +
      ")</summary>" +
      links(monitor.failed) +
      "</details><button class=pill onclick=\"goPage('forecasts/latest')\">Review latest intake →</button></div><details><summary>Browse unverified leads · " +
      leads.length +
      "</summary><p>Dates are publication dates. Speaker labels are provisional. A lead can contain a quotation or a past event.</p>" +
      leads
        .map(
          (r) =>
            "<details><summary>" +
            regEsc(r.date) +
            " · " +
            (r.person === "A" ? "Altman" : "Marcus") +
            " · " +
            regEsc(r.excerpt.slice(0, 90)) +
            (r.excerpt.length > 90 ? "…" : "") +
            "</summary><blockquote>" +
            regEsc(r.excerpt) +
            "</blockquote><small>" +
            regEsc(r.position) +
            (latestIds.includes(r.uid) ? " · In latest intake" : "") +
            "</small>" +
            (r.url.startsWith("https://") ? links([r.url]) : "") +
            "</details>",
        )
        .join("") +
      "</details><h3>Earlier screening · 2022 – 2025</h3><p>Screened " +
      coverage.run.slice(0, 10) +
      ". The counts below describe the sources processed here only. A flag is a lead, not a verified claim. Only individually reviewed outcomes enter the ranking.</p>" +
      ids
        .map((k) => {
          let reports = coverage.reports.filter((r) => r.person === k),
            [f, a] = coverage.counts[k],
            sum = (t) => reports.reduce((n, r) => n + r[t], 0);
          return (
            "<details><summary>" +
            names(k) +
            " · " +
            num(f + a) +
            " leads<small>" +
            num(sum("units")) +
            " units screened · " +
            num(f) +
            " forecast signals · " +
            num(a) +
            " other possible facts</small></summary><p>" +
            (k === "G"
              ? "Pundit Claims excerpts from both checked and uncheckable lists. This secondary archive has its own selection bias. Verify against the original."
              : "Transcripts use speaker labels. " +
                sum("ambiguous_speakers") +
                " unlabeled interview segments skipped. " +
                (k === "A"
                  ? "The blog feed is a rolling window."
                  : "Includes all 16 Tesla earnings calls held in 2022–25. Multiple transcripts can describe the same call.")) +
            "</p>" +
            reports
              .map(
                (r) =>
                  "<small>" +
                  r.source +
                  " · " +
                  r.units +
                  " in scope · " +
                  r.flags +
                  ' flagged before deduplication</small><a target="_blank" rel="noopener" href="' +
                  r.url +
                  '">' +
                  r.url +
                  "</a>",
              )
              .join("") +
            "</details>"
          );
        })
        .join("") +
      '<p>Keyword rules catch possible predictions and factual statements, including false positives. Exact repeats are grouped per speaker. Reviewers must check meaning, context, attribution and repeated claims before judging outcomes. Source coverage differs sharply by person.</p><button class=pill onclick="submitView()">Suggest a missing statement</button>',
  );
}
