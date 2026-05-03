"""Build print-ready HTML sheets for the Spyfall deck."""

from __future__ import annotations

import os
from collections.abc import Callable
from html import escape
from pathlib import Path

from spyfall_cards.card_render import (
    card_autofit_script,
    card_css,
    render_front_card,
    render_normal_card,
    render_spy_card,
)
from spyfall_cards.manifest import CardManifest
from spyfall_cards.print_assets import (
    DEFAULT_FRONT,
    DEFAULT_SPY_ART,
    DEFAULT_SPY_BG,
    PrintAssetBundle,
    prepare_print_assets,
    resolve_location_art,
)

CARD_WIDTH_MM = 63
CARD_HEIGHT_MM = 89
SHEET_COLUMNS = 3
SHEET_ROWS = 3
PAGE_WIDTH_MM = 210
PAGE_HEIGHT_MM = 297
SHEET_GRID_WIDTH_MM = CARD_WIDTH_MM * SHEET_COLUMNS
SHEET_GRID_HEIGHT_MM = CARD_HEIGHT_MM * SHEET_ROWS
SHEET_GRID_MARGIN_X_MM = (PAGE_WIDTH_MM - SHEET_GRID_WIDTH_MM) / 2
SHEET_GRID_MARGIN_Y_MM = (PAGE_HEIGHT_MM - SHEET_GRID_HEIGHT_MM) / 2
PAGE_SIZE = 9
EXTRA_SPY_CARDS = 12
SPECIAL_SET_LOCATION_COUNT = 10
SPECIAL_SET_SPY_CARDS = 2
REFERENCE_RULES = (
    (
        "W każdej rundzie wszyscy poza jednym graczem otrzymują kartę z tą samą lokalizacją. "
        "Jeden gracz dostaje kartę Szpiega, więc nie zna lokalizacji. Gracze zadają sobie "
        "krótkie pytania i ostrożnie odpowiadają, próbując ustalić, kto blefuje."
    ),
    (
        "Po serii pytań gracze głosują, kto jest szpiegiem. Jeśli wskażą właściwą osobę, "
        "wygrywają; jeśli się pomylą, zwycięża szpieg. Szpieg może też w dowolnym "
        "momencie odkryć swoją kartę i podać lokalizację. Jeśli zgadnie poprawnie, wygrywa."
    ),
)
REFERENCE_A4_CSS = """
:root {
  --paper: #f6efde;
  --paper-deep: #efe3c8;
  --ink: #2d2922;
  --gold: #b89647;
  --gold-soft: rgba(184, 150, 71, .34);
  --rust: #9c553e;
  --line: rgba(73, 56, 30, .22);
}
* { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
@page { size: A4 portrait; margin: 0; }
body {
  margin: 0;
  font-family: Georgia, "Times New Roman", serif;
  color: var(--ink);
  background: #d8d3c9;
}
@media screen {
  body {
    display: flex;
    justify-content: center;
    padding: 18px 0;
  }
}
@media print {
  body { background: white; }
}
.page {
  position: relative;
  width: 210mm;
  height: 297mm;
  overflow: hidden;
  background:
    radial-gradient(circle at top, rgba(255,255,255,.28), rgba(255,255,255,0) 28%),
    linear-gradient(180deg, rgba(246,239,222,.99), rgba(239,227,200,.98));
}
.page::before {
  content: "";
  position: absolute;
  inset: 5.5mm;
  border: .4mm solid var(--gold-soft);
  border-radius: 5mm;
  pointer-events: none;
}
.page::after {
  content: "";
  position: absolute;
  inset: 9mm;
  border: .24mm solid rgba(73, 56, 30, .12);
  border-radius: 4mm;
  pointer-events: none;
}
.page-watermark {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  pointer-events: none;
  z-index: 0;
}
.frame {
  position: relative;
  height: 100%;
  padding: 14mm 14mm 12mm;
  z-index: 1;
}
.crest {
  position: absolute;
  width: 190mm;
  max-width: 100%;
  opacity: .11;
  filter: saturate(.88) contrast(.96);
  pointer-events: none;
}
.title {
  position: relative;
  margin-bottom: 8mm;
  padding-right: 44mm;
}
.eyebrow {
  color: var(--gold);
  font-size: 3mm;
  letter-spacing: .22em;
  text-transform: uppercase;
}
h1 {
  margin: 1.6mm 0 2mm;
  font-size: 10.5mm;
  line-height: 1;
  font-weight: 600;
}
.location-grid {
  display: grid;
  grid-template-columns: repeat(var(--section-count), minmax(0, 1fr));
  gap: 4.5mm;
}
.location-section {
  min-width: 0;
  border: .28mm solid var(--line);
  border-radius: 5mm;
  background: linear-gradient(180deg, rgba(244,234,210,.78), rgba(246,239,222,.88));
  padding: 4.4mm 4.8mm 4mm;
}
.section-k {
  margin: 0 0 2.8mm;
  color: var(--gold);
  font-size: 2.9mm;
  letter-spacing: .18em;
  text-transform: uppercase;
}
.locations {
  margin: 0;
  padding: 0;
  list-style: none;
}
.locations li {
  break-inside: avoid;
  position: relative;
  padding-left: 3.7mm;
  margin: 0 0 1.8mm;
  font-size: 3.35mm;
  line-height: 1.2;
}
.locations li::before {
  content: "";
  position: absolute;
  left: 0;
  top: 1.5mm;
  width: 1.7mm;
  height: 1.7mm;
  border-radius: 999px;
  background: linear-gradient(180deg, var(--gold), #d7bd7b);
  box-shadow: 0 0 0 .18mm rgba(73,56,30,.12);
}
.rules {
  margin-top: 5.5mm;
  border: .3mm solid rgba(156,85,62,.22);
  border-radius: 5mm;
  background:
    linear-gradient(180deg, rgba(246,239,222,.8), rgba(246,239,222,.9)),
    linear-gradient(90deg, rgba(156,85,62,.05), rgba(184,150,71,.06));
  padding: 4.6mm 5mm 5mm;
}
.rules p {
  margin: 0;
  font-size: 3.45mm;
  line-height: 1.36;
  color: #443b30;
}
.rules p + p {
  margin-top: 3mm;
}
"""


