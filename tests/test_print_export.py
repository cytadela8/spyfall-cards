from pathlib import Path

from spyfall_cards.locale_snapshot import load_locale_fixture
from spyfall_cards.manifest import build_card_manifest
from spyfall_cards.print_export import (
    build_export_sequence,
    build_print_html,
    build_reference_a5_html,
    paginate_cards,
    wrap_slot,
    write_print_exports,
)


def test_paginate_cards_uses_nine_cards_per_page() -> None:
    pages = paginate_cards(list(range(20)), page_size=9)
    assert len(pages) == 3
    assert pages[0] == list(range(9))
    assert pages[1] == list(range(9, 18))
    assert pages[2] == [18, 19]


def test_export_sequence_inserts_two_spies_after_each_location() -> None:
    locale = load_locale_fixture(Path("tests/fixtures/spyfall_pl_PL.json"))
    manifest = build_card_manifest(locale)
    sequence = build_export_sequence(manifest)
    first_location = sequence[:9]

    assert [item["kind"] for item in first_location] == [
        "normal",
        "normal",
        "normal",
        "normal",
        "normal",
        "normal",
        "normal",
        "spy",
        "spy",
    ]
    assert all(item["location_name"] == "Samolot" for item in first_location)


def test_wrap_slot_keeps_crop_marks_for_empty_positions() -> None:
    slot_html = wrap_slot("")
    assert 'class="slot empty"' in slot_html
    assert slot_html.count('class="mark') == 8


def test_build_print_html_includes_shared_autofit_script() -> None:
    html = build_print_html("Test", ['<div class="fit-line">Dom spokojnej starości</div>'])
    assert "querySelectorAll('.fit-line')" in html


def test_build_print_html_uses_break_after_without_fixed_sheet_height() -> None:
    html = build_print_html("Test", ["<div>card</div>"])
    assert "break-after: page;" in html
    assert "height: 297mm; margin: 0 auto; page-break-after: always;" not in html


def test_build_print_html_uses_card_paper_tone_for_page_background() -> None:
    html = build_print_html("Test", ["<div>card</div>"])
    assert "background: var(--paper);" in html
    assert "background: white;" not in html


def test_build_reference_a5_html_uses_a5_and_placeholder_rules() -> None:
    html = build_reference_a5_html(
        ["Dom spokojnej starości", "Autobus krajoznawczy"],
        "/assets/docs/graphics/generated/front-a-iter2/a2.png",
    )
    assert "@page { size: A5 portrait; margin: 0; }" in html
    assert "<h1>Spyfall</h1>" in html
    assert 'class="page-watermark"' in html
    assert "Lorem ipsum dolor sit amet" in html
    assert "<li>Autobus krajoznawczy</li>" in html


def test_write_print_exports_uses_generated_print_assets(tmp_path: Path) -> None:
    locale = load_locale_fixture(Path("tests/fixtures/spyfall_pl_PL.json"))
    manifest = build_card_manifest(locale)

    fronts_path, backs_path, _ = write_print_exports(manifest, tmp_path, Path("."))

    fronts_html = fronts_path.read_text(encoding="utf-8")
    backs_html = backs_path.read_text(encoding="utf-8")

    assert 'src="assets/front.jpg"' in fronts_html
    assert 'src="assets/shared-back.jpg"' in backs_html
    assert 'src="assets/locations/samolot.jpg"' in backs_html
    assert ".png" not in fronts_html
    assert ".png" not in backs_html
    assert (tmp_path / "assets" / "front.jpg").is_file()
    assert (tmp_path / "assets" / "shared-back.jpg").is_file()
    assert (tmp_path / "assets" / "spy-art.jpg").is_file()
    assert (tmp_path / "assets" / "locations" / "samolot.jpg").is_file()
