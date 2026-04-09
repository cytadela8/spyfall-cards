from spyfall_cards.card_render import render_normal_card


def test_render_normal_card_uses_shorter_instruction_copy() -> None:
    html = render_normal_card(
        location="Samolot",
        role="Pilot",
        art_src="/art.jpg",
        bg_src="/bg.jpg",
    )

    assert "Pokaż, że znasz lokalizację, ale nie zdradź jej szpiegowi." in html
    assert "Przekonaj innych, że nie jesteś szpiegiem" not in html
