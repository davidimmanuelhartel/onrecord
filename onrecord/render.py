"""Bundle the static page. Only the resulting HTML belongs on the host."""

import json

from .files import OUTPUT, SITE, WEB

# Classic scripts share the page's global scope. Navigation starts the app last.
SCRIPTS = (
    "model",
    "dialogs",
    "people",
    "verification",
    "history",
    "charts",
    "rankings",
    "reviews",
    "submission",
    "methodology",
    "registry",
    "standings",
    "research",
    "navigation",
)


def read(path):
    return (WEB / path).read_text(encoding="utf-8")


def bundle(db):
    styles = "\n".join(read(name + ".css") for name in ("dashboard", "register"))
    scripts = "\n;\n".join(read(f"js/{name}.js") for name in SCRIPTS)
    payload = json.dumps(db, ensure_ascii=False).replace("<", "\\u003c")
    page = read("index.html").replace("<!-- REGISTER -->", read("register.html"))
    notes = read("methodology.html").replace("__FORECAST_COUNT__", str(len(db["data"])))
    page = page.replace("<!-- METHODOLOGY -->", notes)
    page = page.replace("<!-- STYLES -->", f"<style>{styles}</style>")
    page = page.replace(
        "<!-- SCRIPTS -->",
        f'<script type="application/json" id="snapshot">{payload}</script>\n<script>{scripts}</script>',
    )
    return page


def render(db):
    # Keep unpublished records out of the downloadable production snapshot.
    public = {**db, "research": {"ai": db["research"]["ai"]}}
    SITE.mkdir(exist_ok=True)
    (SITE / "index.html").write_text(bundle(public), encoding="utf-8")
    (OUTPUT / "preview.html").write_text(bundle(db), encoding="utf-8")
