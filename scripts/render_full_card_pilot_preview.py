"""Render integrated full-card previews for the square pilot illustrations."""

from __future__ import annotations

import argparse
from base64 import b64encode
from pathlib import Path

NORMAL = (
    "Przekonaj innych, że nie jesteś szpiegiem i że wiesz, gdzie jesteście, ale "
    "uważaj, by nie zdradzić zbyt wiele. Szpieg próbuje odkryć lokalizację!"
)

SPY = (
    "Musisz odkryć, jaka to lokalizacja, nie zdradzając, że jej nie znasz. "
    "Gdy uznasz, że już wiesz, odkryj kartę i podaj lokalizację."
)


def _data_uri(path: Path) -> str:
    encoded = b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def _normal_card(
    *,
    title: str,
    art_uri: str,
    location: str,
    role: str,
) -> str:
    return f"""
<section class="block">
  <h2>{title}</h2>
  <div class="card normal-card">
    <img class="bg" src="{{spy_uri}}" alt="tło zwykłej karty">
    <div class="art-window"><img src="{art_uri}" alt="{location}"></div>
    <div class="overlay">
      <div class="stack">
        <div class="header">
          <div class="topline"></div>
          <div class="row"><div class="k">Lokalizacja</div><div class="vloc">{location}</div></div>
          <div class="subrule"></div>
          <div class="row"><div class="k">Rola</div><div class="vrole">{role}</div></div>
        </div>
        <div class="lower"><div class="rule"></div>{NORMAL}</div>
      </div>
    </div>
  </div>
</section>
""".strip()


def _card_spec(title: str, location: str, role: str, art_uri: str) -> dict[str, str]:
    return {
        "title": title,
        "location": location,
        "role": role,
        "art_uri": art_uri,
    }


