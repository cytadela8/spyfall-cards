from pathlib import Path

from PIL import Image

from spyfall_cards.locale_snapshot import load_locale_fixture
from spyfall_cards.manifest import build_card_manifest
from spyfall_cards.print_assets import (
    prepare_print_assets,
    print_art_window_pixel_size,
    print_card_pixel_size,
)


def test_print_card_pixel_size_targets_300_dpi() -> None:
    assert print_card_pixel_size() == (744, 1051)


def test_print_art_window_pixel_size_targets_300_dpi() -> None:
    assert print_art_window_pixel_size() == (658, 562)


def test_prepare_print_assets_writes_local_variants(tmp_path: Path) -> None:
    locale = load_locale_fixture(Path("tests/fixtures/spyfall_pl_PL.json"))
    manifest = build_card_manifest(locale)

    result = prepare_print_assets(manifest, repo_root=Path("."), output_dir=tmp_path)

    assert result.front_path.name == "front.jpg"
    assert result.shared_back_path.name == "shared-back.jpg"
    assert result.spy_art_path.name == "spy-art.jpg"
    assert result.location_paths["Samolot"].name == "samolot.jpg"
    assert result.front_path.is_file()
    assert result.shared_back_path.is_file()
    assert result.spy_art_path.is_file()
    assert result.location_paths["Samolot"].is_file()

    with Image.open(result.front_path) as image:
        assert image.size == print_card_pixel_size()
        assert image.format == "JPEG"

    with Image.open(result.shared_back_path) as image:
        assert image.size == print_card_pixel_size()
        assert image.format == "JPEG"

    with Image.open(result.spy_art_path) as image:
        assert image.size == print_art_window_pixel_size()
        assert image.format == "JPEG"

    with Image.open(result.location_paths["Samolot"]) as image:
        assert image.size == print_art_window_pixel_size()
        assert image.format == "JPEG"

    assert Path("docs/graphics/generated/front-a-iter2/a2.png").suffix == ".png"
    assert Path("docs/graphics/generated/spy-back-layout-iter2/r1.png").suffix == ".png"
