"""Build print-ready HTML sheets for the Spyfall deck."""

from __future__ import annotations

import os
from pathlib import Path

from spyfall_cards.card_render import (
    card_autofit_script,
    card_css,
    render_front_card,
    render_normal_card,
    render_spy_card,
)
from spyfall_cards.manifest import CardManifest

CARD_WIDTH_MM = 63
CARD_HEIGHT_MM = 89
PAGE_SIZE = 9
DEFAULT_FRONT = Path("docs/graphics/generated/front-a-iter2/a2.png")
DEFAULT_SPY_BG = Path("docs/graphics/generated/spy-back-layout-iter2/r1.png")
DEFAULT_SPY_ART = Path("docs/graphics/generated/spy-square/spy-square-edge.png")


def paginate_cards[T](cards: list[T], page_size: int = PAGE_SIZE) -> list[list[T]]:
    """Split cards into fixed-size pages."""
    return [cards[index : index + page_size] for index in range(0, len(cards), page_size)]


def slugify_location(location_name: str) -> str:
    """Convert a Polish location name into the generated PNG stem."""
    replacements = str.maketrans(
        {
            "ą": "a",
            "ć": "c",
            "ę": "e",
            "ł": "l",
            "ń": "n",
            "ó": "o",
            "ś": "s",
            "ź": "z",
            "ż": "z",
            "Ą": "a",
            "Ć": "c",
            "Ę": "e",
            "Ł": "l",
            "Ń": "n",
            "Ó": "o",
            "Ś": "s",
            "Ź": "z",
            "Ż": "z",
        }
    )
    return location_name.translate(replacements).lower().replace(" ", "-")


def resolve_location_art(repo_root: Path, location_name: str) -> Path:
    """Find the generated illustration path for one location."""
    slug = slugify_location(location_name)
    matches = sorted(repo_root.glob(f"docs/graphics/generated/test-batch-*-spy-style/{slug}.png"))
    if not matches:
        raise FileNotFoundError(f"Missing generated art for location: {location_name}")
    return matches[-1]


def build_print_html(title: str, cards_html: list[str]) -> str:
    """Render an A4 print-sheet document for a flat list of cards."""
    sheets = []
    for page_cards in paginate_cards(cards_html):
        slots = page_cards + [""] * (PAGE_SIZE - len(page_cards))
        slot_html = "\n".join(wrap_slot(card) for card in slots)
        sheets.append(f'<section class="sheet"><div class="sheet-grid">{slot_html}</div></section>')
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
body {{ margin: 0; background: #d8d3c9; font-family: Georgia, "Times New Roman", serif; }}
{card_css(rounded=False, shadow=False)}
.sheet {{
  width: 210mm; height: 297mm; margin: 0 auto; page-break-after: always;
  background: white; position: relative;
}}
.sheet:last-child {{ page-break-after: auto; }}
.sheet-grid {{
  display: grid; grid-template-columns: repeat(3, {CARD_WIDTH_MM}mm);
  grid-auto-rows: {CARD_HEIGHT_MM}mm; gap: 4mm; margin: 11mm 6.5mm;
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
  padding: 2.4mm 2.8mm 1.3mm;
  border-radius: 5.4mm 5.4mm 0 0;
}}
.sheet .row + .row {{ margin-top: .8mm; }}
.sheet .k {{ font-size: 2.15mm; letter-spacing: .08em; }}
.sheet .vloc {{ font-size: 4.55mm; }}
.sheet .vrole {{ font-size: 3.85mm; }}
.sheet .subrule {{ margin: .9mm 0; }}
.sheet .lower {{
  padding: 2mm 2.8mm 2.4mm;
  border-radius: 0 0 4.8mm 4.8mm;
  font-size: 2.95mm;
  line-height: 1.22;
}}
.sheet .lower .rule {{ margin-bottom: 1.4mm; }}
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
{''.join(sheets)}
{card_autofit_script()}
</body>
</html>
""".strip()


def build_back_faces(manifest: CardManifest, output_dir: Path, repo_root: Path) -> list[str]:
    """Build the ordered list of back-card HTML blocks."""
    spy_bg = rel(DEFAULT_SPY_BG, output_dir)
    spy_art = rel(DEFAULT_SPY_ART, output_dir)
    faces = []
    for item in build_export_sequence(manifest):
        if item["kind"] == "normal":
            art_src = rel(resolve_location_art(repo_root, item["location_name"]), output_dir)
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


def build_front_faces(manifest: CardManifest, output_dir: Path) -> list[str]:
    """Build the ordered list of front-card HTML blocks."""
    front_src = rel(DEFAULT_FRONT, output_dir)
    return [render_front_card(front_src=front_src) for _ in build_export_sequence(manifest)]


def rel(path: Path, output_dir: Path) -> str:
    """Return a browser-friendly relative asset reference."""
    return os.path.relpath(path, output_dir).replace("\\", "/")


def wrap_slot(card_html: str) -> str:
    """Wrap one card with print crop marks."""
    marks = "".join(
        f'<span class="mark {corner} {axis}"></span>'
        for corner in ("tl", "tr", "bl", "br")
        for axis in ("h", "v")
    )
    empty_class = " empty" if not card_html else ""
    return f'<div class="slot{empty_class}"><div class="content">{card_html}</div>{marks}</div>'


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
    return sequence


def write_print_exports(
    manifest: CardManifest,
    output_dir: Path,
    repo_root: Path,
) -> tuple[Path, Path]:
    """Write paired front and back print sheets to disk."""
    output_dir.mkdir(parents=True, exist_ok=True)
    backs_path = output_dir / "backs.html"
    fronts_path = output_dir / "fronts.html"
    backs_path.write_text(
        build_print_html("Spyfall backs", build_back_faces(manifest, output_dir, repo_root)),
        encoding="utf-8",
    )
    fronts_path.write_text(
        build_print_html("Spyfall fronts", build_front_faces(manifest, output_dir)),
        encoding="utf-8",
    )
    return fronts_path, backs_path
