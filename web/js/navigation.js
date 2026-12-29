showVerification();
draw();
const tabs = [...document.querySelectorAll("nav button[data-page]")];
function goPage(k) {
  if (location.hash === "#" + k) routeReg();
  else location.hash = k;
}
for (const t of tabs) t.onclick = () => goPage(t.dataset.page);
function routeReg() {
  const [key, part] = location.hash.slice(1).split("/");
  const active = tabs.find((t) => t.dataset.page === key) || tabs[0],
    page = active.dataset.page;
  panel.close();
  content.replaceChildren();
  reader.replaceChildren();
  for (const t of tabs) {
    t.classList.toggle("on", t === active);
    if (t === active) t.setAttribute("aria-current", "page");
    else t.removeAttribute("aria-current");
  }
  document.title = active.textContent + " | On Record";
  rankingsPage.hidden = page !== "pilot";
  registry.hidden = page !== "forecasts";
  reader.hidden = !rankingsPage.hidden || !registry.hidden;
  if (openResearch(key, page)) return;
  if (!registry.hidden) {
    const person = watch.find(
      (r) =>
        latestIds.includes(r.uid) &&
        r.speaker.toLowerCase().replaceAll(" ", "-") === part,
    );
    setView(person ? 4 : part === "latest" ? 3 : 0);
    if (person) {
      regPerson.value = person.speaker;
      renderReg();
      registerList.querySelector("details").open = true;
    }
  }
  if (!reader.hidden) {
    renderingPage = true;
    try {
      ({
        history: () => historyView(rankIds().includes(part) ? part : ""),
        methodology: method,
        coverage: coverageView,
        submit: submitView,
      })[page]();
    } finally {
      renderingPage = false;
    }
  }
  scrollTo(0, 0);
}
window.addEventListener("hashchange", routeReg);
routeReg();
