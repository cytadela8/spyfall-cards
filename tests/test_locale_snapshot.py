from pathlib import Path

from spyfall_cards.locale_snapshot import (
    filter_locale_by_sets,
    load_locale_fixture,
    load_locale_source,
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
