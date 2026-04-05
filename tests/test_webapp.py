from pathlib import Path

from spyfall_cards.webapp import create_app


def test_index_page_exposes_set_checkboxes_and_links() -> None:
    app = create_app(Path("tests/fixtures/spyfall_pl_PL.json"))
    client = app.test_client()

    response = client.get("/")

    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert 'value="spyfall1"' in html
    assert 'value="spyfall2"' in html
    assert '/print/fronts' in html
    assert '/print/backs' in html
    assert '/print/reference-a5' in html


def test_print_route_filters_to_requested_set() -> None:
    app = create_app(Path("tests/fixtures/spyfall_pl_PL.json"))
    client = app.test_client()

    response = client.get("/print/backs?set=spyfall1")

    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Samolot" in html
    assert "Park Rozrywki" not in html


def test_invalid_set_is_rejected() -> None:
    app = create_app(Path("tests/fixtures/spyfall_pl_PL.json"))
    client = app.test_client()

    response = client.get("/print/fronts?set=unknown")

    assert response.status_code == 400
