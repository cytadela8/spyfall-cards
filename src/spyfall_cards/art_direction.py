"""Build production briefs from approved Spyfall art-direction choices."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from spyfall_cards.manifest import build_location_manifest
from spyfall_cards.prompts import (
    build_front_prompt,
    build_location_template,
    build_spy_back_prompt,
)

NORMAL_INSTRUCTION = (
    "Przekonaj innych, że nie jesteś szpiegiem i że wiesz, gdzie jesteście, ale "
    "uważaj, by nie zdradzić zbyt wiele. Szpieg próbuje odkryć lokalizację!"
)

SPY_INSTRUCTION = (
    "Musisz odkryć, jaka to lokalizacja, nie zdradzając, że jej nie znasz. "
    "Gdy uznasz, że już wiesz, odkryj kartę i podaj lokalizację."
)


def build_art_direction(locale: dict[str, str]) -> dict[str, Any]:
    """Build the approved art-direction summary for production."""
    locations = build_location_manifest(locale)
    role_cards = sum(location.role_count for location in locations)
    return {
        "deck": {
            "card_size_mm": {"width": 63, "height": 89},
            "location_count": len(locations),
            "normal_role_cards": role_cards,
            "spy_cards": len(locations) * 2,
            "total_cards": role_cards + (len(locations) * 2),
        },
        "approved_references": {
            "front": {
                "label": "A2",
                "path": "docs/graphics/generated/front-a-iter2/a2.png",
                "notes": "Retro spy portrait, compass star, crossed keys, ornate border.",
            },
            "spy_back": {
                "label": "A",
                "path": "docs/graphics/generated/spy-back-layout-iter2/r1.png",
                "notes": "Doorway scene with front-inspired border and open lower text area.",
            },
            "pilot_locations": [
                {
                    "location_name": "Samolot",
                    "variant": "B",
                    "path": "docs/graphics/generated/pilot-locations/airplane-2.png",
                    "notes": "Clean aisle view with strong lower text space.",
                },
                {
                    "location_name": "Kasyno",
                    "variant": "B",
                    "path": "docs/graphics/generated/pilot-locations/casino-2.png",
                    "notes": "Readable table scene with balanced figures and props.",
                },
                {
                    "location_name": "Szpital",
                    "variant": "A",
                    "path": "docs/graphics/generated/pilot-locations/hospital-1.png",
                    "notes": "Single-room care scene with friendly, game-safe tone.",
                },
                {
                    "location_name": "Zoo",
                    "variant": "A",
                    "path": "docs/graphics/generated/pilot-locations/zoo-1.png",
                    "notes": "Single enclosure focus with animal, visitors, and open bottom area.",
                },
            ],
        },
        "asset_list": {
            "ai_generated": [
                "1 shared front illustration",
                "1 shared spy-back background illustration",
                "52 location illustrations",
            ],
            "layout_assets": [
                "1 shared front layout",
                "1 normal role-card back layout",
                "1 shared spy-back text layout",
                "1 print export layout for 543 final cards",
            ],
            "text_assets": [
                "Official Polish location names from the frozen locale snapshot",
                "Official Polish role names from the frozen locale snapshot",
                NORMAL_INSTRUCTION,
                SPY_INSTRUCTION,
            ],
        },
        "generation_instructions": {
            "front_prompt": build_front_prompt(),
            "spy_back_prompt": build_spy_back_prompt(),
            "location_template_prompt": build_location_template(),
            "pilot_style_notes": [
                "Location scenes should use grounded eye-level composition, not aerial maps.",
                "Place the focal action in the upper two thirds and keep the lower third calm.",
                "Prefer one clearly readable environment over multi-scene collages.",
                "Use 2 to 4 figures and a few props that make the place instantly readable.",
            ],
        },
    }


def build_production_brief(art_direction: dict[str, Any]) -> str:
    """Render the approved art direction as a human-readable markdown brief."""
    deck = art_direction["deck"]
    refs = art_direction["approved_references"]
    assets = art_direction["asset_list"]
    prompts = art_direction["generation_instructions"]

    pilot_lines = "\n".join(
        [
            (
                f"- `{item['location_name']}`: wariant `{item['variant']}` "
                f"at `{item['path']}`. {item['notes']}"
            )
            for item in refs["pilot_locations"]
        ]
    )
    ai_assets = "\n".join(f"- {item}" for item in assets["ai_generated"])
    layout_assets = "\n".join(f"- {item}" for item in assets["layout_assets"])
    text_assets = "\n".join(f"- {item}" for item in assets["text_assets"])
    style_notes = "\n".join(f"- {item}" for item in prompts["pilot_style_notes"])
    front_ref = (
        f'- Front: `{refs["front"]["label"]}` at `{refs["front"]["path"]}`. '
        f'{refs["front"]["notes"]}'
    )
    spy_ref = (
        f'- Spy back: `{refs["spy_back"]["label"]}` at `{refs["spy_back"]["path"]}`. '
        f'{refs["spy_back"]["notes"]}'
    )
    return f"""# Spyfall Card Production Brief

## Locked References

{front_ref}
{spy_ref}

### Pilot winners

{pilot_lines}

## Deck Counts

- Card size: `{deck["card_size_mm"]["width"]}x{deck["card_size_mm"]["height"]} mm`
- Locations: `{deck["location_count"]}`
- Normal role cards: `{deck["normal_role_cards"]}`
- Spy cards: `{deck["spy_cards"]}`
- Total printed cards: `{deck["total_cards"]}`

## Asset List

### AI-generated art

{ai_assets}

### Layout and export

{layout_assets}

### Text assets

{text_assets}

## Generation Rules

### Front

```text
{prompts["front_prompt"]}
```

### Spy back

```text
{prompts["spy_back_prompt"]}
```

### Location template

```text
{prompts["location_template_prompt"]}
```

### Location scene notes from approved pilots

{style_notes}
"""


def write_art_direction_json(path: Path, art_direction: dict[str, object]) -> None:
    """Write the art-direction summary to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(art_direction, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def write_markdown(path: Path, content: str) -> None:
    """Write markdown content to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content + "\n", encoding="utf-8")
