"""Flask app that serves Spyfall print pages directly from generators."""

from __future__ import annotations

import re
import tempfile
from html import escape
from pathlib import Path

from flask import Flask, Response, request, send_from_directory
from werkzeug.exceptions import BadRequest

from spyfall_cards.locale_snapshot import (
    LocaleSource,
    filter_locale_by_sets,
    group_location_names_by_set,
    load_locale_source,
)
from spyfall_cards.manifest import CardManifest, build_card_manifest
from spyfall_cards.print_assets import PrintAssetBundle, prepare_print_assets
from spyfall_cards.print_export import (
    build_back_faces,
    build_front_faces,
    build_interleaved_print_html,
    build_print_html,
    build_reference_a4_html,
)

SET_LABELS = {
    "spyfall1": "Spyfall 1",
    "spyfall2": "Spyfall 2",
}
REFERENCE_LOCATION_ROUTE = "/print/reference-a4-selected-locations"
REFERENCE_LOCATIONS_PER_COLUMN = 26


def create_app(
    source_path: Path = Path("data/source/spyfall_pl_PL.json"),
    repo_root: Path | None = None,
) -> Flask:
    """Create the in-memory Spyfall generator web app."""
    root = (repo_root or Path.cwd()).resolve()
    source = _resolve_path(root, source_path)
    app = Flask(__name__)
    cache_root = Path(tempfile.gettempdir()) / "spyfall-cards-webapp-assets"

    def asset_ref(path: Path) -> str:
        relative = path if not path.is_absolute() else path.resolve().relative_to(root)
        return f"/assets/{relative.as_posix()}"

    def get_filtered_manifest() -> tuple[LocaleSource, CardManifest, set[str]]:
        locale_source = load_locale_source(source)
        selected_sets = _parse_selected_sets(
            raw_values=request.args.getlist("set"),
            available_sets=_available_sets(locale_source.location_sets),
        )
        locale = filter_locale_by_sets(locale_source, selected_sets)
        return locale_source, build_card_manifest(locale), selected_sets

    def get_prepared_assets(
        manifest: CardManifest,
        selected_sets: set[str],
    ) -> tuple[PrintAssetBundle, Path]:
        cache_dir = cache_root / _asset_cache_key(selected_sets)
        assets = prepare_print_assets(manifest, repo_root=root, output_dir=cache_dir)
        return assets, cache_dir

    def prepared_asset_ref(path: Path) -> str:
        relative = path.resolve().relative_to(cache_root.resolve())
        return f"/prepared-assets/{relative.as_posix()}"

    @app.get("/")
    def index() -> Response:
        locale_source = load_locale_source(source)
        available_sets = _available_sets(locale_source.location_sets)
        html = _build_index_html(
            available_sets,
            _group_location_options(locale_source),
        )
        return Response(html, mimetype="text/html")

    @app.get("/print/fronts")
    def print_fronts() -> Response:
        _, manifest, selected_sets = get_filtered_manifest()
        assets, _ = get_prepared_assets(manifest, selected_sets)
        html = build_print_html(
            "Spyfall fronts",
            build_front_faces(
                manifest,
                prepared_asset_ref,
                assets,
            ),
        )
        return Response(html, mimetype="text/html")

    @app.get("/print/backs")
    def print_backs() -> Response:
        _, manifest, selected_sets = get_filtered_manifest()
        assets, _ = get_prepared_assets(manifest, selected_sets)
        html = build_print_html(
            "Spyfall backs",
            build_back_faces(
                manifest,
                root,
                prepared_asset_ref,
                assets,
            ),
        )
        return Response(html, mimetype="text/html")

    @app.get("/print/fronts-and-backs-interleaved")
    def print_fronts_and_backs_interleaved() -> Response:
        _, manifest, selected_sets = get_filtered_manifest()
        assets, _ = get_prepared_assets(manifest, selected_sets)
        front_faces = build_front_faces(
            manifest,
            prepared_asset_ref,
            assets,
        )
        back_faces = build_back_faces(
            manifest,
            root,
            prepared_asset_ref,
            assets,
        )
        html = build_interleaved_print_html(
            "Spyfall fronts and backs interleaved",
            front_faces,
            back_faces,
        )
        return Response(html, mimetype="text/html")

    @app.get("/print/reference-a4")
    def print_reference() -> Response:
        locale_source, manifest, selected_sets = get_filtered_manifest()
        assets, _ = get_prepared_assets(manifest, selected_sets)
        html = build_reference_a4_html(
            _build_reference_sections(locale_source, selected_sets),
            prepared_asset_ref(assets.front_path),
        )
        return Response(html, mimetype="text/html")

    @app.get(REFERENCE_LOCATION_ROUTE)
    def print_reference_selected_locations() -> Response:
        locale_source = load_locale_source(source)
        selected_locations = _parse_selected_locations(
            raw_values=request.args.getlist("location"),
            available_locations=_available_location_keys(locale_source),
        )
        manifest = build_card_manifest(locale_source.locale)
        assets, _ = get_prepared_assets(manifest, set())
        html = build_reference_a4_html(
            _build_selected_location_reference_sections(locale_source, selected_locations),
            prepared_asset_ref(assets.front_path),
        )
        return Response(html, mimetype="text/html")

    @app.get("/assets/<path:asset_path>")
    def assets(asset_path: str) -> Response:
        return send_from_directory(str(root), asset_path)

    @app.get("/prepared-assets/<path:asset_path>")
    def prepared_assets(asset_path: str) -> Response:
        return send_from_directory(str(cache_root), asset_path)

    @app.get("/favicon.ico")
    def favicon() -> Response:
        return Response(status=204)

    return app


