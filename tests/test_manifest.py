from pathlib import Path

from spyfall_cards.locale_snapshot import load_locale_fixture
from spyfall_cards.manifest import build_card_manifest, build_location_manifest


def test_location_manifest_contains_52_locations() -> None:
    data = load_locale_fixture(Path("tests/fixtures/spyfall_pl_PL.json"))
    manifest = build_location_manifest(data)
    assert len(manifest) == 52


def test_card_manifest_contains_all_printed_cards() -> None:
    data = load_locale_fixture(Path("tests/fixtures/spyfall_pl_PL.json"))
    manifest = build_card_manifest(data)
    assert len(manifest.normal_cards) == 439
    assert len(manifest.spy_cards) == 52
