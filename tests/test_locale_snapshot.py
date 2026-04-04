from pathlib import Path

from spyfall_cards.locale_snapshot import load_locale_fixture, summarize_locale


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
