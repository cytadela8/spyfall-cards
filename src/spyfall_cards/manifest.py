"""Generate deterministic card manifests from the locale snapshot."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, is_dataclass
from pathlib import Path
from typing import Any, cast


@dataclass(frozen=True)
class LocationEntry:
    """A location and its role metadata."""

    key: str
    location_name: str
    roles: list[str]
    role_count: int
    illustration_filename: str


@dataclass(frozen=True)
class NormalCardEntry:
    """A normal role card in the final printed deck."""

    location_key: str
    location_name: str
    role_key: str
    role_name: str
    illustration_filename: str
    front_filename: str


@dataclass(frozen=True)
class SpyCardEntry:
    """A spy card in the final printed deck."""

    location_key: str
    location_name: str
    spy_back_filename: str
    front_filename: str


@dataclass(frozen=True)
class CardManifest:
    """The full deck split into normal and spy cards."""

    normal_cards: list[NormalCardEntry]
    spy_cards: list[SpyCardEntry]


def build_location_manifest(locale: dict[str, str]) -> list[LocationEntry]:
    """Build a normalized manifest of translated locations and roles."""
    entries: list[LocationEntry] = []

    for key in sorted(_location_keys(locale)):
        location_name = locale[f"location.{key}"]
        roles = _roles_for_location(locale, key)
        entries.append(
            LocationEntry(
                key=key,
                location_name=location_name,
                roles=roles,
                role_count=len(roles),
                illustration_filename=f"{key}.png",
            )
        )

    return entries


def build_card_manifest(locale: dict[str, str]) -> CardManifest:
    """Build the full printed deck manifest."""
    normal_cards: list[NormalCardEntry] = []
    spy_cards: list[SpyCardEntry] = []

    for location in build_location_manifest(locale):
        for index, role_name in enumerate(location.roles, start=1):
            normal_cards.append(
                NormalCardEntry(
                    location_key=location.key,
                    location_name=location.location_name,
                    role_key=f"role{index}",
                    role_name=role_name,
                    illustration_filename=location.illustration_filename,
                    front_filename="front.png",
                )
            )

        spy_cards.append(
            SpyCardEntry(
                location_key=location.key,
                location_name=location.location_name,
                spy_back_filename="spy_back.png",
                front_filename="front.png",
            )
        )
        spy_cards.append(
            SpyCardEntry(
                location_key=location.key,
                location_name=location.location_name,
                spy_back_filename="spy_back.png",
                front_filename="front.png",
            )
        )

    return CardManifest(normal_cards=normal_cards, spy_cards=spy_cards)


def write_manifest_json(obj: object, path: Path) -> None:
    """Write manifest data to disk as pretty JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(_serialize(obj), handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def _serialize(obj: object) -> object:
    if is_dataclass(obj) and not isinstance(obj, type):
        return asdict(cast(Any, obj))
    if isinstance(obj, list):
        return [_serialize(item) for item in obj]
    return obj


def _location_keys(locale: dict[str, str]) -> list[str]:
    keys: list[str] = []
    for key in locale:
        if key.startswith("location.") and key.count(".") == 1:
            keys.append(key.removeprefix("location."))
    return keys


def _roles_for_location(locale: dict[str, str], location_key: str) -> list[str]:
    roles: list[str] = []
    for index in range(1, 11):
        key = f"location.{location_key}.role{index}"
        if key in locale:
            roles.append(locale[key])
    return roles
