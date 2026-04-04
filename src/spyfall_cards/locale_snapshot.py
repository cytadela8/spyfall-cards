"""Load and validate the official Polish Spyfall locale."""

from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass
from pathlib import Path

LOCALE_URL = "https://spyfall.adrianocola.com/i18n/pl-PL.json"


@dataclass(frozen=True)
class LocaleSummary:
    """Aggregate counts derived from the locale file."""

    location_count: int
    total_role_cards: int
    spy_cards: int
    total_cards: int


def load_locale_fixture(path: Path) -> dict[str, str]:
    """Load a locale JSON file from disk."""
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    return _validate_locale_map(data, source=str(path))


def fetch_live_locale(url: str = LOCALE_URL) -> dict[str, str]:
    """Fetch the locale JSON from the live Spyfall site."""
    with urllib.request.urlopen(url) as response:
        data = json.load(response)
    return _validate_locale_map(data, source=url)


def write_locale_snapshot(data: dict[str, str], path: Path) -> None:
    """Write a normalized locale snapshot to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2, sort_keys=True)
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


def _is_location_key(key: str) -> bool:
    return key.startswith("location.") and key.count(".") == 1


def _is_role_key(key: str) -> bool:
    if not key.startswith("location."):
        return False
    parts = key.split(".")
    return len(parts) == 3 and parts[2].startswith("role")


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
