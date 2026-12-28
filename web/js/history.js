function profileStats(k, a) {
  if (!a.length) return "";
  let n = a.length,
    p = hits(a) / n,
    z = 1.96,
    c = 1 + (z * z) / n,
    m = (p + (z * z) / (2 * n)) / c,
    r = (z * Math.sqrt((p * (1 - p)) / n + (z * z) / (4 * n * n))) / c;
  let yr = [...new Set(a.map((d) => d.year))].sort(),
    rates = yr.map((y) => rate(a.filter((d) => d.year === y)));
  let pool = ids.filter((i) => by(i).length),
    rank = (f) => pool.filter((i) => f(i) > f(k)).length,
    gap = rank((i) => rate(by(i))) - rank(total);
  return (
    "<div class=line><p>95% Wilson interval for hit rate · " +
    pct(100 * (m - r)) +
    " – " +
    pct(100 * (m + r)) +
    "<br>Attention gap · " +
    (total(k) === null || pool.length < 2
      ? "—"
      : (gap > 0 ? "+" : "") + gap + " rank positions") +
    "<br>Annual hit-rate range · " +
    (yr.length < 2
      ? "One year only"
      : pct(Math.min(...rates)) + " – " + pct(Math.max(...rates))) +
    "</p><small>" +
    yr
      .map((y, i) => {
        let b = a.filter((d) => d.year === y);
        return y + " · " + hits(b) + "/" + b.length;
      })
      .join(" &nbsp; | &nbsp; ") +
    "</small></div>"
  );
}
function historyView(k = "", onlyNew = false) {
  if (
    !renderingPage &&
    !onlyNew &&
    (!k || location.hash.startsWith("#history"))
  )
    return goPage("history" + (k ? "/" + k : ""));
  let a = chosen().filter(
      (d) =>
        (!k || d.id === k) &&
        (!onlyNew || ["External review", "Q3 2026"].includes(d.batch)),
    ),
    b = scored(a);
  show(
    "<label>FORECAST HISTORY</label><h2>" +
      (k ? names(k) : onlyNew ? "New reviews" : "All forecasters") +
      "</h2><div class=line>" +
      hits(b) +
      " hits · " +
      (b.length - hits(b)) +
      " misses · " +
      (a.length - b.length) +
      " excluded &nbsp; <b>" +
      pct(rate(b)) +
      "</b><small>" +
      period.selectedOptions[0].text +
      " · " +
      topic.selectedOptions[0].text +
      "</small></div>" +
      (k ? profileStats(k, b) : "") +
      '<div class=flex><input type=search placeholder="Search forecasts" aria-label="Search forecasts" id=forecastSearch><select id=statusFilter aria-label="Result"><option value="">All results</option><option>Hit</option><option>Miss</option><option>Excluded</option></select><select id=compare aria-label="Compare"><option value="">Compare with…</option>' +
      rankIds()
        .filter((i) => i !== k)
        .map((i) => '<option value="' + i + '">' + names(i) + "</option>")
        .join("") +
      "</select></div><div id=versus></div><div id=ledger></div>",
  );
  function refresh() {
    let subset = a.filter(
      (d) =>
        (!statusFilter.value || d.result === statusFilter.value) &&
        [d.name, d.forecast, d.category, d.made, d.year]
          .join(" ")
          .toLowerCase()
          .includes(forecastSearch.value.toLowerCase()),
    );
    ledger.innerHTML =
      subset
        .sort((r, s) => s.made.localeCompare(r.made))
        .map(
          (d) =>
            `<details><summary><span class="${d.result}">${d.result}</span> · ${d.forecast}<small>${d.name} · Made ${d.made} · Outcome year ${d.year} · ${d.category} · ${d.batch}</small></summary><p>${d.assessment}</p><small>Forecast · paraphrase ${d.locator ? " · " + d.locator : ""}</small>${links(d.sources)}<small>Outcome evidence</small>${links(d.evidence)}</details>`,
        )
        .join("") || "No matching forecasts.";
  }
  forecastSearch.oninput = statusFilter.onchange = refresh;
  refresh();
  compare.onchange = () => {
    let j = compare.value;
    versus.innerHTML = j
      ? "<div class=line>" +
        names(j) +
        " · " +
        pct(rate(by(j))) +
        " (" +
        hits(by(j)) +
        "/" +
        by(j).length +
        ")<p>Same dashboard filters. Topic mix can differ.</p><button class=pill onclick=\"historyView('" +
        j +
        "')\">View profile</button></div>"
      : "";
  };
}
