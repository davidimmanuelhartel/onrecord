let renderingPage = false;
function show(s) {
  if (renderingPage) {
    reader.innerHTML = '<section class="pad">' + s + "</section>";
    return;
  }
  content.innerHTML = s;
  if (!panel.open) panel.showModal();
  panel.scrollTop = 0;
}
function links(a) {
  return a
    .map(
      (u) =>
        '<a target="_blank" rel="noopener" href="' +
        u +
        '">' +
        new URL(u).hostname.replace(/^www\./, "") +
        " ↗</a>",
    )
    .join(" ");
}