def paginate_cards[T](cards: list[T], page_size: int = PAGE_SIZE) -> list[list[T]]:
    """Split cards into fixed-size pages."""
    return [cards[index : index + page_size] for index in range(0, len(cards), page_size)]


def build_print_html(title: str, cards_html: list[str]) -> str:
    """Render an A4 print-sheet document for a flat list of cards."""
    return _build_print_document(title, _build_sheet_sections(cards_html))


def build_interleaved_print_html(
    title: str,
    front_cards_html: list[str],
    back_cards_html: list[str],
) -> str:
    """Render one A4 document that alternates front and back card pages."""
    front_sheets = _build_sheet_sections(front_cards_html)
    back_sheets = _build_sheet_sections(back_cards_html)
    if len(front_sheets) != len(back_sheets):
        raise ValueError(
            "Interleaved print export requires matching front and back sheet counts: "
            f"fronts={len(front_sheets)} backs={len(back_sheets)}"
        )

    sheets: list[str] = []
    for front_sheet, back_sheet in zip(front_sheets, back_sheets, strict=True):
        sheets.append(front_sheet)
        sheets.append(back_sheet)
    return _build_print_document(title, sheets)


def _build_sheet_sections(cards_html: list[str]) -> list[str]:
    """Render paginated 3x3 sheet sections for a flat list of cards."""
    sheets: list[str] = []
    for page_cards in paginate_cards(cards_html):
        slots = page_cards + [""] * (PAGE_SIZE - len(page_cards))
        slot_html = "\n".join(wrap_slot(card, index=index) for index, card in enumerate(slots))
        sheets.append(f'<section class="sheet"><div class="sheet-grid">{slot_html}</div></section>')
    return sheets


