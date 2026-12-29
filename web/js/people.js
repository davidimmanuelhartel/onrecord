const claimsBySpeaker = new Map();
for (const row of claims) {
  if (!claimsBySpeaker.has(row.id)) claimsBySpeaker.set(row.id, []);
  claimsBySpeaker.get(row.id).push(row);
}
document.getElementById("trackerCount").textContent =
  `${claimsBySpeaker.size} speakers · ${claims.length} reviews`;
for (const [id, rows] of claimsBySpeaker) {
  const name = speakers[id];
  const button = document.createElement("button");
  const results = rows.filter((r) => ["Hit", "Miss"].includes(r.result));
  const facts = rows.filter((r) => r.kind === "Fact").length;
  const other = rows.length - results.length - facts;
  const summary = [
    results.length && results.length + " scored",
    facts && facts + (facts === 1 ? " fact" : " facts"),
    other && other + " other",
  ]
    .filter(Boolean)
    .join(" · ");
  button.innerHTML = `<span aria-hidden="true"><svg width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M2 10 10 2M3 2h7v7"/></svg></span>${name}<small>${summary}</small>`;
  button.onclick = () =>
    show(
      "<label>AI STATEMENTS</label><h2>" +
        name +
        "</h2>" +
        rows
          .map(
            (r) =>
              `<article class=line><small>${r.made} · ${r.kind} · <b>${r.result}</b></small><h3>${r.forecast}</h3><blockquote>“${r.locator}”</blockquote><p>${r.assessment}</p><small>Statement</small>${links(r.sources)}${r.evidence.length ? "<small>Evidence</small>" + links(r.evidence) : ""}</article>`,
          )
          .join(""),
    );
  document.getElementById("people16").append(button);
}
const newSpeakers = [
  ...new Set(
    watch.filter((r) => latestIds.includes(r.uid)).map((r) => r.speaker),
  ),
];
for (const name of newSpeakers) {
  const el = document.createElement("button");
  el.className = "pill";
  el.textContent = name + " →";
  el.onclick = () =>
    goPage("forecasts/" + name.toLowerCase().replaceAll(" ", "-"));
  document.getElementById("newPeople").append(el);
}
