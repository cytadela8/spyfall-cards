import re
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
    assert "/print/fronts" in html
    assert "/print/backs" in html
    assert "/print/fronts-and-backs-interleaved" in html
    assert "/print/reference-a4" in html
    assert "/print/reference-a4-selected-locations" in html
    assert 'name="location"' in html
    assert 'value="airplane"' in html
    assert 'value="amusement_park"' in html


def test_print_route_filters_to_requested_set() -> None:
    app = create_app(Path("tests/fixtures/spyfall_pl_PL.json"))
    client = app.test_client()

    response = client.get("/print/backs?set=spyfall1")

    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Samolot" in html
    assert "Park Rozrywki" not in html


def test_reference_route_renders_only_requested_set_columns() -> None:
    app = create_app(Path("tests/fixtures/spyfall_pl_PL.json"))
    client = app.test_client()

    response = client.get("/print/reference-a4?set=spyfall1")

    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Spyfall 1" in html
    assert "Spyfall 2" not in html
    assert "Samolot" in html
    assert "Park Rozrywki" not in html
    assert 'class="location-grid"' in html
    assert "@page { size: A4 portrait; margin: 0; }" in html


def test_selected_locations_reference_route_omits_set_labels() -> None:
    app = create_app(Path("tests/fixtures/spyfall_pl_PL.json"))
    client = app.test_client()

    response = client.get(
        "/print/reference-a4-selected-locations?location=airplane&location=amusement_park"
    )

    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Samolot" in html
    assert "Park Rozrywki" in html
    assert "Spyfall 1" not in html
    assert "Spyfall 2" not in html
    assert 'class="location-grid"' in html
    assert "@page { size: A4 portrait; margin: 0; }" in html


def test_print_routes_use_prepared_jpeg_assets() -> None:
    app = create_app(Path("tests/fixtures/spyfall_pl_PL.json"))
    client = app.test_client()

    response = client.get("/print/backs?set=spyfall1")

    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert ".jpg" in html
    assert ".png" not in html

    match = re.search(r'src="(?P<path>/prepared-assets/[^"]+shared-back\.jpg)"', html)
    assert match is not None

    asset_response = client.get(match.group("path"))

    assert asset_response.status_code == 200
    assert asset_response.mimetype == "image/jpeg"


def test_interleaved_print_route_alternates_front_and_back_pages() -> None:
    app = create_app(Path("tests/fixtures/spyfall_pl_PL.json"))
    client = app.test_client()

    response = client.get("/print/fronts-and-backs-interleaved?set=spyfall1")

    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert ".jpg" in html
    assert ".png" not in html
    assert html.index("assets/front.jpg") < html.index("assets/shared-back.jpg")
    assert "Samolot" in html
    assert html.count('<section class="sheet">') % 2 == 0


def test_invalid_set_is_rejected() -> None:
    app = create_app(Path("tests/fixtures/spyfall_pl_PL.json"))
    client = app.test_client()

    response = client.get("/print/fronts?set=unknown")

    assert response.status_code == 400


def test_invalid_location_is_rejected_for_selected_locations_reference() -> None:
    app = create_app(Path("tests/fixtures/spyfall_pl_PL.json"))
    client = app.test_client()

    response = client.get("/print/reference-a4-selected-locations?location=unknown")

    assert response.status_code == 400
