"""Shared HTML fragments for Spyfall card faces."""

from __future__ import annotations

NORMAL_TEXT = (
    "Przekonaj innych, że nie jesteś szpiegiem i że wiesz, gdzie jesteście, ale "
    "uważaj, by nie zdradzić zbyt wiele. Szpieg próbuje odkryć lokalizację!"
)

SPY_TEXT = (
    "Musisz odkryć, jaka to lokalizacja, nie zdradzając, że jej nie znasz. "
    "Gdy uznasz, że już wiesz, odkryj kartę i podaj lokalizację."
)


def card_autofit_script() -> str:
    """Return the shared label auto-fit script for one-line card headings."""
    return """
<script>
(() => {
  const EPSILON_PX = 0.5;
  const SAFETY_RATIO = 0.985;

  function fitLine(element) {
    const computed = window.getComputedStyle(element);
    const baseSize = Number.parseFloat(element.dataset.baseSize || computed.fontSize);
    const minScale = Number.parseFloat(element.dataset.minScale || '0.78');
    const minSize = baseSize * minScale;
    element.style.fontSize = `${baseSize}px`;

    for (let attempt = 0; attempt < 3; attempt += 1) {
      const availableWidth = element.clientWidth;
      const contentWidth = element.scrollWidth;
      if (contentWidth <= availableWidth + EPSILON_PX) {
        break;
      }
      const currentSize = Number.parseFloat(element.style.fontSize);
      const fittedSize = currentSize * (availableWidth / contentWidth) * SAFETY_RATIO;
      const nextSize = Math.max(minSize, fittedSize);
      if (Math.abs(nextSize - currentSize) < 0.1) {
        element.style.fontSize = `${nextSize}px`;
        break;
      }
      element.style.fontSize = `${nextSize}px`;
      if (nextSize <= minSize + 0.1) {
        break;
      }
    }
    element.dataset.overflow = String(
      element.scrollWidth > element.clientWidth + EPSILON_PX
    );
  }

  function fitAll() {
    document.querySelectorAll('.fit-line').forEach((element) => {
      if (!element.dataset.baseSize) {
        element.dataset.baseSize = window.getComputedStyle(element).fontSize;
      }
      fitLine(element);
    });
  }

  let pending = false;
  function scheduleFit() {
    if (pending) {
      return;
    }
    pending = true;
    window.requestAnimationFrame(() => {
      window.setTimeout(() => {
        pending = false;
        fitAll();
      }, 0);
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', scheduleFit, { once: true });
  } else {
    scheduleFit();
  }
  window.addEventListener('load', scheduleFit, { once: true });
  window.addEventListener('resize', scheduleFit);
})();
</script>
""".strip()


