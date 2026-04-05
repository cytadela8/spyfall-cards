"""Render a browser page for reviewing square pilot location illustrations."""

from __future__ import annotations

import argparse
from base64 import b64encode
from pathlib import Path


def _data_uri(path: Path) -> str:
    encoded = b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def _card(title: str, before: Path, after: Path) -> str:
    before_uri = _data_uri(before)
    after_uri = _data_uri(after)
    return f"""
<section class="card">
  <h2>{title}</h2>
  <div class="pair">
    <div class="shot">
      <div class="label">Przed</div>
      <img src="{before_uri}" alt="{title} przed zmianą">
    </div>
    <div class="shot">
      <div class="label">Po: kwadrat bez ramki</div>
      <img src="{after_uri}" alt="{title} po zmianie">
    </div>
  </div>
</section>
""".strip()


def build_page(items: list[tuple[str, Path, Path]]) -> str:
    cards = "\n".join(_card(title, before, after) for title, before, after in items)
    return f"""<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pilot lokacji jako kwadratowe ilustracje</title>
<style>
:root {{
  --paper: #f2e3bf;
  --ink: #342c22;
  --muted: #6b604c;
  --panel: rgba(250, 244, 230, 0.82);
  --line: rgba(99, 79, 45, 0.16);
}}
* {{
  box-sizing: border-box;
}}
body {{
  margin: 0;
  background:
    radial-gradient(circle at top, rgba(255,255,255,0.26), rgba(255,255,255,0) 28%),
    linear-gradient(180deg, #ead8ad, var(--paper));
  color: var(--ink);
  font-family: Georgia, "Times New Roman", serif;
}}
.wrap {{
  max-width: 1500px;
  margin: 0 auto;
  padding: 28px 24px 40px;
}}
h1 {{
  margin: 0 0 10px;
  font-size: 34px;
}}
.intro {{
  max-width: 980px;
  margin: 0 0 28px;
  color: var(--muted);
  line-height: 1.45;
}}
.grid {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 24px;
}}
.card {{
  padding: 18px;
  border: 1px solid var(--line);
  border-radius: 26px;
  background: var(--panel);
  box-shadow: 0 18px 42px rgba(55, 38, 16, 0.08);
  backdrop-filter: blur(4px);
}}
.card h2 {{
  margin: 0 0 12px;
  font-size: 22px;
}}
.pair {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}}
.shot {{
  min-width: 0;
}}
.label {{
  margin: 0 0 8px;
  color: var(--muted);
  font-size: 14px;
}}
.shot img {{
  display: block;
  width: 100%;
  height: auto;
  border-radius: 18px;
  border: 1px solid rgba(99, 79, 45, 0.12);
  background: #f8f0db;
}}
@media (max-width: 980px) {{
  .grid {{
    grid-template-columns: 1fr;
  }}
}}
@media (max-width: 720px) {{
  .pair {{
    grid-template-columns: 1fr;
  }}
}}
</style>
</head>
<body>
  <div class="wrap">
    <h1>Pilot lokacji jako kwadratowe ilustracje</h1>
    <p class="intro">
      Ten ekran pokazuje pierwszy krok po zmianie systemu kart: lokacje nie są już pełnymi
      rewersami kart, tylko samodzielnymi ilustracjami osadzanymi we wspólnym tle karty.
      Każda para porównuje poprzedni pionowy wariant z nową wersją: bez ramek, bez dekoracji
      i w proporcji kwadratu.
    </p>
    <div class="grid">
      {cards}
    </div>
  </div>
</body>
</html>
"""


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="Render square pilot review page.")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--airplane-before", type=Path, required=True)
    parser.add_argument("--airplane-after", type=Path, required=True)
    parser.add_argument("--casino-before", type=Path, required=True)
    parser.add_argument("--casino-after", type=Path, required=True)
    parser.add_argument("--hospital-before", type=Path, required=True)
    parser.add_argument("--hospital-after", type=Path, required=True)
    parser.add_argument("--zoo-before", type=Path, required=True)
    parser.add_argument("--zoo-after", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    """Write the review page to disk."""
    args = parse_args()
    items = [
        ("Samolot", args.airplane_before, args.airplane_after),
        ("Kasyno", args.casino_before, args.casino_after),
        ("Szpital", args.hospital_before, args.hospital_after),
        ("Zoo", args.zoo_before, args.zoo_after),
    ]
    args.output.write_text(build_page(items), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
