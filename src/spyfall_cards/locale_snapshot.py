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


@dataclass(frozen=True)
class EditableLocationEntry:
    """Editable translated text for a single exported location."""

    location_name: str
    roles: list[str]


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
    write_locale_source(
        LocaleSource(locale=data, location_sets=_derive_location_sets(data)),
        path,
    )


def write_locale_source(source: LocaleSource, path: Path) -> None:
    """Write the structured locale source to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "locale": source.locale,
        "location_sets": source.location_sets,
    }
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2, sort_keys=True)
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


def group_location_names_by_set(
    source: LocaleSource,
    selected_sets: set[str],
) -> list[tuple[str, list[str]]]:
    """Return translated location names grouped by set for the selected filter."""
    set_order = (
        sorted(selected_sets) if selected_sets else _available_set_names(source.location_sets)
    )
    grouped_names = {set_name: [] for set_name in set_order}

    for location_key, set_names in source.location_sets.items():
        location_name = source.locale[f"location.{location_key}"]
        for set_name in set_names:
            if set_name in grouped_names:
                grouped_names[set_name].append(location_name)

    return [
        (set_name, sorted(location_names))
        for set_name, location_names in grouped_names.items()
        if location_names
    ]


def export_editable_set(source: LocaleSource, set_name: str) -> str:
    """Export one location set to a deterministic plain-text editing format."""
    location_keys = _location_keys_for_set(source, set_name)
    display_name = _display_name_for_set(set_name)
    lines = [
        f"# {display_name} editable export",
        "# Edit only the location name and role lines.",
        "# Do not change the [location_key] headers.",
        "",
    ]
    for index, location_key in enumerate(location_keys):
        lines.append(f"[{location_key}]")
        lines.append(f"location: {source.locale[f'location.{location_key}']}")
        for role_name in _roles_for_location(source.locale, location_key):
            lines.append(f"- {role_name}")
        if index != len(location_keys) - 1:
            lines.append("")
    return "\n".join(lines) + "\n"


def parse_editable_set_text(
    text: str,
    *,
    expected_role_count: int | None = None,
) -> dict[str, EditableLocationEntry]:
    """Parse a plain-text editable export file."""
    parsed: dict[str, EditableLocationEntry] = {}
    current_key: str | None = None
    current_location_name: str | None = None
    current_roles: list[str] = []

    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("[") and line.endswith("]"):
            if current_key is not None:
                _store_editable_entry(
                    parsed,
                    current_key,
                    current_location_name,
                    current_roles,
                    expected_role_count,
                )
            current_key = line[1:-1].strip()
            if not current_key:
                raise ValueError(f"Line {line_number}: location header cannot be empty.")
            current_location_name = None
            current_roles = []
            continue
        if current_key is None:
            raise ValueError(f"Line {line_number}: expected [location_key] header before content.")
        if line.startswith("location:"):
            current_location_name = _parse_location_line(
                line,
                line_number=line_number,
                location_key=current_key,
                current_location_name=current_location_name,
            )
            continue
        if line.startswith("- "):
            role_name = line[2:].strip()
            if not role_name:
                raise ValueError(
                    f"Line {line_number}: role line for {current_key} cannot be empty."
                )
            current_roles.append(role_name)
            continue
        raise ValueError(
            f"Line {line_number}: unsupported line format for {current_key}: {line!r}."
        )

    if current_key is not None:
        _store_editable_entry(
            parsed,
            current_key,
            current_location_name,
            current_roles,
            expected_role_count,
        )

    return parsed


def merge_editable_set(
    source: LocaleSource,
    set_name: str,
    edits: dict[str, EditableLocationEntry],
) -> LocaleSource:
    """Merge editable text back into the structured locale source."""
    expected_keys = set(_location_keys_for_set(source, set_name))
    unknown_keys = set(edits) - expected_keys
    if unknown_keys:
        unknown_list = ", ".join(sorted(unknown_keys))
        raise ValueError(f"Unknown {set_name} location keys in edited file: {unknown_list}.")

    locale = dict(source.locale)
    for location_key, edit in edits.items():
        for key in list(locale):
            if _is_role_key(key) and key.startswith(f"location.{location_key}."):
                del locale[key]
        locale[f"location.{location_key}"] = edit.location_name
        for index, role_name in enumerate(edit.roles, start=1):
            locale[f"location.{location_key}.role{index}"] = role_name

    return LocaleSource(locale=locale, location_sets=dict(source.location_sets))


def validate_complete_editable_set(
    source: LocaleSource,
    set_name: str,
    edits: dict[str, EditableLocationEntry],
) -> None:
    """Ensure an edited file covers every location in the selected set exactly once."""
    expected_keys = set(_location_keys_for_set(source, set_name))
    missing_keys = expected_keys - set(edits)
    if missing_keys:
        missing_list = ", ".join(sorted(missing_keys))
        raise ValueError(f"Edited file is missing {set_name} locations: {missing_list}.")


def _is_location_key(key: str) -> bool:
    return key.startswith("location.") and key.count(".") == 1


def _is_role_key(key: str) -> bool:
    if not key.startswith("location."):
        return False
    parts = key.split(".")
    return len(parts) == 3 and parts[2].startswith("role")


def _display_name_for_set(set_name: str) -> str:
    if set_name == "spyfall1":
        return "Spyfall 1"
    if set_name == "spyfall2":
        return "Spyfall 2"
    return set_name


def _location_keys(locale: dict[str, str]) -> list[str]:
    keys: list[str] = []
    for key in locale:
        if _is_location_key(key):
            keys.append(key.removeprefix("location."))
    return sorted(keys)


def _available_set_names(location_sets: dict[str, list[str]]) -> list[str]:
    return sorted({set_name for values in location_sets.values() for set_name in values})


def _location_keys_for_set(source: LocaleSource, set_name: str) -> list[str]:
    keys = [
        location_key
        for location_key, set_names in source.location_sets.items()
        if set_name in set_names
    ]
    if not keys:
        raise ValueError(f"No locations found for set {set_name!r}.")
    return sorted(keys)


def _parse_location_line(
    line: str,
    *,
    line_number: int,
    location_key: str,
    current_location_name: str | None,
) -> str:
    if current_location_name is not None:
        raise ValueError(f"Line {line_number}: duplicate location line for {location_key}.")
    location_name = line.removeprefix("location:").strip()
    if not location_name:
        raise ValueError(f"Line {line_number}: location name for {location_key} cannot be empty.")
    return location_name


def _store_editable_entry(
    parsed: dict[str, EditableLocationEntry],
    location_key: str,
    location_name: str | None,
    roles: list[str],
    expected_role_count: int | None,
) -> None:
    if location_key in parsed:
        raise ValueError(f"Duplicate location section for {location_key}.")
    if location_name is None:
        raise ValueError(f"Location {location_key} is missing a location: line.")
    if not roles:
        raise ValueError(f"Location {location_key} must contain at least 1 role.")
    if expected_role_count is not None and len(roles) != expected_role_count:
        raise ValueError(
            f"Location {location_key} must contain exactly {expected_role_count} roles; found "
            f"{len(roles)}."
        )
    parsed[location_key] = EditableLocationEntry(
        location_name=location_name,
        roles=list(roles),
    )


def _roles_for_location(locale: dict[str, str], location_key: str) -> list[str]:
    roles: list[str] = []
    for index in range(1, 11):
        key = f"location.{location_key}.role{index}"
        if key in locale:
            roles.append(locale[key])
    return roles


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
