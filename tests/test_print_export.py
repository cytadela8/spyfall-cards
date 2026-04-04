from spyfall_cards.print_export import paginate_cards


def test_paginate_cards_uses_nine_cards_per_page() -> None:
    pages = paginate_cards(list(range(20)), page_size=9)
    assert len(pages) == 3
    assert pages[0] == list(range(9))
    assert pages[1] == list(range(9, 18))
    assert pages[2] == [18, 19]