def _build_print_document(title: str, sheets: list[str]) -> str:
    """Wrap rendered sheet sections in the shared A4 print document shell."""
    return f"""<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
:root {{ --paper:#f6efde; --ink:#2d2922; --gold:#b89647; --rust:#9c553e; }}
* {{ box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
@page {{ size: A4 portrait; margin: 0; }}
body {{
  margin: 0;
  background: var(--paper);
  font-family: Georgia, "Times New Roman", serif;
}}
@media screen {{
  body {{
    display: flex;
    flex-direction: column;
    align-items: center;
  }}
}}
@media print {{
  body {{
    display: block;
    background: var(--paper);
  }}
}}
{card_css(rounded=False, shadow=False)}
.sheet {{
  width: 210mm;
  margin: 0 auto;
  break-after: page;
  background: var(--paper); position: relative;
}}
.sheet:last-child {{ break-after: auto; }}
.sheet-grid {{
  display: grid; grid-template-columns: repeat({SHEET_COLUMNS}, {CARD_WIDTH_MM}mm);
  grid-auto-rows: {CARD_HEIGHT_MM}mm;
  gap: 0;
  margin: {SHEET_GRID_MARGIN_Y_MM}mm {SHEET_GRID_MARGIN_X_MM}mm;
  overflow: visible;
}}
.slot {{
  position: relative;
  width: {CARD_WIDTH_MM}mm;
  height: {CARD_HEIGHT_MM}mm;
  overflow: visible;
  isolation: isolate;
}}
.slot .content {{
  position: relative;
  z-index: 1;
  width: 100%;
  height: 100%;
}}
.slot.empty .content {{ visibility: hidden; }}
.slot .block, .slot .block > .card, .slot .block > .mini {{ width: 100%; height: 100%; }}
.slot h2 {{ display: none; }}
.sheet .overlay {{ padding: 0; }}
.sheet .art-window {{
  top: 5.8%;
  left: 5.8%;
  right: 5.8%;
  height: 53.5%;
  border-width: .25mm;
  border-radius: 5.6mm;
}}
.sheet .stack {{
  left: 7.6%;
  right: 7.6%;
  top: 55.2%;
  bottom: 6.5%;
  filter: none;
}}
.sheet .header {{
  padding: 2.4mm 2.8mm .75mm;
  border-radius: 5.4mm 5.4mm 0 0;
}}
.sheet .row + .row {{ margin-top: .8mm; }}
.sheet .k {{ font-size: 2.15mm; letter-spacing: .08em; }}
.sheet .vloc {{ font-size: 4.55mm; }}
.sheet .vrole {{ font-size: 3.85mm; }}
.sheet .subrule {{ margin: .9mm 0; }}
.sheet .lower {{
  padding: .4mm 2.8mm 2.4mm;
  border-radius: 0 0 4.8mm 4.8mm;
  font-size: 2.95mm;
  line-height: 1.22;
}}
.sheet .lower .rule {{ margin-bottom: 2.2mm; }}
.sheet .spy-card .subrule {{ margin: .7mm 0 .55mm; }}
.sheet .spy-card .row + .row {{ margin-top: .55mm; }}
.sheet .mini::after {{
  background: linear-gradient(180deg, rgba(246,239,222,.04), rgba(246,239,222,.18) 100%);
}}
.mark {{
  position: absolute;
  background: #1f1a14;
  pointer-events: none;
  z-index: 3;
}}
.mark.h {{ width: 1.7mm; height: .25mm; }}
.mark.v {{ width: .25mm; height: 1.7mm; }}
.mark.tl.h {{ left: -1.7mm; top: -.25mm; }}
.mark.tl.v {{ left: -.25mm; top: -1.7mm; }}
.mark.tr.h {{ right: -1.7mm; top: -.25mm; }}
.mark.tr.v {{ right: -.25mm; top: -1.7mm; }}
.mark.bl.h {{ left: -1.7mm; bottom: -.25mm; }}
.mark.bl.v {{ left: -.25mm; bottom: -1.7mm; }}
.mark.br.h {{ right: -1.7mm; bottom: -.25mm; }}
.mark.br.v {{ right: -.25mm; bottom: -1.7mm; }}
</style>
</head>
<body>
{"".join(sheets)}
{card_autofit_script()}
</body>
</html>
""".strip()