def card_css(*, rounded: bool, shadow: bool) -> str:
    """Return the shared CSS used by browser review and print layouts."""
    radius = "18px" if rounded else "0"
    frame_shadow = "0 18px 42px rgba(50,36,18,.18)" if shadow else "none"
    art_shadow = (
        "0 10px 28px rgba(34,26,12,.14), inset 0 0 0 1px rgba(255,255,255,.22)"
        if shadow
        else "none"
    )
    stack_shadow = "drop-shadow(0 12px 26px rgba(56,40,18,.10))" if shadow else "none"
    return f"""
.card {{
  position: relative;
  aspect-ratio: 63 / 89;
  overflow: hidden;
  border-radius: {radius};
  background: var(--paper);
  box-shadow: {frame_shadow};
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
.overlay {{ position: absolute; inset: 0; z-index: 2; padding: 18px; }}
.art-window {{
  position: absolute; top: 6.5%; left: 6.5%; right: 6.5%; height: 55%; z-index: 1;
  overflow: hidden; border: 2px solid rgba(76,59,31,.17); border-radius: 20px;
  background: #ddd1b8; box-shadow: {art_shadow};
}}
.art-window img {{ display: block; width: 100%; height: 100%; object-fit: cover; }}
.stack {{
  position: absolute; left: 30px; right: 30px; top: 57.5%; bottom: 40px; display: flex;
  flex-direction: column; filter: {stack_shadow};
}}
.header {{
  padding: 14px 14px 7px; border: 1px solid rgba(73,56,30,.18); border-bottom: none;
  border-radius: 22px 22px 0 0;
  background: linear-gradient(180deg, rgba(244,234,210,.94), rgba(246,239,222,.985));
}}
.row {{ display: grid; grid-template-columns: auto 1fr; gap: 8px; align-items: baseline; }}
.row + .row {{ margin-top: 5px; }}
.k {{ color: var(--gold); font-size: 11px; letter-spacing: .12em; text-transform: uppercase; }}
.fit-wrap {{ min-width: 0; }}
.fit-line {{
  display: block;
  min-width: 0;
  max-width: 100%;
  white-space: nowrap;
}}
.vloc {{ font-size: 21px; line-height: 1.03; }}
.vrole {{ color: var(--rust); font-size: 17px; }}
.subrule, .lower .rule {{
  height: 1px; background: linear-gradient(90deg, rgba(73,56,30,.22), rgba(73,56,30,.02));
}}
.subrule {{ margin: 5px 0; }}
.lower {{
  flex: 1; padding: 10px 16px 14px; transform: translateY(-1px);
  border: 1px solid rgba(73,56,30,.18); border-top: none; border-radius: 0 0 18px 18px;
  background: linear-gradient(180deg, rgba(246,239,222,.92), rgba(246,239,222,.99));
  color: #342d23; font-size: 14px; line-height: 1.34;
}}
.lower .rule {{ margin-bottom: 8px; }}
.spy-card > img.bg {{ opacity: .44; }}
.spy-card .header {{
  background:
    linear-gradient(180deg, rgba(244,234,210,.94), rgba(246,239,222,.985)),
    linear-gradient(90deg, rgba(156,85,62,.07), rgba(58,88,102,.05));
}}
.spy-card .subrule {{ margin: 3px 0 2px; }}
.spy-card .row + .row {{ margin-top: 3px; }}
.spy-card .vloc {{ color: #5c4d39; letter-spacing: .06em; }}
.mini {{
  position: relative; aspect-ratio: 63 / 89; overflow: hidden; border-radius: {radius};
  background: var(--paper); box-shadow: {frame_shadow};
}}
.mini img.bg {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
.mini::after {{
  content: ""; position: absolute; inset: 0;
  background:
    linear-gradient(180deg, rgba(246,239,222,.12), rgba(246,239,222,.24) 40%,
    rgba(246,239,222,.44) 100%);
  pointer-events: none;
}}
""".strip()


def render_normal_card(
    *, location: str, role: str, art_src: str, bg_src: str, title: str | None = None
) -> str:
    """Render one normal card face."""
    heading = f"<h2>{title}</h2>" if title else ""
    return f"""
<section class="block">
  {heading}
  <div class="card normal-card">
    <img class="bg" src="{bg_src}" alt="tło zwykłej karty">
    <div class="art-window"><img src="{art_src}" alt="{location}"></div>
    <div class="overlay">
      <div class="stack">
        <div class="header">
          <div class="row">
            <div class="k">Lokalizacja</div>
            <div class="fit-wrap">
              <div class="vloc fit-line" data-min-scale="0.58">{location}</div>
            </div>
          </div>
          <div class="subrule"></div>
          <div class="row">
            <div class="k">Rola</div>
            <div class="fit-wrap">
              <div class="vrole fit-line" data-min-scale="0.5">{role}</div>
            </div>
          </div>
        </div>
        <div class="lower"><div class="rule"></div>{NORMAL_TEXT}</div>
      </div>
    </div>
  </div>
</section>
""".strip()


def render_spy_card(*, bg_src: str, art_src: str, title: str | None = None) -> str:
    """Render one spy card face."""
    heading = f"<h2>{title}</h2>" if title else ""
    return f"""
<section class="block">
  {heading}
  <div class="card normal-card spy-card">
    <img class="bg" src="{bg_src}" alt="rewers szpiega">
    <div class="art-window"><img src="{art_src}" alt="Szpieg"></div>
    <div class="overlay">
      <div class="stack">
        <div class="header">
          <div class="row">
            <div class="k">Lokalizacja</div>
            <div class="fit-wrap">
              <div class="vloc fit-line" data-min-scale="0.58">???</div>
            </div>
          </div>
          <div class="subrule"></div>
          <div class="row">
            <div class="k">Rola</div>
            <div class="fit-wrap">
              <div class="vrole fit-line" data-min-scale="0.5">Szpieg</div>
            </div>
          </div>
        </div>
        <div class="lower"><div class="rule"></div>{SPY_TEXT}</div>
      </div>
    </div>
  </div>
</section>
""".strip()


def render_front_card(*, front_src: str, title: str | None = None) -> str:
    """Render the shared card front."""
    heading = f"<h2>{title}</h2>" if title else ""
    return f"""
<section class="block">
  {heading}
  <div class="mini"><img class="bg" src="{front_src}" alt="wspólny awers"></div>
</section>
""".strip()
