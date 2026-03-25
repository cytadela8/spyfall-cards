"""Render focused Spyfall browser companion previews."""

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


def build_focus_page(front: Path, spy_bg: Path, art: Path) -> str:
    """Build a focused A-layout page for the browser companion."""
    front_uri = _data_uri(front)
    spy_uri = _data_uri(spy_bg)
    art_uri = _data_uri(art)
    return f"""<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Spyfall A Focus</title>
<style>
:root {{
  --paper:#f6efde;
  --ink:#2d2922;
  --gold:#b89647;
  --rust:#9c553e;
  --line:rgba(73,56,30,.16);
  --shadow:0 14px 30px rgba(56,40,18,.10);
}}
body {{
  margin: 0;
  background: #ecdfc1;
  color: var(--ink);
  font-family: Georgia, "Times New Roman", serif;
}}
.wrap {{
  max-width: 1320px;
  margin: 0 auto;
  padding: 24px;
}}
h1 {{
  margin: 0 0 8px;
}}
.intro {{
  max-width: 920px;
  margin: 0 0 24px;
  line-height: 1.45;
}}
.grid {{
  display: grid;
  gap: 24px;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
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
.stack .lower {{
  flex: 1;
}}
.spy-card > img.bg {{
  opacity: .44;
}}
.spy-card .art-window {{
  top: 6.5%;
  height: 55%;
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
.spy-card .vrole {{
  color: var(--rust);
}}
.spy-card .lower {{
  padding-top: 8px;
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
@media (max-width: 720px) {{
  .wrap {{
    padding: 16px;
  }}
}}
</style>
</head>
<body>
<div class="wrap">
  <h1>A, poprawione</h1>
  <p class="intro">
    To jest już pojedynczy widok roboczy. Zostaje tylko układ A: ilustracja u góry,
    dotykający blok <code>Lokalizacja / Rola</code> i zintegrowana instrukcja poniżej.
    Celem tego ekranu jest doszlifowanie geometrii tego jednego wariantu przed budową
    właściwego wspólnego tła zwykłych kart.
  </p>
  <div class="grid">
    <div class="block">
      <h2>Zwykła karta</h2>
      <div class="card normal-card">
        <img class="bg" src="{spy_uri}" alt="tło karty">
        <div class="art-window"><img src="{art_uri}" alt="Kasyno"></div>
        <div class="overlay">
          <div class="stack">
            <div class="header">
              <div class="topline"></div>
              <div class="row"><div class="k">Lokalizacja</div><div class="vloc">Kasyno</div></div>
              <div class="subrule"></div>
              <div class="row"><div class="k">Rola</div><div class="vrole">Krupier</div></div>
            </div>
            <div class="lower"><div class="rule"></div>{NORMAL}</div>
          </div>
        </div>
      </div>
      <div class="note">
        Nagłówek został skrócony, więc siedzi bliżej instrukcji. Jeśli to wygląda dobrze,
        następnym krokiem będzie już projekt właściwego wspólnego rewersu zwykłych kart.
      </div>
    </div>
    <div class="block">
      <h2>Szpieg</h2>
      <div class="card normal-card spy-card">
        <img class="bg" src="{spy_uri}" alt="rewers szpiega">
        <div class="art-window"><img src="{spy_uri}" alt="Szpieg"></div>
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
      <div class="note">Referencja dla wspólnego rewersu Szpiega.</div>
    </div>
    <div class="block">
      <h2>Wspólny awers</h2>
      <div class="mini"><img class="bg" src="{front_uri}" alt="wspólny awers"></div>
      <div class="note">Stały awers dla odniesienia do całego systemu.</div>
    </div>
  </div>
</div>
</body>
</html>
"""


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="Render Spyfall preview HTML.")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--front", type=Path, required=True)
    parser.add_argument("--spy-bg", type=Path, required=True)
    parser.add_argument("--art", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    """Render the requested preview page."""
    args = parse_args()
    html = build_focus_page(args.front, args.spy_bg, args.art)
    args.output.write_text(html, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
