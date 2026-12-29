const spaces = [...document.querySelectorAll("[data-space]")];
for (const button of spaces) {
  const key = button.dataset.space;
  if (!Object.hasOwn(research, key)) continue;
  button.disabled = false;
  button.querySelector("em").remove();
  button.onclick = () => goPage(key);
}

function openResearch(key) {
  const root = document.getElementById("explorer"),
    outside = spaces.some((el) => !el.disabled && el.dataset.space === key);
  document
    .querySelectorAll(".space")
    .forEach((el, i) =>
      el.classList.toggle(
        "active",
        outside ? el.dataset.space === key : i === 0,
      ),
    );
  document.querySelector(".navbg").hidden = outside;
  root.hidden = !outside && key !== "statements";
  root.replaceChildren();
  if (root.hidden) return false;
  rankingsPage.hidden = reader.hidden = registry.hidden = true;
  const ai = key === "statements",
    politics = key === "politics";
  const title = ai
    ? "AI statement rankings"
    : politics
      ? "Political records"
      : "Business & economics";
  document.title = title + " | OnRecord";
  const clean = (x) =>
    String(x)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  const links = (urls) =>
    urls
      .filter(Boolean)
      .map((u, i) =>
        /^https?:\/\//.test(u)
          ? '<a target="_blank" rel="noopener" href="' +
            clean(u) +
            '">' +
            (i ? "Evidence " + i : "Source") +
            " ↗</a>"
          : "",
      )
      .join(" ");
  const card = (name, value, note, body, bar) =>
    "<details><summary><span>" +
    clean(name) +
    "<small>" +
    clean(note) +
    "</small></span><strong>" +
    clean(value) +
    "</strong></summary>" +
    (bar === undefined
      ? ""
      : '<div class="meter" style="width:' + bar + '%"></div>') +
    body +
    "</details>";
  const item = (text, status, urls) =>
    "<article><b>" +
    clean(status) +
    "</b><p>" +
    clean(text) +
    "</p>" +
    links(urls) +
    "</article>";
  const metrics = {
    OVGD: "Real GDP growth",
    ZUTN: "Unemployment",
    PCPH: "Consumption deflator growth",
  };
  const options = ai
    ? ["All statements", "Forecasts", "Facts"]
    : politics
      ? ["USA", "Denmark", "Germany"]
      : ["Business leaders", ...Object.values(metrics)];
  root.innerHTML =
    "<h1>" +
    title +
    '</h1><div class="filters">' +
    options
      .map(
        (v, i) =>
          '<button class="pill" data-index="' + i + '">' + v + "</button>",
      )
      .join("") +
    '</div><p id="guide"></p><div id="records"></div>';
  const render = (i) => {
    root
      .querySelectorAll("button")
      .forEach((el, j) => el.setAttribute("aria-pressed", j === i));
    let note,
      html = "";
    if (ai) {
      const all = research.ai,
        subset = all.filter((r) => !i || r[2] === ["", "Forecast", "Fact"][i]);
      const groups = [...new Set(all.map((r) => r[0]))]
        .map((name) => {
          const rows = subset.filter((r) => r[0] === name),
            n = rows.length,
            ok = rows.filter((r) => ["Hit", "Supported"].includes(r[4])).length;
          return { name, rows, n, ok, rate: n ? ok / n : -1 };
        })
        .sort(
          (a, b) =>
            b.rate - a.rate || b.n - a.n || a.name.localeCompare(b.name),
        );
      note =
        subset.length +
        " checks · " +
        groups.filter((g) => g.n).length +
        " people";
      for (const qualified of [true, false]) {
        html +=
          "<h3>" +
          (qualified ? "Ranked · 30+ checks" : "Unranked · under 30 checks") +
          "</h3>";
        const list = groups.filter((g) => g.n >= 30 === qualified);
        if (!list.length) html += "<p>No one meets this threshold yet.</p>";
        for (const { name, n, ok, rows, rate } of list) {
          const facts = rows.filter((r) => r[2] === "Fact").length;
          const pilot = scored(data).filter((r) => r.name === name);
          const comparison =
            i === 2 || !pilot.length
              ? ""
              : "Pilot forecasts " +
                hits(pilot) +
                "/" +
                pilot.length +
                " (" +
                pct((100 * hits(pilot)) / pilot.length) +
                ")";
          html += card(
            name,
            n ? pct(rate * 100) : "—",
            [
              n ? ok + " of " + n + " correct" : "No checks",
              !i &&
                n > facts &&
                n - facts + (n - facts === 1 ? " forecast" : " forecasts"),
              !i && facts && facts + (facts === 1 ? " fact" : " facts"),
            ]
              .filter(Boolean)
              .join(" · "),
            (comparison ? "<article>" + comparison + "</article>" : "") +
              (rows
                .map(([_, date, type, text, status, quote, ...urls]) =>
                  item(
                    text + (quote ? " • " + quote : ""),
                    [date, type, status].join(" · "),
                    urls,
                  ),
                )
                .join("") || "<p>No resolved statements in this view.</p>"),
            100 * Math.max(0, rate),
          );
        }
      }
    } else if (politics) {
      const rows = research.politics.filter((r) => r[0] === options[i]);
      note =
        rows.length +
        (i
          ? " selected fact checks from " +
            (i === 1 ? "TjekDet" : "CORRECTIV") +
            ". English summaries preserve the publisher’s verdicts. Selection differs by outlet, so these checks carry no personal score."
          : " campaign promises tracked by PolitiFact. Kept share includes every listed promise in the denominator. Compromises, broken promises and missing labels remain separate. Trump covers his first term.");
      const groups = [...new Set(rows.map((r) => r[1]))]
        .map((name) => {
          const matches = rows.filter((r) => r[1] === name),
            count = (v) => matches.filter((r) => r[3] === v).length;
          return {
            name,
            matches,
            count,
            share: (100 * count("Kept")) / matches.length,
          };
        })
        .sort((a, b) => b.share - a.share);
      for (const { name, matches, count, share } of groups)
        html += card(
          name,
          i ? matches.length + " checks" : pct(share) + " kept",
          i
            ? options[i]
            : ["Kept", "Compromise", "Broken", "Unrated"]
                .map((v) => count(v) + " " + v.toLowerCase())
                .join(" · "),
          matches
            .map(([, , text, result, ...urls]) => item(text, result, urls))
            .join(""),
          i ? undefined : share,
        );
    } else if (!i) {
      note =
        "Selected corporate disclosures · These checks match shareholder letters and CEO interviews to the same companies’ annual reports. They measure consistency with reported figures, not independent accuracy. Figures use the original fiscal year and the precision of the statement. Joint letters are credited to both authors.";
      for (const [country, company] of [
        ["USA", "Microsoft"],
        ["Denmark", "Novo Nordisk"],
        ["Germany", "Adidas"],
      ]) {
        const rows = research.voices.filter((r) => r[0] === country);
        html += card(
          rows[0][1],
          rows.length + " checks",
          country + " · " + company,
          rows
            .slice()
            .reverse()
            .map(([, , year, t, url, evidence]) =>
              item(
                t,
                "FY " + year + " · Consistent with report",
                url === evidence ? [url] : [url, evidence],
              ),
            )
            .join(""),
        );
      }
    } else {
      const rows = research.business.filter(
        (r) => metrics[r[1]] === options[i],
      );
      note =
        "European Commission · Mean absolute error in percentage points. Each available spring or autumn projection for the following year is compared with the autumn 2025 AMECO estimate. Years are incomplete and 2023 and 2024 each have two vintages. Lower is closer. Sources download as ZIP files.";
      for (const [code, name] of Object.entries({
        USA: "United States",
        DNK: "Denmark",
        DEU: "Germany",
      })) {
        const matches = rows
            .filter((r) => r[0] === code)
            .sort((a, b) => b[2] - a[2]),
          error =
            matches.reduce((v, r) => v + Math.abs(r[3] - r[4]), 0) /
            matches.length;
        html += card(
          name,
          error.toFixed(2) + " pp",
          matches.length + " projections · " + options[i],
          matches
            .map(([, , year, f, v, u, w, season]) =>
              item(
                "Forecast " +
                  f +
                  "% · Revised " +
                  v +
                  "% · Absolute error " +
                  Math.abs(f - v).toFixed(2) +
                  " pp",
                season + " " + (year - 1) + " → " + year,
                [u, w],
              ),
            )
            .join(""),
        );
      }
    }
    root.querySelector("#guide").textContent = note;
    root.querySelector("#records").innerHTML = html;
  };
  root
    .querySelectorAll("button")
    .forEach((el, i) => (el.onclick = () => render(i)));
  render(0);
  scrollTo(0, 0);
  return true;
}
