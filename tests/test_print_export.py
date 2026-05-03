from pathlib import Path

from spyfall_cards.locale_snapshot import (
    group_location_names_by_set,
    load_locale_fixture,
    load_locale_source,
)
from spyfall_cards.manifest import build_card_manifest
from spyfall_cards.print_export import (
    build_export_sequence,
    build_interleaved_print_html,
    build_print_html,
    build_reference_a4_html,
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


def test_export_sequence_appends_special_set_after_generic_spy_tail() -> None:
    locale = load_locale_fixture(Path("tests/fixtures/spyfall_pl_PL.json"))
    manifest = build_card_manifest(locale)
    sequence = build_export_sequence(manifest)
    trailer = sequence[-24:]

    assert [item["kind"] for item in trailer[:12]] == ["spy"] * 12
    assert [item["location_name"] for item in trailer[:12]] == [""] * 12

    assert [item["kind"] for item in trailer[12:22]] == ["normal"] * 10
    assert [item["location_key"] for item in trailer[12:22]] == [
        "airplane",
        "amusement_park",
        "art_museum",
        "bank",
        "beach",
        "broadway_theater",
        "candy_factory",
        "casino",
        "cat_show",
        "cathedral",
    ]
    assert [item["role_name"] for item in trailer[12:22]] == [
        "Pasażer pierwszej klasy",
        "Operator karuzeli",
        "Sprzedawca biletów",
        "Kierowca samochodu opancerzonego",
        "Kelnerka",
        "Szatniarka",
        "Szalony Kapelusznik",
        "Barman",
        "Jury",
        "Ksiądz",
    ]

    assert [item["kind"] for item in trailer[22:]] == ["spy", "spy"]
    assert [item["location_name"] for item in trailer[22:]] == ["", ""]


def test_wrap_slot_keeps_border_crop_marks_for_empty_positions() -> None:
    slot_html = wrap_slot("", index=0)
    assert 'class="slot empty"' in slot_html
    assert slot_html.count('class="mark') == 2


def test_wrap_slot_keeps_top_edge_cut_mark_for_internal_column() -> None:
    slot_html = wrap_slot("<div>card</div>", index=1)

    assert slot_html.count('class="mark') == 1


def test_wrap_slot_skips_crop_marks_for_interior_positions() -> None:
    slot_html = wrap_slot("<div>card</div>", index=4)

    assert 'class="mark' not in slot_html


def test_build_print_html_includes_shared_autofit_script() -> None:
    html = build_print_html("Test", ['<div class="fit-line">Dom spokojnej starości</div>'])
    assert "querySelectorAll('.fit-line')" in html


def test_build_print_html_uses_break_after_without_fixed_sheet_height() -> None:
    html = build_print_html("Test", ["<div>card</div>"])
    assert "break-after: page;" in html
    assert "height: 297mm; margin: 0 auto; page-break-after: always;" not in html


def test_build_print_html_removes_sheet_grid_gaps() -> None:
    html = build_print_html("Test", ["<div>card</div>"])

    assert "grid-auto-rows: 89mm;" in html
    assert "gap: 0;" in html
    assert "margin: 15.0mm 10.5mm;" in html


def test_build_print_html_keeps_cut_marks_only_on_sheet_border() -> None:
    html = build_print_html("Test", [f"<div>card-{index}</div>" for index in range(9)])
    first_sheet = html.split("</section>", maxsplit=1)[0]

    assert first_sheet.count('class="mark') == 16


def test_build_print_html_uses_card_paper_tone_for_page_background() -> None:
    html = build_print_html("Test", ["<div>card</div>"])
    assert "background: var(--paper);" in html
    assert "background: white;" not in html


def test_build_interleaved_print_html_alternates_front_and_back_pages() -> None:
    fronts = [f"<div>front-{index}</div>" for index in range(10)]
    backs = [f"<div>back-{index}</div>" for index in range(10)]

    html = build_interleaved_print_html("Test", fronts, backs)

    assert (
        html.index("front-0") < html.index("back-0") < html.index("front-9") < html.index("back-9")
    )
    assert html.count('<section class="sheet">') == 4
    assert "front-9" in html
    assert "back-9" in html


def test_build_print_html_uses_compact_role_gap_spacing() -> None:
    html = build_print_html("Test", ["<div>card</div>"])

    assert "padding: 14px 14px 4px;" in html
    assert "padding: 1px 16px 14px;" in html
    assert ".lower .rule { margin-bottom: 12px; }" in html
    assert "padding: 2.4mm 2.8mm .75mm;" in html
    assert "padding: .4mm 2.8mm 2.4mm;" in html
    assert ".sheet .lower .rule { margin-bottom: 2.2mm; }" in html


def test_build_reference_a4_html_uses_a4_and_polish_rules_summary() -> None:
    html = build_reference_a4_html(
        [
            ("Spyfall 1", ["Autobus krajoznawczy"]),
            ("Spyfall 2", ["Dom spokojnej starości"]),
        ],
        "/assets/docs/graphics/generated/front-a-iter2/a2.png",
    )
    assert "@page { size: A4 portrait; margin: 0; }" in html
    assert "<h1>Spyfall</h1>" in html
    assert 'class="page-watermark"' in html
    assert 'class="location-grid"' in html
    assert "Spyfall 1" in html
    assert "Spyfall 2" in html
    assert "width: 210mm;" in html
    assert "height: 297mm;" in html
    assert "font-size: 10.5mm;" in html
    assert "font-size: 3.35mm;" in html
    assert "font-size: 3.45mm;" in html
    assert "W każdej rundzie wszyscy poza jednym graczem" in html
    assert "Po serii pytań gracze głosują, kto jest szpiegiem" in html
    assert "Szpieg może też w dowolnym momencie odkryć swoją kartę" in html
    assert "<li>Autobus krajoznawczy</li>" in html


def test_build_reference_a4_html_can_render_unlabeled_location_columns() -> None:
    html = build_reference_a4_html(
        [
            (None, ["Autobus krajoznawczy"]),
            (None, ["Dom spokojnej starości"]),
        ],
        "/assets/docs/graphics/generated/front-a-iter2/a2.png",
    )

    assert "Autobus krajoznawczy" in html
    assert "Dom spokojnej starości" in html
    assert html.count('<h2 class="section-k">') == 1
    assert "Spyfall 1" not in html
    assert "Spyfall 2" not in html


def test_write_print_exports_uses_generated_print_assets(tmp_path: Path) -> None:
    source_path = Path("tests/fixtures/spyfall_pl_PL.json")
    locale_source = load_locale_source(source_path)
    manifest = build_card_manifest(locale_source.locale)
    selected_sets = {
        set_name
        for location_sets in locale_source.location_sets.values()
        for set_name in location_sets
    }

    fronts_path, backs_path, interleaved_path, reference_path = write_print_exports(
        manifest,
        tmp_path,
        Path("."),
        [
            (f"Spyfall {set_name[-1]}", location_names)
            for set_name, location_names in group_location_names_by_set(
                locale_source,
                selected_sets,
            )
        ],
    )

    fronts_html = fronts_path.read_text(encoding="utf-8")
    backs_html = backs_path.read_text(encoding="utf-8")
    interleaved_html = interleaved_path.read_text(encoding="utf-8")
    reference_html = reference_path.read_text(encoding="utf-8")

    assert 'src="assets/front.jpg"' in fronts_html
    assert 'src="assets/shared-back.jpg"' in backs_html
    assert 'src="assets/locations/samolot.jpg"' in backs_html
    assert 'src="assets/front.jpg"' in interleaved_html
    assert 'src="assets/shared-back.jpg"' in interleaved_html
    assert 'src="assets/locations/samolot.jpg"' in interleaved_html
    assert interleaved_path.name == "fronts-and-backs-interleaved.html"
    assert reference_path.name == "reference-a4.html"
    assert "Spyfall 1" in reference_html
    assert "Spyfall 2" in reference_html
    assert ".png" not in fronts_html
    assert ".png" not in backs_html
    assert ".png" not in interleaved_html
    assert (tmp_path / "assets" / "front.jpg").is_file()
    assert (tmp_path / "assets" / "shared-back.jpg").is_file()
    assert (tmp_path / "assets" / "spy-art.jpg").is_file()
    assert (tmp_path / "assets" / "locations" / "samolot.jpg").is_file()