def build_reference_a4_html(
    reference_sections: list[tuple[str | None, list[str]]],
    crest_src: str,
) -> str:
    """Render a single A4 reference sheet with labeled or unlabeled location columns."""
    sections_html = _render_reference_sections(reference_sections)
    section_count = max(len(reference_sections), 1)
    return f"""<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Spyfall reference A4</title>
<style>
{REFERENCE_A4_CSS}
</style>
</head>
<body>
<section class="page">
  <div class="page-watermark">
    <img class="crest" src="{crest_src}" alt="">
  </div>
  <div class="frame">
    <header class="title">
      <div class="eyebrow">Pomocnik do gry</div>
      <h1>Spyfall</h1>
    </header>
    <section class="location-grid" style="--section-count: {section_count};">
      {sections_html}
    </section>
    <section class="rules">
      <h2 class="section-k">Zasady</h2>
      <p>{REFERENCE_RULES[0]}</p>
      <p>{REFERENCE_RULES[1]}</p>
    </section>
  </div>
</section>
</body>
</html>
""".strip()


def _render_reference_sections(
    reference_sections: list[tuple[str | None, list[str]]],
) -> str:
    sections_html: list[str] = []
    for label, location_names in reference_sections:
        locations = "\n".join(f"<li>{escape(name)}</li>" for name in location_names)
        heading = f'\n  <h2 class="section-k">{escape(label)}</h2>' if label else ""
        sections_html.append(
            f"""
<section class="location-section">
  {heading}
  <ul class="locations">
    {locations}
  </ul>
</section>
""".strip()
        )
    return "\n".join(sections_html)


def build_back_faces(
    manifest: CardManifest,
    repo_root: Path,
    asset_ref: Callable[[Path], str],
    assets: PrintAssetBundle | None = None,
) -> list[str]:
    """Build the ordered list of back-card HTML blocks."""
    spy_bg_path = assets.shared_back_path if assets else DEFAULT_SPY_BG
    spy_art_path = assets.spy_art_path if assets else DEFAULT_SPY_ART
    spy_bg = asset_ref(spy_bg_path)
    spy_art = asset_ref(spy_art_path)
    faces = []
    for item in build_export_sequence(manifest):
        if item["kind"] == "normal":
            if assets:
                art_path = assets.location_paths[item["location_name"]]
            else:
                art_path = resolve_location_art(repo_root, item["location_name"])
            art_src = asset_ref(art_path)
            faces.append(
                render_normal_card(
                    location=item["location_name"],
                    role=item["role_name"],
                    art_src=art_src,
                    bg_src=spy_bg,
                )
            )
        else:
            faces.append(render_spy_card(bg_src=spy_bg, art_src=spy_art))
    return faces


def build_front_faces(
    manifest: CardManifest,
    asset_ref: Callable[[Path], str],
    assets: PrintAssetBundle | None = None,
) -> list[str]:
    """Build the ordered list of front-card HTML blocks."""
    front_path = assets.front_path if assets else DEFAULT_FRONT
    front_src = asset_ref(front_path)
    return [render_front_card(front_src=front_src) for _ in build_export_sequence(manifest)]


def rel(path: Path, output_dir: Path) -> str:
    """Return a browser-friendly relative asset reference."""
    return os.path.relpath(path, output_dir).replace("\\", "/")


def wrap_slot(card_html: str, *, index: int) -> str:
    """Wrap one card and keep crop marks only on the outer sheet border."""
    marks = "".join(
        f'<span class="mark {corner} {axis}"></span>' for corner, axis in _sheet_mark_specs(index)
    )
    empty_class = " empty" if not card_html else ""
    return f'<div class="slot{empty_class}"><div class="content">{card_html}</div>{marks}</div>'


