const {
  research,
  claims,
  speakers,
  data,
  views,
  coverage,
  audit,
  watch,
  screening,
  monitor,
  latestIds,
  leads,
  verifiability,
  selection,
  timing,
  aiReview,
  recheck,
  testCases,
} = JSON.parse(document.getElementById("snapshot").textContent);
const ids = ["G", "A", "M"],
  colors = {
    G: "#087e71",
    A: "#2861d9",
    M: "#8950bd",
    Y: "#b35409",
    D: "#bd375e",
  },
  names = (k) => speakers[k] || views[k].name,
  num = (n) => n.toLocaleString("en-US"),
  pct = (n) => (isFinite(n) ? Number(n.toFixed(1)) + "%" : "—"),
  total = (k) => views[k]?.monthly.reduce((a, b) => a + b) ?? null,
  hits = (a) => a.filter((d) => d.result === "Hit").length,
  rate = (a) => (100 * hits(a)) / a.length,
  scored = (a) => a.filter((d) => ["Hit", "Miss"].includes(d.result)),
  scope = (d) =>
    d.year >= +period.value &&
    (+period.value !== 2025 || d.year === 2025) &&
    (!topic.value || d.category === topic.value);

// Chronological order determines which records are visible in each snapshot.
const batches = [
  "Pilot",
  "Original queue",
  "New sources",
  "Evidence review",
  "Forecast review",
  "Source checks",
  "External review",
  "Q3 2026",
  "Targeted review",
  "Original source review",
  "AI expansion",
];
const latestStage = batches.length - 1;

function chosen() {
  return data.filter((record) => {
    const index = batches.indexOf(record.batch);
    return index >= 0 && index <= Number(stage.value) && scope(record);
  });
}

function comparisonRecords(records, stageIndex) {
  // The early rounds use the pilot as reference. External review and Q3
  // were reported together against the pre-external-review cohort.
  const baseline = stageIndex <= 2 ? 0 : stageIndex === 7 ? 5 : stageIndex - 1;
  return records.filter((record) => batches.indexOf(record.batch) <= baseline);
}
const by = (k) => scored(chosen()).filter((d) => d.id === k);
const tag = (k) => '<i style="background:' + colors[k] + '"></i>' + names(k);
function rankIds() {
  const visible = new Set(
    data
      .filter((d) => batches.indexOf(d.batch) <= Number(stage.value))
      .map((d) => d.id),
  );
  return [...ids, ...Object.keys(speakers).filter((k) => visible.has(k))];
}