def _build_index_html(
    available_sets: list[str],
    location_groups: list[tuple[str, list[tuple[str, str]]]],
) -> str:
    forms = "\n".join(
        _build_form(route, label, available_sets)
        for route, label in (
            ("/print/fronts", "Awersy"),
            ("/print/backs", "Rewersy"),
            ("/print/fronts-and-backs-interleaved", "Awersy i rewersy"),
            ("/print/reference-a4", "Referencja A4"),
        )
    )
    forms = f"{forms}\n{_build_location_reference_form(location_groups)}"
    quick_links = " | ".join(
        f'<a href="{route}?set=spyfall1&set=spyfall2">{label}</a>'
        for route, label in (
            ("/print/fronts", "Awersy"),
            ("/print/backs", "Rewersy"),
            ("/print/fronts-and-backs-interleaved", "Awersy i rewersy"),
            ("/print/reference-a4", "Referencja A4"),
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
.card.wide {{
  grid-column: 1 / -1;
}}
.card h2 {{
  margin: 0 0 12px;
  font-size: 26px;
}}
.hint {{
  margin: 0 0 14px;
  color: #5d513f;
  line-height: 1.4;
}}
.sets {{
  display: flex;
  gap: 14px;
  margin: 0 0 14px;
  flex-wrap: wrap;
}}
.location-picker {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px 18px;
  margin: 0 0 14px;
}}
.location-group {{
  border: 1px solid rgba(73, 56, 30, .12);
  border-radius: 16px;
  background: rgba(255, 255, 255, .18);
  padding: 12px 14px;
}}
.location-group h3 {{
  margin: 0 0 10px;
  color: var(--gold);
  font-size: 16px;
  letter-spacing: .08em;
  text-transform: uppercase;
}}
.location-list {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px 14px;
}}
.check {{
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-size: 16px;
}}
.check.location-check {{
  font-size: 15px;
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
  .location-picker,
  .location-list {{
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
            f"checked> {escape(_set_label(item))}</label>"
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


def _build_location_reference_form(
    location_groups: list[tuple[str, list[tuple[str, str]]]],
) -> str:
    groups_html = "\n".join(
        f"""
<section class="location-group">
  <h3>{escape(label)}</h3>
  <div class="location-list">
    {_build_location_checkboxes(options)}
  </div>
</section>
""".strip()
        for label, options in location_groups
    )
    return f"""
<form class="card wide" method="get" action="{REFERENCE_LOCATION_ROUTE}">
  <h2>Referencja A4: wybrane lokacje</h2>
  <p class="hint">
    Zaznacz konkretne lokacje, aby wygenerować wariant referencji bez nagłówków
    „Spyfall 1” i „Spyfall 2”.
  </p>
  <div class="location-picker">
    {groups_html}
  </div>
  <button type="submit">Otwórz</button>
</form>
""".strip()


def _build_location_checkboxes(options: list[tuple[str, str]]) -> str:
    return "\n".join(
        (
            f'<label class="check location-check"><input type="checkbox" name="location" '
            f'value="{escape(location_key)}"> {escape(location_name)}</label>'
        )
        for location_key, location_name in options
    )


def _available_sets(location_sets: dict[str, list[str]]) -> list[str]:
    items = {set_name for values in location_sets.values() for set_name in values}
    return sorted(items)


def _build_reference_sections(
    locale_source: LocaleSource,
    selected_sets: set[str],
) -> list[tuple[str | None, list[str]]]:
    grouped_locations = group_location_names_by_set(locale_source, selected_sets)
    return [
        (_set_label(set_name), location_names) for set_name, location_names in grouped_locations
    ]


def _build_selected_location_reference_sections(
    locale_source: LocaleSource,
    selected_locations: list[str],
) -> list[tuple[str | None, list[str]]]:
    location_names = sorted(
        locale_source.locale[f"location.{location_key}"] for location_key in selected_locations
    )
    column_count = max(
        1,
        (len(location_names) + REFERENCE_LOCATIONS_PER_COLUMN - 1)
        // REFERENCE_LOCATIONS_PER_COLUMN,
    )
    return [(None, chunk) for chunk in _split_evenly(location_names, column_count)]


def _parse_selected_sets(*, raw_values: list[str], available_sets: list[str]) -> set[str]:
    if not raw_values:
        return set(available_sets)

    selected = set(raw_values)
    unknown = selected - set(available_sets)
    if unknown:
        items = ", ".join(sorted(unknown))
        raise BadRequest(f"Unknown set selection: {items}.")
    return selected


def _parse_selected_locations(
    *,
    raw_values: list[str],
    available_locations: list[str],
) -> list[str]:
    if not raw_values:
        raise BadRequest("Choose at least one location for the selected-locations reference.")

    selected = sorted(set(raw_values))
    unknown = set(selected) - set(available_locations)
    if unknown:
        items = ", ".join(sorted(unknown))
        raise BadRequest(f"Unknown location selection: {items}.")
    return selected


def _resolve_path(root: Path, path: Path) -> Path:
    if path.is_absolute():
        return path
    return (root / path).resolve()


def _asset_cache_key(selected_sets: set[str]) -> str:
    if not selected_sets:
        return "all"
    return "__".join(sorted(selected_sets))


def _set_label(set_name: str) -> str:
    if set_name in SET_LABELS:
        return SET_LABELS[set_name]
    spaced_name = re.sub(r"([A-Za-z])([0-9])", r"\1 \2", set_name)
    return spaced_name.replace("_", " ").replace("-", " ").title()


def _available_location_keys(locale_source: LocaleSource) -> list[str]:
    return sorted(locale_source.location_sets)


def _group_location_options(
    locale_source: LocaleSource,
) -> list[tuple[str, list[tuple[str, str]]]]:
    groups: list[tuple[str, list[tuple[str, str]]]] = []
    for set_name in _available_sets(locale_source.location_sets):
        options = sorted(
            (
                (
                    location_key,
                    locale_source.locale[f"location.{location_key}"],
                )
                for location_key, set_names in locale_source.location_sets.items()
                if set_name in set_names
            ),
            key=lambda item: item[1],
        )
        groups.append((_set_label(set_name), options))
    return groups


def _split_evenly(items: list[str], chunk_count: int) -> list[list[str]]:
    base_size, extra_items = divmod(len(items), chunk_count)
    chunks: list[list[str]] = []
    start = 0

    for index in range(chunk_count):
        size = base_size + (1 if index < extra_items else 0)
        stop = start + size
        chunks.append(items[start:stop])
        start = stop

    return [chunk for chunk in chunks if chunk]
