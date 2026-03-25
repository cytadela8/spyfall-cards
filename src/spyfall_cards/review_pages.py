"""Generate browser companion HTML for visual review steps."""

from __future__ import annotations

from pathlib import Path


def build_front_review_html(image_paths: list[str]) -> str:
    """Build a browser companion page for shared front options."""
    return _build_option_page(
        title="Wybór wspólnego awersu",
        subtitle="Porównaj warianty wspólnego frontu kart i wybierz kierunek.",
        prefix="front",
        image_paths=image_paths,
    )


def build_spy_back_review_html(image_paths: list[str]) -> str:
    """Build a browser companion page for shared spy-back options."""
    return _build_option_page(
        title="Wybór rewersu Szpiega",
        subtitle="Porównaj warianty wspólnego rewersu Szpiega bez wskazówek o lokacji.",
        prefix="spy",
        image_paths=image_paths,
    )


def build_pilot_review_html(image_map: dict[str, list[str]]) -> str:
    """Build a browser companion page for pilot location reviews."""
    sections = [
        "<h2>Pilot ilustracji lokacji</h2>",
        (
            '<p class="subtitle">Porównaj pierwsze wygenerowane lokacje przed uruchomieniem '
            "pełnej partii 52 ilustracji.</p>"
        ),
    ]

    for location_name, image_paths in image_map.items():
        sections.append(f'<div class="section"><h3>{location_name}</h3><div class="cards">')
        for index, image_path in enumerate(image_paths, start=1):
            choice = f"{location_name.lower()}-{index}"
            sections.append(_build_card(choice, f"Wariant {index}", image_path))
        sections.append("</div></div>")

    return "\n".join(sections)


def write_review_page(html: str, path: Path) -> None:
    """Write a browser companion HTML fragment to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html + "\n", encoding="utf-8")


def _build_option_page(
    *,
    title: str,
    subtitle: str,
    prefix: str,
    image_paths: list[str],
) -> str:
    sections = [
        f"<h2>{title}</h2>",
        f'<p class="subtitle">{subtitle}</p>',
        '<div class="cards">',
    ]
    for index, image_path in enumerate(image_paths, start=1):
        sections.append(_build_card(f"{prefix}-{index}", f"Wariant {index}", image_path))
    sections.append("</div>")
    return "\n".join(sections)


def _build_card(choice: str, title: str, image_path: str) -> str:
    return f"""
<div class="card" data-choice="{choice}" onclick="toggleSelect(this)">
  <div class="card-image">
    <img src="{image_path}" alt="{title}" style="width:100%;display:block;border-radius:12px;">
  </div>
  <div class="card-body">
    <h3>{title}</h3>
    <p>{image_path}</p>
  </div>
</div>
""".strip()
