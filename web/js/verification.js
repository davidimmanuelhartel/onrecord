function showVerification() {
  const mode = document.getElementById("vgroup").value;
  if (mode === "second") {
    document.getElementById("vdefinition").textContent =
      "518 likely forecasts in 1,212 excerpts. Eleven have a proposed test, including seven newly identified cases. Six have since been scored. The verifiability figures below preserve the pre-review sample.";
    document.getElementById("vresults").innerHTML =
      '<div class="pair">' +
      recheck
        .slice()
        .sort((a, b) => b.rate - a.rate)
        .map(
          (r) =>
            `<article><b>${r.speaker}</b><strong>${r.rate}%</strong>${r.num} of ${r.den} forecasts<div class="track"><i style="width:${r.rate}%;background:#087e71"></i></div><small>First review · ${r.previous}%</small><div class="track"><i class="chosen" style="width:${r.previous}%"></i></div><b>${r.change} pp</b> since first review<small>Second pass · ${r.testable} of ${r.additional_forecasts} testable<br>${r.unclear} unclear excerpts excluded</small><button onclick="reviewCases('${r.speaker}')">Inspect decisions →</button></article>`,
        )
        .join("") +
      "</div><p>Rates combine existing decisions with proposed tests. The review set sits outside the original curated sample. It replaces the first screening of those same excerpts. Changes use unrounded rates.</p>";
    return;
  }
  if (["expanded", "matched", "signal"].includes(mode)) {
    const a = aiReview.filter((r) => r.method === mode);
    document.getElementById("vdefinition").textContent =
      mode === "signal"
        ? "Unadjusted model comparison. Same event and time signals on original excerpts in both groups. These signals can include vague claims and past dates."
        : mode === "expanded"
          ? "Estimated share of testable forecasts after screening 4,555 additional excerpts. Existing reviews keep their recorded decisions."
          : "Wording alone, using linked excerpts from both groups. Omits 56 pilot records without matching text. Small denominators make this comparison sensitive to individual decisions.";
    document.getElementById("vresults").innerHTML =
      '<div class="pair">' +
      a
        .map(
          (r) =>
            `<article><b>${r.speaker}</b><strong>${r.total_pct}%</strong>${r.total_testable} of ${r.total_forecasts} forecasts<div class="track"><i style="width:${r.total_pct}%;background:#087e71"></i></div><small>Selected · ${r.selected_pct}% (${r.selected_testable}/${r.selected_forecasts})</small><div class="track"><i class="chosen" style="width:${r.selected_pct}%"></i></div><small>Additional · ${r.added_testable}/${r.added_forecasts} ${mode === "signal" ? "flagged" : "potentially testable"}</small><b>${r.difference_pp} pp</b> selection gap</article>`,
        )
        .join("") +
      "</div><p>Selection gap = selected rate minus expanded rate. Model errors, missing context and repeated claims can affect the estimate. No new outcomes were scored.</p>";
    return;
  }
  if (["Captured", "Cue"].includes(mode)) {
    const a = selection
      .filter((r) => r.group === mode)
      .sort((a, b) => a.speaker.localeCompare(b.speaker));
    const count = a.reduce((n, r) => n + r.total, 0);
    document.getElementById("vdefinition").textContent =
      num(count) +
      " records · Share with a documented outcome or scheduled test. " +
      (mode === "Cue"
        ? "Unselected excerpts must also contain a prediction cue. "
        : "") +
      "Unknown cases include false positives. This measures review coverage, not how often a speaker makes testable predictions.";
    document.getElementById("vresults").innerHTML =
      '<div class="pair">' +
      a
        .map(
          (r) =>
            `<article><b>${r.speaker}</b><strong>${r.percent.toFixed(2)}%</strong>${r.checkable} of ${num(r.total)} documented<div class="track"><i style="width:${r.percent}%;background:#087e71"></i></div><small>Curated · ${r.selected_rate.toFixed(1)}% of ${r.selected}</small><div class="track"><i class="chosen" style="width:${r.selected_rate}%"></i></div><small>${num(r.unknown)} unclassified · ${r.excluded_or_pending} excluded or awaiting criteria</small></article>`,
        )
        .join("") +
      "</div><h3>Does selection favor explicit time frames?</h3><p>Same wording test across the full pool and its curated subset. Dates can refer to past events. A time frame alone cannot establish verifiability.</p>" +
      timing
        .map(
          (t) =>
            `<p><b>${t.speaker}</b> · ${t.all_rate}% overall (${t.all_marked}/${num(t.all_n)}) → ${t.selected_rate}% curated (${t.selected_marked}/${t.selected_n}) · ${t.gap >= 0 ? "+" : ""}${t.gap} pp</p>`,
        )
        .join("");
    return;
  }
  const rows = verifiability
    .filter((r) => r.group === mode)
    .sort((a, b) => b.percent - a.percent);
  document.getElementById("vdefinition").textContent = {
    Combined:
      "Share with a recorded outcome or a defined test for future review.",
    Historical:
      "Share of historical forecasts judged a hit or miss. The total includes excluded cases.",
    Open: "Share of open forecasts with a scheduled test. The total includes forecasts awaiting criteria.",
  }[mode];
  const valid = rows.filter((r) => r.total);
  const gap =
    valid.length > 1
      ? (
          100 *
          (valid[0].checkable / valid[0].total -
            valid.at(-1).checkable / valid.at(-1).total)
        ).toFixed(1)
      : null;
  document.getElementById("vresults").innerHTML =
    rows
      .map(
        (r) =>
          `<div class=vrow><b>${r.speaker}</b><div><i style="width:${r.percent || 0}%;background:${colors[ids.find((k) => names(k) === r.speaker)]}"></i></div><span>${r.checkable} / ${r.total}</span><strong>${r.total ? r.percent.toFixed(1) + "%" : "—"}</strong></div>`,
      )
      .join("") +
    (gap
      ? "<p>Highest to lowest · <b>" + gap + " percentage points</b></p>"
      : "");
}
