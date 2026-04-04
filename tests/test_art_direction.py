from pathlib import Path

from spyfall_cards.art_direction import build_art_direction, build_production_brief
from spyfall_cards.locale_snapshot import load_locale_fixture


def test_art_direction_counts_match_full_deck() -> None:
    locale = load_locale_fixture(Path("tests/fixtures/spyfall_pl_PL.json"))
    art_direction = build_art_direction(locale)
    deck = art_direction["deck"]
    assert deck["location_count"] == 52
    assert deck["normal_role_cards"] == 439
    assert deck["spy_cards"] == 104
    assert deck["total_cards"] == 543


def test_production_brief_includes_locked_choices() -> None:
    locale = load_locale_fixture(Path("tests/fixtures/spyfall_pl_PL.json"))
    brief = build_production_brief(build_art_direction(locale))
    assert "Front: `A2`" in brief
    assert "Spy back: `A`" in brief
    assert "`Samolot`: wariant `B`" in brief
    assert "`Szpital`: wariant `A`" in brief
