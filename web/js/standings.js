// Shareable filters use #statements/<minimum>/<type>.
function showStandings(root, records, clean, item) {
  const [, rawMinimum, type] = location.hash.split("/");
  const kinds = ["", "Forecast", "Fact"];
  const slugs = ["", "forecasts", "facts"];
  let selected = Math.max(0, slugs.indexOf(type));
  let limit =
    Number.isSafeInteger(+rawMinimum) && +rawMinimum > 0 ? +rawMinimum : 1;
  records.classList.add("standings");
  root.querySelector(".filters").insertAdjacentHTML(
    "beforeend",
    `<div class="minimum"><label for="minChecks">Min. checks</label>
    <input id="minChecks" type="number" min="1" step="1" inputmode="numeric" value="${limit}">
    <button class="pill" id="sample30">30+</button>
    <button class="pill" id="showAll">Reset</button></div>`,
  );
  const minimum = root.querySelector("#minChecks");
  const render = (i) => {
    root
      .querySelectorAll("[data-index]")
      .forEach((el, j) => el.setAttribute("aria-pressed", j === i));
    selected = i;

    root.querySelector("#sample30").setAttribute("aria-pressed", limit === 30);
    const groups = new Map();
    for (const row of research.ai) {
      const [name, , kind, , result] = row;
      if (i && kind !== kinds[i]) continue;
      if (!groups.has(name))
        groups.set(name, { name, rows: [], ok: 0, facts: 0 });
      const group = groups.get(name);
      group.rows.push(row);
      if (kind === "Fact") group.facts++;
      if (result === "Hit" || result === "Supported") group.ok++;
    }
    const list = [...groups.values()]
      .filter((g) => g.rows.length >= limit)
      .map((g) => ({ ...g, n: g.rows.length, rate: g.ok / g.rows.length }))
      .sort(
        (a, b) => b.rate - a.rate || b.n - a.n || a.name.localeCompare(b.name),
      );
    const note =
      num(list.reduce((sum, g) => sum + g.n, 0)) +
      " checks · " +
      list.length +
      (list.length === 1 ? " person" : " people");
    let html = list.length
      ? `<div class="rankColumns" aria-hidden="true"><span>#</span><span>Person</span><span>Correct / checked</span><span>Accuracy</span></div>`
      : "<p>No matches. Lower the minimum or reset the filters.</p>";
    let rank = 0;
    list.forEach(({ name, n, ok, facts, rate }, index) => {
      if (!index || rate !== list[index - 1].rate) rank = index + 1;
      const breakdown = [
        n - facts && n - facts + (n - facts === 1 ? " forecast" : " forecasts"),
        facts && facts + (facts === 1 ? " fact" : " facts"),
      ]
        .filter(Boolean)
        .join(" · ");
      html += `<details><summary class="rankColumns">
           <span class="rankNumber">${rank}</span>
           <span>${clean(name)}<small>${breakdown}</small></span>
           <span class="fraction">${ok} / ${n}</span>
           <strong>${pct(100 * rate)}</strong>
        </summary></details>`;
    });
    // Only build the evidence list when the person is opened.
    records.innerHTML = html;
    records.querySelectorAll("details").forEach((el, index) => {
      el.addEventListener("toggle", () => {
        if (!el.open || el.querySelector("article")) return;
        const { name, rows } = list[index];
        const pilot =
          i === 2 ? [] : scored(data).filter((r) => r.name === name);
        if (pilot.length)
          el.insertAdjacentHTML(
            "beforeend",
            `<article>Pilot forecasts ${hits(pilot)}/${pilot.length} (${pct(rate(pilot))})</article>`,
          );
        el.insertAdjacentHTML(
          "beforeend",
          rows
            .map(([, date, type, text, status, quote, ...urls]) =>
              item(
                text + (quote ? " • " + quote : ""),
                [date, type, status].join(" · "),
                urls,
              ),
            )
            .join(""),
        );
      });
    });

    root.querySelector("#guide").textContent = note;
  };
  function update(i) {
    const suffix = i ? `/${limit}/${slugs[i]}` : limit > 1 ? `/${limit}` : "";
    history.replaceState(null, "", "#statements" + suffix);
    render(i);
  }
  root
    .querySelectorAll("[data-index]")
    .forEach((el, i) => (el.onclick = () => update(i)));
  const setMinimum = (value) => {
    limit = Math.max(1, Math.ceil(value || 1));
    update(selected);
  };
  minimum.oninput = () => setMinimum(minimum.valueAsNumber);
  minimum.onblur = () => {
    minimum.value = limit;
  };
  root.querySelector("#sample30").onclick = () => {
    minimum.value = 30;
    setMinimum(30);
  };
  root.querySelector("#showAll").onclick = () => {
    minimum.value = 1;
    selected = 0;
    setMinimum(1);
  };

  render(selected);
}
