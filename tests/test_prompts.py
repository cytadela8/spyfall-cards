from pathlib import Path

from spyfall_cards.locale_snapshot import load_locale_fixture
from spyfall_cards.prompts import (
    build_front_prompt,
    build_location_prompts,
    build_spy_back_prompt,
)


def test_front_prompt_forbids_location_clues() -> None:
    prompt = build_front_prompt()
    assert "no location clues" in prompt.lower()
    assert "no text" in prompt.lower()


def test_spy_back_prompt_forbids_environmental_clues() -> None:
    prompt = build_spy_back_prompt()
    assert "no environmental location clues" in prompt.lower()


def test_location_prompts_cover_all_locations() -> None:
    data = load_locale_fixture(Path("tests/fixtures/spyfall_pl_PL.json"))
    prompts = build_location_prompts(data)
    assert len(prompts) == 52
    assert prompts[0]["location_name"]