def build_page(
    *,
    front: Path,
    spy_bg: Path,
    spy_art: Path,
    cards: list[dict[str, str]],
) -> str:
    front_uri = _data_uri(front)
    spy_uri = _data_uri(spy_bg)
    spy_art_uri = _data_uri(spy_art)

    card_html = "\n".join(
        _normal_card(
            title=item["title"],
            art_uri=item["art_uri"],
            location=item["location"],
            role=item["role"],
        )
        for item in cards
    )

    return f"""<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Preview pełnych kart z kwadratowymi lokacjami</title>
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
  max-width: 1560px;
  margin: 0 auto;
  padding: 28px 24px 44px;
}}
h1 {{
  margin: 0 0 10px;
}}
.intro {{
  max-width: 980px;
  margin: 0 0 26px;
  line-height: 1.45;
}}
.grid {{
  display: grid;
  gap: 24px;
  grid-template-columns: repeat(3, minmax(280px, 1fr));
  align-items: start;
}}
.block h2 {{
  margin: 0 0 10px;
  font-size: 18px;
}}
.note {{
  margin-top: 10px;
  color: #605848;
  font-size: 14px;
  line-height: 1.35;
}}
.card {{
  position: relative;
  aspect-ratio: 63 / 89;
  overflow: hidden;
  border-radius: 18px;
  background: var(--paper);
  box-shadow: 0 18px 42px rgba(50,36,18,.18);
}}
.normal-card {{
  background:
    radial-gradient(circle at top, rgba(255,255,255,.24), rgba(255,255,255,0) 36%),
    linear-gradient(180deg, rgba(246,239,222,.98), rgba(241,231,206,.94));
}}
.card > img.bg {{
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  opacity: .58;
}}
.card::after {{
  content: "";
  position: absolute;
  inset: 0;
  background:
    linear-gradient(
      180deg,
      rgba(246,239,222,.10),
      rgba(246,239,222,.22) 34%,
      rgba(246,239,222,.42) 54%,
      rgba(246,239,222,.62) 100%
    );
  pointer-events: none;
}}
.overlay {{
  position: absolute;
  inset: 0;
  z-index: 2;
  padding: 18px;
}}
.art-window {{
  position: absolute;
  top: 6.5%;
  left: 6.5%;
  right: 6.5%;
  height: 55%;
  z-index: 1;
  overflow: hidden;
  border: 2px solid rgba(76,59,31,.17);
  border-radius: 20px;
  background: #ddd1b8;
  box-shadow:
    0 10px 28px rgba(34,26,12,.14),
    inset 0 0 0 1px rgba(255,255,255,.22);
}}
.art-window img {{
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}}
.stack {{
  position: absolute;
  left: 30px;
  right: 30px;
  top: 57.5%;
  bottom: 40px;
  display: flex;
  flex-direction: column;
  filter: drop-shadow(0 12px 26px rgba(56,40,18,.10));
}}
.header {{
  padding: 14px 14px 7px;
  border: 1px solid rgba(73,56,30,.18);
  border-bottom: none;
  border-radius: 22px 22px 0 0;
  background: linear-gradient(180deg, rgba(244,234,210,.94), rgba(246,239,222,.985));
}}
.topline {{
  display: none;
}}
.row {{
  display: grid;
  grid-template-columns: auto 1fr;
  gap: 8px;
  align-items: baseline;
}}
.row + .row {{
  margin-top: 5px;
}}
.k {{
  color: var(--gold);
  font-size: 11px;
  letter-spacing: .12em;
  text-transform: uppercase;
}}
.vloc {{
  font-size: 21px;
  line-height: 1.03;
}}
.vrole {{
  color: var(--rust);
  font-size: 17px;
}}
.subrule,
.lower .rule {{
  height: 1px;
  background: linear-gradient(90deg, rgba(73,56,30,.22), rgba(73,56,30,.02));
}}
.subrule {{
  margin: 5px 0;
}}
.lower {{
  flex: 1;
  padding: 10px 16px 14px;
  transform: translateY(-1px);
  border: 1px solid rgba(73,56,30,.18);
  border-top: none;
  border-radius: 0 0 18px 18px;
  background: linear-gradient(180deg, rgba(246,239,222,.92), rgba(246,239,222,.99));
  color: #342d23;
  font-size: 14px;
  line-height: 1.34;
}}
.lower .rule {{
  margin-bottom: 8px;
}}
.spy-card > img.bg {{
  opacity: .44;
}}
.spy-card .header {{
  background:
    linear-gradient(180deg, rgba(244,234,210,.94), rgba(246,239,222,.985)),
    linear-gradient(90deg, rgba(156,85,62,.07), rgba(58,88,102,.05));
}}
.spy-card .subrule {{
  margin: 3px 0 2px;
}}
.spy-card .row + .row {{
  margin-top: 3px;
}}
.spy-card .vloc {{
  color: #5c4d39;
  letter-spacing: .06em;
}}
.mini {{
  position: relative;
  aspect-ratio: 63 / 89;
  overflow: hidden;
  border-radius: 18px;
  background: var(--paper);
  box-shadow: 0 18px 42px rgba(50,36,18,.18);
}}
.mini img.bg {{
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}}
.mini::after {{
  content: "";
  position: absolute;
  inset: 0;
  background:
    linear-gradient(
      180deg,
      rgba(246,239,222,.12),
      rgba(246,239,222,.24) 40%,
      rgba(246,239,222,.44) 100%
    );
  pointer-events: none;
}}
.mini .overlay {{
  position: absolute;
  inset: 0;
  z-index: 2;
  display: flex;
  flex-direction: column;
  padding: 16px;
}}
@media (max-width: 1120px) {{
  .grid {{
    grid-template-columns: repeat(2, minmax(280px, 1fr));
  }}
}}
@media (max-width: 760px) {{
  .grid {{
    grid-template-columns: 1fr;
  }}
}}
</style>
</head>
<body>
<div class="wrap">
  <h1>Pełne karty z kwadratowymi ilustracjami lokacji</h1>
  <p class="intro">
    To jest pierwszy pełny podgląd po zmianie pipeline’u: lokacja jako osobna kwadratowa
    ilustracja, osadzona we wspólnym tle zwykłej karty. Ten ekran służy do oceny, czy
    nowe ilustracje dobrze współpracują z zablokowanym układem rewersu.
  </p>
  <div class="grid">
    {card_html.replace("{spy_uri}", spy_uri)}
    <section class="block">
      <h2>Szpieg</h2>
      <div class="card normal-card spy-card">
        <img class="bg" src="{spy_uri}" alt="rewers szpiega">
        <div class="art-window"><img src="{spy_art_uri}" alt="Szpieg"></div>
        <div class="overlay">
          <div class="stack">
            <div class="header">
              <div class="topline"></div>
              <div class="row"><div class="k">Lokalizacja</div><div class="vloc">???</div></div>
              <div class="subrule"></div>
              <div class="row"><div class="k">Rola</div><div class="vrole">Szpieg</div></div>
            </div>
            <div class="lower"><div class="rule"></div>{SPY}</div>
          </div>
        </div>
      </div>
    </section>
    <section class="block">
      <h2>Wspólny awers</h2>
      <div class="mini"><img class="bg" src="{front_uri}" alt="wspólny awers"></div>
    </section>
  </div>
</div>
</body>
</html>
"""


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="Render full-card pilot preview.")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--front", type=Path, required=True)
    parser.add_argument("--spy-bg", type=Path, required=True)
    parser.add_argument("--spy-art", type=Path, required=True)
    parser.add_argument("--card1-title", required=True)
    parser.add_argument("--card1-location", required=True)
    parser.add_argument("--card1-role", required=True)
    parser.add_argument("--card1-art", type=Path, required=True)
    parser.add_argument("--card2-title", required=True)
    parser.add_argument("--card2-location", required=True)
    parser.add_argument("--card2-role", required=True)
    parser.add_argument("--card2-art", type=Path, required=True)
    parser.add_argument("--card3-title", required=True)
    parser.add_argument("--card3-location", required=True)
    parser.add_argument("--card3-role", required=True)
    parser.add_argument("--card3-art", type=Path, required=True)
    parser.add_argument("--card4-title", required=True)
    parser.add_argument("--card4-location", required=True)
    parser.add_argument("--card4-role", required=True)
    parser.add_argument("--card4-art", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    """Render the requested preview page."""
    args = parse_args()
    html = build_page(
        front=args.front,
        spy_bg=args.spy_bg,
        spy_art=args.spy_art,
        cards=[
            _card_spec(
                args.card1_title,
                args.card1_location,
                args.card1_role,
                _data_uri(args.card1_art),
            ),
            _card_spec(
                args.card2_title,
                args.card2_location,
                args.card2_role,
                _data_uri(args.card2_art),
            ),
            _card_spec(
                args.card3_title,
                args.card3_location,
                args.card3_role,
                _data_uri(args.card3_art),
            ),
            _card_spec(
                args.card4_title,
                args.card4_location,
                args.card4_role,
                _data_uri(args.card4_art),
            ),
        ],
    )
    args.output.write_text(html, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
