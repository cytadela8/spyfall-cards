"""Flask app that serves Spyfall print pages directly from generators."""

from __future__ import annotations

from html import escape
from pathlib import Path

from flask import Flask, Response, request, send_from_directory
from werkzeug.exceptions import BadRequest

from spyfall_cards.locale_snapshot import filter_locale_by_sets, load_locale_source
from spyfall_cards.manifest import CardManifest, build_card_manifest
from spyfall_cards.print_export import (
    DEFAULT_FRONT,
    build_back_faces,
    build_front_faces,
    build_print_html,
    build_reference_a5_html,
)

SET_LABELS = {
    "spyfall1": "Spyfall 1",
    "spyfall2": "Spyfall 2",
}


def create_app(
    source_path: Path = Path("data/source/spyfall_pl_PL.json"),
    repo_root: Path | None = None,
) -> Flask:
    """Create the in-memory Spyfall generator web app."""
    root = (repo_root or Path.cwd()).resolve()
    source = _resolve_path(root, source_path)
    app = Flask(__name__)

    def asset_ref(path: Path) -> str:
        relative = path if not path.is_absolute() else path.resolve().relative_to(root)
        return f"/assets/{relative.as_posix()}"

    def get_filtered_manifest() -> tuple[CardManifest, set[str]]:
        locale_source = load_locale_source(source)
        selected_sets = _parse_selected_sets(
            raw_values=request.args.getlist("set"),
            available_sets=_available_sets(locale_source.location_sets),
        )
        locale = filter_locale_by_sets(locale_source, selected_sets)
        return build_card_manifest(locale), selected_sets

    @app.get("/")
    def index() -> Response:
        locale_source = load_locale_source(source)
        available_sets = _available_sets(locale_source.location_sets)
        html = _build_index_html(available_sets)
        return Response(html, mimetype="text/html")

    @app.get("/print/fronts")
    def print_fronts() -> Response:
        manifest, _ = get_filtered_manifest()
        html = build_print_html("Spyfall fronts", build_front_faces(manifest, asset_ref))
        return Response(html, mimetype="text/html")

    @app.get("/print/backs")
    def print_backs() -> Response:
        manifest, _ = get_filtered_manifest()
        html = build_print_html("Spyfall backs", build_back_faces(manifest, root, asset_ref))
        return Response(html, mimetype="text/html")

    @app.get("/print/reference-a5")
    def print_reference() -> Response:
        manifest, _ = get_filtered_manifest()
        location_names = sorted({card.location_name for card in manifest.normal_cards})
        html = build_reference_a5_html(location_names, asset_ref(DEFAULT_FRONT))
        return Response(html, mimetype="text/html")

    @app.get("/assets/<path:asset_path>")
    def assets(asset_path: str) -> Response:
        return send_from_directory(str(root), asset_path)

    @app.get("/favicon.ico")
    def favicon() -> Response:
        return Response(status=204)

    return app


def _build_index_html(available_sets: list[str]) -> str:
    forms = "\n".join(
        _build_form(route, label, available_sets)
        for route, label in (
            ("/print/fronts", "Awersy"),
            ("/print/backs", "Rewersy"),
            ("/print/reference-a5", "Referencja A5"),
        )
    )
    quick_links = " | ".join(
        f'<a href="{route}?set=spyfall1&set=spyfall2">{label}</a>'
        for route, label in (
            ("/print/fronts", "Awersy"),
            ("/print/backs", "Rewersy"),
            ("/print/reference-a5", "Referencja A5"),
        )
    )
    return f"""<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Spyfall generator</title>
<style>
:root {{
  --paper: #f6efde;
  --paper-deep: #efe3c8;
  --ink: #2d2922;
  --gold: #b89647;
  --rust: #9c553e;
  --line: rgba(73, 56, 30, .18);
}}
* {{ box-sizing: border-box; }}
body {{
  margin: 0;
  min-height: 100vh;
  font-family: Georgia, "Times New Roman", serif;
  color: var(--ink);
  background:
    radial-gradient(circle at top, rgba(255,255,255,.24), rgba(255,255,255,0) 26%),
    linear-gradient(180deg, #ecdfc1, #ead6a7);
}}
main {{
  max-width: 980px;
  margin: 0 auto;
  padding: 32px 24px 48px;
}}
h1 {{
  margin: 0 0 8px;
  font-size: 44px;
}}
.eyebrow {{
  color: var(--gold);
  font-size: 13px;
  letter-spacing: .22em;
  text-transform: uppercase;
}}
.lede {{
  max-width: 760px;
  margin: 0 0 22px;
  line-height: 1.45;
}}
.quick-links {{
  margin: 0 0 28px;
  color: #5d513f;
}}
.quick-links a {{
  color: #5d513f;
  text-decoration-color: rgba(93, 81, 63, .35);
}}
.grid {{
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
}}
.card {{
  border: 1px solid var(--line);
  border-radius: 20px;
  background: linear-gradient(180deg, rgba(244,234,210,.93), rgba(246,239,222,.985));
  padding: 18px 18px 20px;
}}
.card h2 {{
  margin: 0 0 12px;
  font-size: 26px;
}}
.sets {{
  display: flex;
  gap: 14px;
  margin: 0 0 14px;
  flex-wrap: wrap;
}}
.check {{
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-size: 16px;
}}
button {{
  border: none;
  border-radius: 999px;
  padding: 11px 16px;
  background: linear-gradient(180deg, #b89647, #9c553e);
  color: white;
  font: inherit;
  cursor: pointer;
}}
@media (max-width: 880px) {{
  .grid {{
    grid-template-columns: 1fr;
  }}
}}
</style>
</head>
<body>
<main>
  <div class="eyebrow">Generator w pamięci</div>
  <h1>Spyfall</h1>
  <p class="lede">
    Ta strona generuje podglądy i wydruki bez zapisywania HTML na dysk. Wybierz zestawy,
    a potem otwórz odpowiednią stronę generatora.
  </p>
  <p class="quick-links">{quick_links}</p>
  <div class="grid">
    {forms}
  </div>
</main>
</body>
</html>
""".strip()


def _build_form(route: str, title: str, available_sets: list[str]) -> str:
    options = "\n".join(
        (
            f'<label class="check"><input type="checkbox" name="set" value="{escape(item)}" '
            f'checked> {escape(SET_LABELS[item])}</label>'
        )
        for item in available_sets
    )
    return f"""
<form class="card" method="get" action="{route}">
  <h2>{title}</h2>
  <div class="sets">
    {options}
  </div>
  <button type="submit">Otwórz</button>
</form>
""".strip()


def _available_sets(location_sets: dict[str, list[str]]) -> list[str]:
    items = {set_name for values in location_sets.values() for set_name in values}
    return sorted(items)


def _parse_selected_sets(*, raw_values: list[str], available_sets: list[str]) -> set[str]:
    if not raw_values:
        return set(available_sets)

    selected = set(raw_values)
    unknown = selected - set(available_sets)
    if unknown:
        items = ", ".join(sorted(unknown))
        raise BadRequest(f"Unknown set selection: {items}.")
    return selected


def _resolve_path(root: Path, path: Path) -> Path:
    if path.is_absolute():
        return path
    return (root / path).resolve()
