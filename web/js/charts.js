const svg = (s) => '<svg viewBox="0 0 460 219" role="img">' + s + "</svg>",
  txt = (x, y, s, a = "middle", c = "#586b86") =>
    `<text x="${x}" y="${y}" text-anchor="${a}" fill="${c}" font-size="11">${s}</text>`,
  line = (x, y, u, v, d = "") =>
    `<path d="M${x} ${y} L${u} ${v}" stroke="#d7e1ef" stroke-dasharray="${d}"/>`,
  Y = (n) => 181 - 1.6 * n;
function drawCharts(b) {
  let end = +stage.value >= 7 && +period.value !== 2025 ? 2026 : 2025,
    start = Math.min(2023, ...b.map((d) => d.year)),
    X = (y) => 48 + (382 * (y - start)) / (end - start),
    s = "",
    q =
      '<path fill="#f1faf7" d="M45 21H445V101H45Z"/><path fill="#f7f8fc" d="M45 101H445V181H45Z"/>';
  for (let n = 0; n <= 100; n += 25) {
    s += txt(38, Y(n) + 4, n + "%", "end") + line(45, Y(n), 440, Y(n));
    if (n % 50 === 0)
      q += txt(38, Y(n) + 4, n + "%", "end") + line(45, Y(n), 445, Y(n), "4 3");
  }
  for (let y = start; y <= end; y++)
    if ((y - start) % (start < 2020 ? 2 : 1) === 0 || y === end)
      s += txt(X(y), 204, y);
  let log = (v) => 45 + 100 * (Math.log10(v) - 4);
  for (let i = 4; i <= 8; i++)
    q += txt(log(10 ** i), 204, ["10k", "100k", "1m", "10m", "100m"][i - 4]);
  q += line(245, 21, 245, 181, "4 3");
  for (let k of rankIds()) {
    let arr = by(k);
    if (!arr.length) continue;
    let dots = "",
      path = "";
    for (let y = start; y <= end; y++) {
      let sub = arr.filter((d) => d.year <= y);
      if (!sub.length) continue;
      let x = X(y),
        z = Y(rate(sub));
      path += path ? " H" + x + " V" + z : "M" + x + " " + z;
      if (sub.some((d) => d.year === y))
        dots += `<circle cx="${x}" cy="${z}" r="4" fill="${colors[k]}" stroke="white"><title>${names(k)} · ${y} · ${hits(sub)}/${sub.length}</title></circle>`;
    }
    s +=
      '<path d="' +
      path +
      '" stroke="' +
      colors[k] +
      '" fill="none" stroke-width="2.5"/>' +
      dots;
    if (total(k) === null) continue;
    let x = log(total(k)),
      y = Y(rate(arr));
    q += `<g onclick="historyView('${k}')" style="cursor:pointer"><circle cx="${x}" cy="${y}" r="7" stroke="white" fill="${colors[k]}"><title>${names(k)} · ${num(total(k))} views · ${pct(rate(arr))}</title></circle>${txt(x + (k === "G" ? 11 : -11), y + 4, names(k).split(" ")[1], k === "G" ? "start" : "end", colors[k])}</g>`;
  }
  trend.innerHTML = b.length
    ? svg(s)
    : "No scored forecasts for these filters.";
  quad.innerHTML = b.length ? svg(q) : "No scored forecasts for these filters.";
  keyline.innerHTML = rankIds()
    .filter((k) => by(k).length)
    .map((k) => `<button onclick="historyView('${k}')">${tag(k)}</button>`)
    .join("");
}
function attention() {
  show(
    "<label>ATTENTION · 2025</label><h2>English Wikipedia pageviews</h2><p>User traffic across all access methods. These are page loads, including repeat visits, across every topic. The chart splits at 1 million views and 50% accuracy for orientation only.</p>" +
      ids
        .map(
          (k) =>
            "<h3>" +
            names(k) +
            " · " +
            num(total(k)) +
            "</h3>" +
            views[k].monthly
              .map(
                (n, i) =>
                  '<div style="display:grid;grid-template-columns:40px 1fr 85px;align-items:center;font-size:12px"><span>' +
                  new Date(2025, i, 1).toLocaleString("en", {
                    month: "short",
                  }) +
                  '</span><span style="height:7px;background:' +
                  colors[k] +
                  ";width:" +
                  (100 * n) / Math.max(...views[k].monthly) +
                  '%"></span><span style="text-align:right">' +
                  num(n) +
                  "</span></div>",
              )
              .join("") +
            links([views[k].url]) +
            "<p>Monthly bars scaled to this person’s peak.</p>",
        )
        .join(""),
  );
}
