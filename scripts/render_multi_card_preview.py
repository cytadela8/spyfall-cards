"""Render a multi-card preview page for Spyfall card batches."""

from __future__ import annotations

import argparse
import json
from base64 import b64encode
from pathlib import Path

from spyfall_cards.card_render import (
    card_autofit_script,
    card_css,
    render_front_card,
    render_normal_card,
    render_spy_card,
)


def _data_uri(path: Path) -> str:
    encoded = b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def _image_src(path: str | None = None, url: str | None = None) -> str:
    if url:
        return url
    if path is None:
        raise ValueError("Either path or url must be provided.")
    return _data_uri(Path(path))


def build_page(
    *,
    front_src: str,
    spy_bg_src: str,
    spy_art_src: str,
    cards: list[dict[str, str]],
) -> str:
    card_html = "\n".join(
        render_normal_card(
            title=item["title"],
            location=item["location"],
            role=item["role"],
            art_src=_image_src(item.get("art_path"), item.get("url")),
            bg_src=spy_bg_src,
        )
        for item in cards
    )

    return f"""<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Spyfall batch preview</title>
<style>
:root {{
  --paper:#f6efde;
  --ink:#2d2922;
  --gold:#b89647;
  --rust:#9c553e;
}}
* {{
  box-sizing: border-box;
}}
body {{
  margin: 0;
  background:
    radial-gradient(circle at top, rgba(255,255,255,.24), rgba(255,255,255,0) 24%),
    linear-gradient(180deg, #ecdfc1, #ead6a7);
  color: var(--ink);
  font-family: Georgia, "Times New Roman", serif;
}}
.wrap {{
  max-width: 2100px;
  margin: 0 auto;
  padding: 28px 24px 44px;
}}
h1 {{
  margin: 0 0 10px;
}}
.intro {{
  max-width: 1080px;
  margin: 0 0 26px;
  line-height: 1.45;
}}
.grid {{
  display: grid;
  gap: 24px;
  grid-template-columns: repeat(5, minmax(260px, 1fr));
  align-items: start;
}}
.block h2 {{
  margin: 0 0 10px;
  font-size: 18px;
}}
{card_css(rounded=True, shadow=True)}
@media (max-width: 1820px) {{
  .grid {{
    grid-template-columns: repeat(4, minmax(260px, 1fr));
  }}
}}
@media (max-width: 1460px) {{
  .grid {{
    grid-template-columns: repeat(3, minmax(260px, 1fr));
  }}
}}
</style>
</head>
<body>
<div class="wrap">
  <h1>Porównanie poprzednich i nowych kart lokacji</h1>
  <p class="intro">
    Ten ekran zestawia razem poprzednią zatwierdzoną czwórkę i nową testową czwórkę wygenerowaną
    już z poprawionym promptem dla osobnych kwadratowych ilustracji lokacji. Dzięki temu widać,
    czy nowy pipeline nadal pasuje do wspólnego tła i układu karty.
  </p>
  <div class="grid">
    {card_html}
    {render_spy_card(bg_src=spy_bg_src, art_src=spy_art_src, title="Szpieg")}
    {render_front_card(front_src=front_src, title="Wspólny awers")}
  </div>
</div>
{card_autofit_script()}
</body>
</html>
"""


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="Render multi-card Spyfall preview.")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--front", type=Path)
    parser.add_argument("--front-url")
    parser.add_argument("--spy-bg", type=Path)
    parser.add_argument("--spy-bg-url")
    parser.add_argument("--spy-art", type=Path)
    parser.add_argument("--spy-art-url")
    parser.add_argument("--cards-json", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    """Render the requested preview page."""
    args = parse_args()
    cards = json.loads(args.cards_json.read_text(encoding="utf-8"))
    html = build_page(
        front_src=_image_src(str(args.front) if args.front else None, args.front_url),
        spy_bg_src=_image_src(str(args.spy_bg) if args.spy_bg else None, args.spy_bg_url),
        spy_art_src=_image_src(str(args.spy_art) if args.spy_art else None, args.spy_art_url),
        cards=cards,
    )
    args.output.write_text(html, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
