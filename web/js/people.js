function planned(name) {
  show(
    `<label>PLANNED SPACE</label><h2>${name}</h2><p>${name === "Politics" ? "Election outcomes, policy commitments and legislative votes." : "Earnings guidance, product launches and market forecasts."}</p><p>No forecasts have been scored in this space yet. The current rankings cover AI only.</p><button class=pill onclick="panel.close();goPage('rankings')">Explore AI rankings →</button>`,
  );
}
for (const [id, name] of Object.entries(speakers)) {
  const rows = claims.filter((r) => r.id === id);
  const button = document.createElement("button");
  const results = rows.filter((r) => ["Hit", "Miss"].includes(r.result));
  const facts = rows.filter((r) => r.kind === "Fact").length;
  button.innerHTML =
    "<span>↗</span>" +
    name +
    "<small>" +
    results.length +
    " scored · " +
    facts +
    " facts · " +
    (rows.length - results.length - facts) +
    " other</small>";
  button.onclick = () =>
    show(
      "<label>AI STATEMENTS · EXPANSION SAMPLE</label><h2>" +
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
