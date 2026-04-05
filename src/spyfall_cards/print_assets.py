"""Prepare print-sized raster assets for HTML/PDF export."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageOps

from spyfall_cards.manifest import CardManifest

CARD_WIDTH_MM = 63
CARD_HEIGHT_MM = 89
ART_WINDOW_INSET_RATIO = 0.058
ART_WINDOW_HEIGHT_RATIO = 0.535
PRINT_DPI = 300
JPEG_QUALITY = 88

DEFAULT_FRONT = Path("docs/graphics/generated/front-a-iter2/a2.png")
DEFAULT_SPY_BG = Path("docs/graphics/generated/spy-back-layout-iter2/r1.png")
DEFAULT_SPY_ART = Path("docs/graphics/generated/spy-square/spy-square-edge.png")


@dataclass(frozen=True)
class PrintAssetBundle:
    """Paths for disk-backed print assets.

    Attributes:
        front_path: Shared front artwork prepared for print export.
        shared_back_path: Shared back background prepared for print export.
        spy_art_path: Shared spy illustration prepared for print export.
        location_paths: Per-location prepared artwork keyed by location name.
    """

    front_path: Path
    shared_back_path: Path
    spy_art_path: Path
    location_paths: dict[str, Path]


def print_card_pixel_size(dpi: int = PRINT_DPI) -> tuple[int, int]:
    """Return full-card export pixels for the target print DPI.

    Args:
        dpi: Target dots per inch for print assets.

    Returns:
        A `(width, height)` tuple for full-card artwork.
    """
    return _mm_box_to_pixels(CARD_WIDTH_MM, CARD_HEIGHT_MM, dpi)


def print_art_window_pixel_size(dpi: int = PRINT_DPI) -> tuple[int, int]:
    """Return art-window export pixels for the target print DPI.

    Args:
        dpi: Target dots per inch for print assets.

    Returns:
        A `(width, height)` tuple for the cropped art window.
    """
    width_mm = CARD_WIDTH_MM * (1 - (ART_WINDOW_INSET_RATIO * 2))
    height_mm = CARD_HEIGHT_MM * ART_WINDOW_HEIGHT_RATIO
    return _mm_box_to_pixels(width_mm, height_mm, dpi)


def slugify_location(location_name: str) -> str:
    """Convert a Polish location name into the generated asset stem.

    Args:
        location_name: Human-readable Polish location name.

    Returns:
        A lowercase ASCII-ish slug used in generated filenames.
    """
    replacements = str.maketrans(
        {
            "ą": "a",
            "ć": "c",
            "ę": "e",
            "ł": "l",
            "ń": "n",
            "ó": "o",
            "ś": "s",
            "ź": "z",
            "ż": "z",
            "Ą": "a",
            "Ć": "c",
            "Ę": "e",
            "Ł": "l",
            "Ń": "n",
            "Ó": "o",
            "Ś": "s",
            "Ź": "z",
            "Ż": "z",
        }
    )
    return location_name.translate(replacements).lower().replace(" ", "-")


def resolve_location_art(repo_root: Path, location_name: str) -> Path:
    """Find the approved generated illustration for one location.

    Args:
        repo_root: Repository root for resolving graphics directories.
        location_name: Human-readable location name.

    Returns:
        Absolute or repo-relative path to the latest approved PNG.

    Raises:
        FileNotFoundError: If no generated illustration exists for the location.
    """
    slug = slugify_location(location_name)
    matches = sorted(repo_root.glob(f"docs/graphics/generated/test-batch-*-spy-style/{slug}.png"))
    if not matches:
        raise FileNotFoundError(f"Missing generated art for location: {location_name}")
    return matches[-1]


def prepare_print_assets(
    manifest: CardManifest,
    *,
    repo_root: Path,
    output_dir: Path,
) -> PrintAssetBundle:
    """Write print-sized raster variants under the export directory.

    Args:
        manifest: Card manifest used to determine required location art.
        repo_root: Repository root used to resolve source images.
        output_dir: Export directory where prepared assets will be written.

    Returns:
        A bundle of print-ready asset paths.
    """
    assets_dir = output_dir / "assets"
    locations_dir = assets_dir / "locations"
    locations_dir.mkdir(parents=True, exist_ok=True)

    front_path = assets_dir / "front.jpg"
    shared_back_path = assets_dir / "shared-back.jpg"
    spy_art_path = assets_dir / "spy-art.jpg"

    _write_fit_jpeg(repo_root / DEFAULT_FRONT, front_path, print_card_pixel_size())
    _write_fit_jpeg(repo_root / DEFAULT_SPY_BG, shared_back_path, print_card_pixel_size())
    _write_fit_jpeg(repo_root / DEFAULT_SPY_ART, spy_art_path, print_art_window_pixel_size())

    location_paths: dict[str, Path] = {}
    for location_name in sorted({card.location_name for card in manifest.normal_cards}):
        target_path = locations_dir / f"{slugify_location(location_name)}.jpg"
        source_path = resolve_location_art(repo_root, location_name)
        _write_fit_jpeg(source_path, target_path, print_art_window_pixel_size())
        location_paths[location_name] = target_path

    return PrintAssetBundle(
        front_path=front_path,
        shared_back_path=shared_back_path,
        spy_art_path=spy_art_path,
        location_paths=location_paths,
    )


def _mm_box_to_pixels(width_mm: float, height_mm: float, dpi: int) -> tuple[int, int]:
    """Convert a physical box to pixels at the target DPI."""
    width_px = round((width_mm / 25.4) * dpi)
    height_px = round((height_mm / 25.4) * dpi)
    return width_px, height_px


def _write_fit_jpeg(source_path: Path, target_path: Path, size: tuple[int, int]) -> None:
    """Write a cropped RGB JPEG sized for the final print box."""
    with Image.open(source_path) as source_image:
        fitted_image = ImageOps.fit(
            source_image.convert("RGB"),
            size,
            method=Image.Resampling.LANCZOS,
        )
        target_path.parent.mkdir(parents=True, exist_ok=True)
        fitted_image.save(
            target_path,
            format="JPEG",
            quality=JPEG_QUALITY,
            optimize=True,
            progressive=True,
        )
