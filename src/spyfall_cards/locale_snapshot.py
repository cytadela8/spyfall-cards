"""Load and validate the official Polish Spyfall locale."""

from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import cast

LOCALE_URL = "https://spyfall.adrianocola.com/i18n/pl-PL.json"


@dataclass(frozen=True)
class LocaleSummary:
    """Aggregate counts derived from the locale file."""

    location_count: int
    total_role_cards: int
    spy_cards: int
    total_cards: int


@dataclass(frozen=True)
class LocaleSource:
    """Structured locale source with explicit location-set membership."""

    locale: dict[str, str]
    location_sets: dict[str, list[str]]


def load_locale_fixture(path: Path) -> dict[str, str]:
    """Load a locale JSON file from disk."""
    return load_locale_source(path).locale


def load_locale_source(path: Path) -> LocaleSource:
    """Load the structured locale source from disk."""
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    return _validate_locale_source(data, source=str(path))


def fetch_live_locale(url: str = LOCALE_URL) -> dict[str, str]:
    """Fetch the locale JSON from the live Spyfall site."""
    with urllib.request.urlopen(url) as response:
        data = json.load(response)
    return _validate_locale_map(data, source=url)


def write_locale_snapshot(data: dict[str, str], path: Path) -> None:
    """Write a normalized locale snapshot to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    source = {
        "locale": data,
        "location_sets": _derive_location_sets(data),
    }
    with path.open("w", encoding="utf-8") as handle:
        json.dump(source, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")


def summarize_locale(data: dict[str, str]) -> LocaleSummary:
    """Summarize location and role counts for the locale."""
    location_count = 0
    total_role_cards = 0

    for key in data:
        if _is_location_key(key):
            location_count += 1
        elif _is_role_key(key):
            total_role_cards += 1

    spy_cards = location_count * 2
    return LocaleSummary(
        location_count=location_count,
        total_role_cards=total_role_cards,
        spy_cards=spy_cards,
        total_cards=total_role_cards + spy_cards,
    )


def validate_expected_summary(summary: LocaleSummary) -> None:
    """Raise when the locale no longer matches the approved deck shape."""
    if summary.location_count != 52:
        raise ValueError(f"Expected 52 locations, found {summary.location_count}.")
    if summary.total_role_cards != 439:
        raise ValueError(f"Expected 439 role cards, found {summary.total_role_cards}.")
    if summary.spy_cards != 104:
        raise ValueError(f"Expected 104 spy cards, found {summary.spy_cards}.")
    if summary.total_cards != 543:
        raise ValueError(f"Expected 543 total cards, found {summary.total_cards}.")


def filter_locale_by_sets(source: LocaleSource, selected_sets: set[str]) -> dict[str, str]:
    """Return a locale map filtered to the requested location sets."""
    if not selected_sets:
        return dict(source.locale)

    allowed_locations = {
        location_key
        for location_key, sets in source.location_sets.items()
        if any(item in selected_sets for item in sets)
    }

    filtered: dict[str, str] = {}
    for key, value in source.locale.items():
        if key.startswith("interface.") or key == "spy":
            filtered[key] = value
            continue
        if not key.startswith("location."):
            filtered[key] = value
            continue
        parts = key.split(".")
        if len(parts) >= 2 and parts[1] in allowed_locations:
            filtered[key] = value

    return filtered


def _is_location_key(key: str) -> bool:
    return key.startswith("location.") and key.count(".") == 1


def _is_role_key(key: str) -> bool:
    if not key.startswith("location."):
        return False
    parts = key.split(".")
    return len(parts) == 3 and parts[2].startswith("role")


def _location_keys(locale: dict[str, str]) -> list[str]:
    keys: list[str] = []
    for key in locale:
        if _is_location_key(key):
            keys.append(key.removeprefix("location."))
    return sorted(keys)


def _validate_locale_map(data: object, *, source: str) -> dict[str, str]:
    if not isinstance(data, dict):
        raise TypeError(f"Expected locale JSON object from {source}, got {type(data).__name__}.")

    locale: dict[str, str] = {}
    for key, value in data.items():
        if not isinstance(key, str):
            raise TypeError(f"Expected string locale key in {source}, got {type(key).__name__}.")
        if not isinstance(value, str):
            raise TypeError(
                f"Expected string value for locale key {key!r} in {source}, got "
                f"{type(value).__name__}."
            )
        locale[key] = value

    return locale


def _validate_locale_source(data: object, *, source: str) -> LocaleSource:
    if not isinstance(data, dict):
        raise TypeError(
            f"Expected locale source JSON object from {source}, got {type(data).__name__}."
        )

    raw_source = cast(dict[str, object], data)
    locale = _validate_locale_map(raw_source.get("locale"), source=source)
    location_sets = _validate_location_sets(
        raw_source.get("location_sets"),
        source=source,
        locale=locale,
    )
    return LocaleSource(locale=locale, location_sets=location_sets)


def _validate_location_sets(
    data: object,
    *,
    source: str,
    locale: dict[str, str],
) -> dict[str, list[str]]:
    if not isinstance(data, dict):
        raise TypeError(f"Expected location_sets object in {source}, got {type(data).__name__}.")

    raw_sets_map = cast(dict[str, object], data)
    location_keys = _location_keys(locale)
    location_sets: dict[str, list[str]] = {}
    for key in location_keys:
        raw_sets = raw_sets_map.get(key)
        if (
            not isinstance(raw_sets, list)
            or not raw_sets
            or not all(isinstance(item, str) for item in raw_sets)
        ):
            raise TypeError(f"Expected non-empty string list for location set {key!r} in {source}.")
        location_sets[key] = sorted(set(cast(list[str], raw_sets)))

    missing = set(raw_sets_map) - set(location_keys)
    if missing:
        missing_list = ", ".join(sorted(missing))
        raise ValueError(f"Unknown location set keys in {source}: {missing_list}.")

    return location_sets


def _derive_location_sets(locale: dict[str, str]) -> dict[str, list[str]]:
    location_sets: dict[str, list[str]] = {}
    for location_key in _location_keys(locale):
        role_count = 0
        for index in range(1, 11):
            if f"location.{location_key}.role{index}" in locale:
                role_count += 1
        if role_count == 7:
            location_sets[location_key] = ["spyfall1"]
            continue
        if role_count == 10:
            location_sets[location_key] = ["spyfall2"]
            continue
        raise ValueError(
            f"Cannot derive Spyfall set for {location_key!r}: expected 7 or 10 roles, found "
            f"{role_count}."
        )

    return location_sets