def _sheet_mark_specs(index: int) -> tuple[tuple[str, str], ...]:
    """Return the border-only crop marks owned by a slot index."""
    row, col = divmod(index, SHEET_COLUMNS)
    marks: list[tuple[str, str]] = []

    if row == 0:
        marks.append(("tl", "v"))
        if col == SHEET_COLUMNS - 1:
            marks.append(("tr", "v"))
    if row == SHEET_ROWS - 1:
        marks.append(("bl", "v"))
        if col == SHEET_COLUMNS - 1:
            marks.append(("br", "v"))
    if col == 0:
        marks.append(("tl", "h"))
        if row == SHEET_ROWS - 1:
            marks.append(("bl", "h"))
    if col == SHEET_COLUMNS - 1:
        marks.append(("tr", "h"))
        if row == SHEET_ROWS - 1:
            marks.append(("br", "h"))

    return tuple(marks)


def build_export_sequence(manifest: CardManifest) -> list[dict[str, str]]:
    """Build the deck order used by both front and back print exports."""
    normal_by_location: dict[str, list[dict[str, str]]] = {}
    for card in manifest.normal_cards:
        normal_by_location.setdefault(card.location_key, []).append(
            {
                "kind": "normal",
                "location_key": card.location_key,
                "location_name": card.location_name,
                "role_name": card.role_name,
            }
        )

    spy_by_location: dict[str, list[dict[str, str]]] = {}
    for card in manifest.spy_cards:
        spy_by_location.setdefault(card.location_key, []).append(
            {
                "kind": "spy",
                "location_key": card.location_key,
                "location_name": card.location_name,
                "role_name": "Szpieg",
            }
        )

    sequence: list[dict[str, str]] = []
    for location_key in normal_by_location:
        sequence.extend(normal_by_location[location_key])
        sequence.extend(spy_by_location[location_key])
    sequence.extend(
        {
            "kind": "spy",
            "location_key": "",
            "location_name": "",
            "role_name": "Szpieg",
        }
        for _ in range(EXTRA_SPY_CARDS)
    )
    sequence.extend(_build_special_set(normal_by_location))
    return sequence


def _build_special_set(
    normal_by_location: dict[str, list[dict[str, str]]],
) -> list[dict[str, str]]:
    """Build the extra print-only tail: first role from 10 locations, then 2 spies."""
    location_keys = list(normal_by_location)[:SPECIAL_SET_LOCATION_COUNT]
    sequence = [normal_by_location[location_key][0] for location_key in location_keys]
    sequence.extend(
        {
            "kind": "spy",
            "location_key": "",
            "location_name": "",
            "role_name": "Szpieg",
        }
        for _ in range(SPECIAL_SET_SPY_CARDS)
    )
    return sequence


def write_print_exports(
    manifest: CardManifest,
    output_dir: Path,
    repo_root: Path,
    reference_sections: list[tuple[str | None, list[str]]],
) -> tuple[Path, Path, Path, Path]:
    """Write front, back, interleaved, and reference print sheets to disk."""
    output_dir.mkdir(parents=True, exist_ok=True)
    assets = prepare_print_assets(manifest, repo_root=repo_root, output_dir=output_dir)
    backs_path = output_dir / "backs.html"
    fronts_path = output_dir / "fronts.html"
    interleaved_path = output_dir / "fronts-and-backs-interleaved.html"
    reference_path = output_dir / "reference-a4.html"

    def asset_ref(path: Path) -> str:
        return rel(path, output_dir)

    front_faces = build_front_faces(manifest, asset_ref, assets)
    back_faces = build_back_faces(manifest, repo_root, asset_ref, assets)

    backs_path.write_text(
        build_print_html("Spyfall backs", back_faces),
        encoding="utf-8",
    )
    fronts_path.write_text(
        build_print_html("Spyfall fronts", front_faces),
        encoding="utf-8",
    )
    interleaved_path.write_text(
        build_interleaved_print_html(
            "Spyfall fronts and backs interleaved",
            front_faces,
            back_faces,
        ),
        encoding="utf-8",
    )
    reference_path.write_text(
        build_reference_a4_html(reference_sections, asset_ref(assets.front_path)),
        encoding="utf-8",
    )
    return fronts_path, backs_path, interleaved_path, reference_path
