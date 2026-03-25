"""Generate Nano Banana prompt artifacts for Spyfall card illustrations."""

from __future__ import annotations

import json
from pathlib import Path

from spyfall_cards.manifest import build_location_manifest

STYLE_GUIDE = (
    "bright cartoon board-game illustration, flat 2D print-first artwork, thick outlines, "
    "simplified shapes, limited high-contrast palette, clean focal point, clear silhouette, "
    "print-friendly composition, no gradients, no glossy effects, no faux-3D shading, "
    "no beveled icon look"
)


def build_front_prompt() -> str:
    """Build the shared card-front prompt."""
    return (
        "Create a shared Spyfall card front illustration. "
        f"Style: {STYLE_GUIDE}. "
        "Create original vector-like illustration art for offset printing, not a photographed card "
        "and not a realistic object mockup. Centered spy-emblem composition, playful secrecy mood, "
        "strong symmetry, bold simple shapes, very restrained background, and a design that reads "
        "clearly when printed small. No location clues. No text, no letters, no numbers, no "
        "typography. Do not simulate a physical card, table, shadow, paper sheet, or camera shot. "
        "Leave generous clean space near the edges for later crop safety."
    )


def build_spy_back_prompt() -> str:
    """Build the shared spy-back prompt."""
    return (
        "Create a shared Spyfall spy card back illustration. "
        f"Style: {STYLE_GUIDE}. "
        "Create original illustration art for printing, not a photographed card and not a "
        "realistic object. Show a playful spy character or spy symbol on a restrained abstract "
        "background. "
        "No environmental location clues. No text, no letters, no numbers, no typography. Keep the "
        "lower third calmer for later layout overlay. Do not simulate a physical card, table, "
        "drop shadow, paper sheet, or camera shot."
    )


def build_location_template() -> str:
    """Build the reusable location prompt template."""
    return (
        "Create a standalone square Spyfall location scene for: {location_name}. "
        f"Style: {STYLE_GUIDE}. "
        "Show one readable environment with 2 to 4 cartoon figures and clear props that suggest "
        "the place without overcrowding it. This location has {role_count} roles in the deck, so "
        "the scene should feel rich but still readable at card size. Use a true 1:1 square "
        "composition and make the whole image continuous edge-to-edge artwork. No text, no "
        "letters, no numbers, no typography. No frame, no border, no ornament, no label area, "
        "no caption space, and no empty text box. Create clean original illustration art for "
        "printing, not a physical card mockup or a realistic painted scene. Avoid busy edge "
        "detail, glossy highlights, and pseudo-3D emblem styling."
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
