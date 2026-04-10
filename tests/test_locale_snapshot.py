from pathlib import Path

from spyfall_cards.locale_snapshot import (
    EditableLocationEntry,
    export_editable_set,
    filter_locale_by_sets,
    load_locale_fixture,
    load_locale_source,
    merge_editable_set,
    parse_editable_set_text,
    summarize_locale,
)


def test_locale_fixture_has_expected_counts() -> None:
    data = load_locale_fixture(Path("tests/fixtures/spyfall_pl_PL.json"))
    summary = summarize_locale(data)
    assert summary.location_count == 52
    assert summary.total_role_cards == 439
    assert summary.spy_cards == 104
    assert summary.total_cards == 543


def test_locale_fixture_uses_polish_spy_term() -> None:
    data = load_locale_fixture(Path("tests/fixtures/spyfall_pl_PL.json"))
    assert data["spy"] == "Szpieg"


def test_locale_source_exposes_set_metadata() -> None:
    source = load_locale_source(Path("tests/fixtures/spyfall_pl_PL.json"))
    assert source.location_sets["airplane"] == ["spyfall1"]
    assert source.location_sets["amusement_park"] == ["spyfall2"]


def test_filter_locale_by_sets_returns_only_selected_locations() -> None:
    source = load_locale_source(Path("tests/fixtures/spyfall_pl_PL.json"))

    spyfall1 = filter_locale_by_sets(source, {"spyfall1"})
    spyfall2 = filter_locale_by_sets(source, {"spyfall2"})

    assert "location.airplane" in spyfall1
    assert "location.amusement_park" not in spyfall1
    assert "location.airplane" not in spyfall2
    assert "location.amusement_park" in spyfall2
    assert spyfall1["spy"] == "Szpieg"


def test_export_editable_set_outputs_plain_text_for_spyfall1_only() -> None:
    source = load_locale_source(Path("tests/fixtures/spyfall_pl_PL.json"))

    exported = export_editable_set(source, "spyfall1")

    assert exported.startswith("# Spyfall 1 editable export")
    assert "[airplane]" in exported
    assert "location: Samolot" in exported
    assert "- Kapitan" in exported
    assert "[amusement_park]" not in exported


def test_parse_editable_set_text_reads_location_and_roles() -> None:
    parsed = parse_editable_set_text(
        """
        # comment
        [airplane]
        location: Nowy samolot
        - Nowa rola 1
        - Nowa rola 2
        - Nowa rola 3
        - Nowa rola 4
        - Nowa rola 5
        - Nowa rola 6
        - Nowa rola 7
        """
    )

    assert parsed == {
        "airplane": EditableLocationEntry(
            location_name="Nowy samolot",
            roles=[
                "Nowa rola 1",
                "Nowa rola 2",
                "Nowa rola 3",
                "Nowa rola 4",
                "Nowa rola 5",
                "Nowa rola 6",
                "Nowa rola 7",
            ],
        )
    }


def test_parse_editable_set_text_allows_expanded_role_count() -> None:
    parsed = parse_editable_set_text(
        """
        [airplane]
        location: Samolot
        - Rola 1
        - Rola 2
        - Rola 3
        - Rola 4
        - Rola 5
        - Rola 6
        - Rola 7
        - Rola 8
        - Rola 9
        - Rola 10
        """
    )

    assert len(parsed["airplane"].roles) == 10
    assert parsed["airplane"].roles[-1] == "Rola 10"


def test_parse_editable_set_text_rejects_missing_roles() -> None:
    try:
        parse_editable_set_text(
            """
            [airplane]
            location: Samolot
            """
        )
    except ValueError as exc:
        assert "airplane" in str(exc)
        assert "at least 1 role" in str(exc)
    else:
        raise AssertionError("Expected parse_editable_set_text to reject missing roles.")


def test_merge_editable_set_updates_only_selected_locale_entries() -> None:
    source = load_locale_source(Path("tests/fixtures/spyfall_pl_PL.json"))
    edits = {
        "airplane": EditableLocationEntry(
            location_name="Samolot testowy",
            roles=[
                "Rola 1",
                "Rola 2",
                "Rola 3",
                "Rola 4",
                "Rola 5",
                "Rola 6",
                "Rola 7",
            ],
        )
    }

    merged = merge_editable_set(source, "spyfall1", edits)

    assert merged.locale["location.airplane"] == "Samolot testowy"
    assert merged.locale["location.airplane.role7"] == "Rola 7"
    assert merged.locale["location.bank"] == source.locale["location.bank"]
    assert merged.locale["location.amusement_park"] == source.locale["location.amusement_park"]
    assert merged.location_sets == source.location_sets


def test_merge_editable_set_removes_stale_role_keys_when_role_count_shrinks() -> None:
    source = load_locale_source(Path("tests/fixtures/spyfall_pl_PL.json"))
    source.locale["location.airplane.role8"] = "Stara rola 8"
    edits = {
        "airplane": EditableLocationEntry(
            location_name="Samolot",
            roles=[
                "Rola 1",
                "Rola 2",
                "Rola 3",
                "Rola 4",
                "Rola 5",
                "Rola 6",
                "Rola 7",
            ],
        )
    }

    merged = merge_editable_set(source, "spyfall1", edits)

    assert "location.airplane.role8" not in merged.locale
