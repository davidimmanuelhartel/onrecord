const rateOf = rate;
let sort = "rate",
  dir = -1;
function order(k) {
  dir = k === sort ? -dir : -1;
  sort = k;
  draw();
}
function draw() {
  let a = chosen(),
    b = scored(a),
    rows = rankIds().map((k) => ({
      k,
      n: by(k).length,
      hit: hits(by(k)),
      rate: rate(by(k)),
      views: total(k),
    }));
  rows.forEach(
    (r) =>
      (r.rank = r.n ? 1 + rows.filter((s) => s.rate > r.rate).length : "—"),
  );
  document.getElementById("periodHeading").textContent =
    +period.value === 2025
      ? "2025"
      : +stage.value >= batches.indexOf("Q3 2026")
        ? "Through Sep 2026"
        : "Forecast accuracy";
  const initial = comparisonRecords(b, Number(stage.value));
  shift.textContent = initial.length + " → " + b.length + " resolved forecasts";
  count.textContent =
    b.length + " scored · " + (a.length - b.length) + " excluded";
  count.textContent +=
    +stage.value === latestStage
      ? ""
      : " · " + stage.selectedOptions[0].textContent.split(" · ")[0];
  board.innerHTML =
    "<thead><tr><th>Rank</th><th>Person</th><th class=mid>" +
    (+stage.value >= 3 ? "Previous" : "Pilot") +
    "</th>" +
    ["rate", "hit", "views"]
      .map(
        (k, i) =>
          `<th class="${i >= 2 ? "mid" : ""}"><button onclick="order('${k}')">${["Hit rate", "Hits / total", "2025 views"][i]}${sort === k ? (dir < 0 ? " ↓" : " ↑") : " ↕"}</button></th>`,
      )
      .join("") +
    "<th class=optional>Top type</th><th></th></tr></thead><tbody>" +
    rows
      .sort(
        (r, s) =>
          !r.n - !s.n ||
          (r[sort] === null) - (s[sort] === null) ||
          dir * (r[sort] - s[sort]),
      )
      .map(({ k, n, hit, rate, views, rank }) => {
        let types = {};
        by(k).forEach(
          (d) => (types[d.category] = (types[d.category] || 0) + 1),
        );
        let top = Object.keys(types).sort((a, b) => types[b] - types[a])[0];
        let prev = initial.filter((d) => d.id === k),
          delta = rate - rateOf(prev),
          diff =
            isFinite(delta) && Number(delta.toFixed(1)) !== 0
              ? (delta > 0 ? "+" : "") + Number(delta.toFixed(1)) + " pp"
              : "";
        return `<tr onclick="historyView('${k}')"><td>${rank}</td><td><button class=person><span class=avatar style="--c:${colors[k]}">${names(
          k,
        )
          .split(" ")
          .map((s) => s[0])
          .join(
            "",
          )}</span><span>${names(k)}</span></button></td><td class=mid>${pct(rateOf(prev))}${diff ? `<small>${diff}</small>` : ""}</td><td class=score>${pct(rate)}<div class=bar><div style="background:${colors[k]};width:${rate || 0}%"></div></div></td><td>${hit} / ${n}</td><td class=mid>${views === null ? "—" : num(views)}</td><td class=optional>${top ? top + " · " + types[top] : "—"}</td><td>›</td></tr>`;
      })
      .join("") +
    "</tbody>";
  drawCharts(b);
}
