from spyfall_cards.review_pages import build_front_review_html, build_pilot_review_html


def test_front_review_page_contains_three_options() -> None:
    html = build_front_review_html(["front-a.png", "front-b.png", "front-c.png"])
    assert html.count('data-choice="') == 3


def test_pilot_review_page_lists_requested_locations() -> None:
    html = build_pilot_review_html(
        {
            "Samolot": ["samolot-a.png", "samolot-b.png"],
            "Kasyno": ["kasyno-a.png", "kasyno-b.png"],
        }
    )
    assert "Samolot" in html
    assert "Kasyno" in html
