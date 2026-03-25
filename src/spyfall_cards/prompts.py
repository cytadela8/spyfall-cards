"""Generate Nano Banana prompt artifacts for Spyfall card illustrations."""

from __future__ import annotations

import json
from pathlib import Path

from spyfall_cards.manifest import build_location_manifest

STYLE_GUIDE = (
    "bright cartoon board-game illustration, thick outlines, simplified shapes, "
    "friendly high-contrast colors, clean focal point, print-friendly composition"
)


def build_front_prompt() -> str:
    """Build the shared card-front prompt."""
    return (
        "Create a shared Spyfall card front illustration. "
        f"Style: {STYLE_GUIDE}. "
        "Centered spy-emblem or badge composition, playful secrecy mood, strong symmetry, "
        "neutral abstract background. No location clues. No text, no letters, no numbers, "
        "no typography. Leave generous clean space near the edges for later crop safety."
    )


def build_spy_back_prompt() -> str:
    """Build the shared spy-back prompt."""
    return (
        "Create a shared Spyfall spy card back illustration. "
        f"Style: {STYLE_GUIDE}. "
        "Show a playful spy character or spy symbol on a neutral abstract background. "
        "No environmental location clues. No text, no letters, no numbers, no typography. "
        "Keep the lower third calmer for later layout overlay."
    )


def build_location_template() -> str:
    """Build the reusable location prompt template."""
    return (
        "Create a shared Spyfall location illustration for: {location_name}. "
        f"Style: {STYLE_GUIDE}. "
        "Show one readable environment with 2 to 4 cartoon figures and clear props that suggest "
        "the place without overcrowding it. This location has {role_count} roles in the deck, so "
        "the scene should feel rich but still readable at card size. No text, no letters, no "
        "numbers, no typography. Keep a calm area in the lower third for later Polish title, role, "
        "and instruction overlay. Avoid busy edge detail."
    )


def build_location_prompt(location_name: str, role_count: int) -> str:
    """Build the per-location illustration prompt."""
    return build_location_template().format(
        location_name=location_name,
        role_count=role_count,
    )


def build_location_prompts(locale: dict[str, str]) -> list[dict[str, str | int]]:
    """Build prompts for every translated location in the frozen locale."""
    prompts: list[dict[str, str | int]] = []
    for location in build_location_manifest(locale):
        prompts.append(
            {
                "location_key": location.key,
                "location_name": location.location_name,
                "role_count": location.role_count,
                "prompt": build_location_prompt(location.location_name, location.role_count),
            }
        )
    return prompts


def write_text(path: Path, content: str) -> None:
    """Write a text artifact to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content + "\n", encoding="utf-8")


def write_json(path: Path, content: object) -> None:
    """Write a JSON artifact to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(content, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
