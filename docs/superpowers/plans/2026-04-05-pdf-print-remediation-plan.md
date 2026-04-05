# Spyfall PDF Print Remediation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Reduce final print-PDF size for card backs from hundreds of megabytes to a sane print artifact while making print output deterministic enough that one blessed export path produces repeatable results.

**Architecture:** Keep the existing high-resolution PNG sources for art generation and browser review, but derive separate print-ready assets at actual print resolution for final export. Preserve a single HTML/CSS/JS rendering path for both preview and print, keep the existing JS autofit behavior, and add a reproducible Chromium-based PDF export step and size-reporting checks around that one renderer.

**Tech Stack:** Python 3.13, Flask, Waitress, HTML/CSS print layouts, Chromium headless PDF export, Pillow `12.1.1` if approved for raster resizing and JPEG encoding

---

## Planned File Responsibilities

- `src/spyfall_cards/print_assets.py`
  - New module for print-target pixel budgets, asset resizing, and print-asset path management.
- `src/spyfall_cards/card_render.py`
  - Keep the single shared card renderer used by both browser preview and final print export.
- `src/spyfall_cards/print_export.py`
  - Build final print HTML from print-ready assets instead of the original oversized PNGs.
- `src/spyfall_cards/pdf_export.py`
  - New module for deterministic Chromium PDF export and size-reporting.
- `src/spyfall_cards/cli.py`
  - Expose print-asset preparation and PDF export commands.
- `src/spyfall_cards/webapp.py`
  - Keep browser preview routes, but make it explicit that disk-backed print exports are the final PDF path.
- `tests/test_print_assets.py`
  - New tests for pixel-budget calculations and print-asset generation.
- `tests/test_print_export.py`
  - Extend coverage for print-only HTML behavior and asset references.
- `tests/test_webapp.py`
  - Cover any preview/export messaging changes.
- `tests/test_smoke.py`
  - Add focused CLI smoke coverage if needed.
- `README.md`
  - Document the blessed final-export flow.
- `DEV.md`
  - Document the split between review assets and print-ready assets.

## Scope Notes

- This plan is intentionally limited to the measured failure modes:
  - oversized raster assets in final backs
  - lack of a single blessed browser/PDF engine for final export
  - lack of a deterministic PDF export and validation path
- Explicit ICC profile embedding is not part of the first pass. If Firefox still renders generated PDFs incorrectly after the new print path is in place, treat color-profile normalization as a follow-up plan.

### Task 1: Lock Print Budgets In Tests

**Files:**
- Create: `tests/test_print_assets.py`
- Modify: `tests/test_print_export.py`
- Modify: `src/spyfall_cards/print_export.py`

- [ ] **Step 1: Write the failing budget tests**

```python
from spyfall_cards.print_assets import (
    print_card_pixel_size,
    print_art_window_pixel_size,
)


def test_print_card_pixel_size_targets_300_dpi() -> None:
    assert print_card_pixel_size() == (744, 1051)


def test_print_art_window_pixel_size_targets_300_dpi() -> None:
    assert print_art_window_pixel_size() == (658, 562)
```

- [ ] **Step 2: Run the new tests to verify they fail**

Run: `uv run pytest -q tests/test_print_assets.py`

Expected: FAIL with `ModuleNotFoundError` or missing symbol errors for `spyfall_cards.print_assets`

- [ ] **Step 3: Add shared print-dimension constants**

```python
PRINT_DPI = 300


def print_card_pixel_size() -> tuple[int, int]:
    return (744, 1051)


def print_art_window_pixel_size() -> tuple[int, int]:
    return (658, 562)
```

- [ ] **Step 4: Reuse existing card geometry from `print_export.py` instead of duplicating magic numbers**

Run: `uv run pytest -q tests/test_print_assets.py tests/test_print_export.py`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add tests/test_print_assets.py tests/test_print_export.py src/spyfall_cards/print_export.py src/spyfall_cards/print_assets.py
git commit -m "Add print asset size budgets"
```

### Task 2: Generate Print-Ready Asset Variants

**Files:**
- Create: `src/spyfall_cards/print_assets.py`
- Modify: `src/spyfall_cards/print_export.py`
- Modify: `src/spyfall_cards/cli.py`
- Test: `tests/test_print_assets.py`
- Test: `tests/test_print_export.py`

- [ ] **Step 1: Write the failing asset-generation tests**

```python
def test_prepare_print_assets_writes_local_variants(tmp_path: Path) -> None:
    manifest = build_card_manifest(load_locale_fixture(Path("tests/fixtures/spyfall_pl_PL.json")))
    result = prepare_print_assets(manifest, repo_root=Path("."), output_dir=tmp_path)

    assert result.front_path.name.endswith(".jpg")
    assert result.shared_back_path.name.endswith(".jpg")
    assert result.location_paths["Samolot"].suffix == ".jpg"
    assert result.location_paths["Samolot"].is_file()
```

- [ ] **Step 2: Run the targeted tests to verify they fail**

Run: `uv run pytest -q tests/test_print_assets.py::test_prepare_print_assets_writes_local_variants`

Expected: FAIL because `prepare_print_assets` does not exist

- [ ] **Step 3: Add a focused raster-prep module**

Implementation requirements:

- Pin `Pillow==12.1.1` in `pyproject.toml` if dependency approval is granted.
- Resize opaque art to the Task 1 print budgets.
- Save print variants as high-quality JPEGs because the current source PNGs are opaque RGB images.
- Keep original PNGs untouched in `docs/graphics/generated/`.
- Write generated print assets under the export directory, for example:
  - `data/generated/print/assets/front.jpg`
  - `data/generated/print/assets/shared-back.jpg`
  - `data/generated/print/assets/locations/<slug>.jpg`

Minimal interface:

```python
@dataclass(frozen=True)
class PrintAssetBundle:
    front_path: Path
    shared_back_path: Path
    spy_art_path: Path
    location_paths: dict[str, Path]


def prepare_print_assets(
    manifest: CardManifest,
    *,
    repo_root: Path,
    output_dir: Path,
) -> PrintAssetBundle:
    ...
```

- [ ] **Step 4: Update `write_print_exports()` to reference generated local print assets**

Run: `uv run pytest -q tests/test_print_assets.py tests/test_print_export.py`

Expected: PASS

- [ ] **Step 5: Add a focused CLI path for generating print pages with prepared assets**

Run: `uv run spyfall-cards build-print-pages --output-dir data/generated/print-test`

Expected: output includes:
- `data/generated/print-test/fronts.html`
- `data/generated/print-test/backs.html`
- `data/generated/print-test/assets/...`

- [ ] **Step 6: Commit**

```bash
git add pyproject.toml src/spyfall_cards/print_assets.py src/spyfall_cards/print_export.py src/spyfall_cards/cli.py tests/test_print_assets.py tests/test_print_export.py
git commit -m "Generate print-sized raster assets"
```

### Task 3: Stabilize The Single Rendering Path

**Files:**
- Modify: `src/spyfall_cards/card_render.py`
- Modify: `src/spyfall_cards/print_export.py`
- Modify: `src/spyfall_cards/webapp.py`
- Test: `tests/test_print_export.py`
- Test: `tests/test_webapp.py`

- [ ] **Step 1: Write the failing single-path tests**

```python
def test_build_print_html_keeps_shared_autofit_script() -> None:
    html = build_print_html("Test", ['<div class="fit-line">Dom spokojnej starości</div>'])
    assert "querySelectorAll('.fit-line')" in html


def test_print_and_preview_share_the_same_card_markup() -> None:
    html = build_print_html("Test", [render_normal_card(
        location="Dom spokojnej starości",
        role="Kierownik ds. wydarzeń specjalnych",
        art_src="/tmp/location.jpg",
        bg_src="/tmp/shared.jpg",
    )])
    assert 'class="vloc fit-line"' in html
    assert 'class="vrole fit-line"' in html
```

- [ ] **Step 2: Run the targeted tests to verify they fail**

Run: `uv run pytest -q tests/test_print_export.py -k print`

Expected: FAIL because the renderer contract is not yet explicitly locked to a single shared path

- [ ] **Step 3: Refactor toward one shared renderer without changing markup behavior**

Implementation requirements:

- Keep `card_autofit_script()` in the shared render path.
- Do not introduce separate print-only card components.
- If needed, refactor `build_print_html()` and preview routes so both consume the same card fragments and the same CSS/JS contract.
- Make Chromium the blessed final export engine, but keep preview HTML visually identical to what Chromium exports.

- [ ] **Step 4: Add a small regression test that preview routes still expose the shared renderer**

Run: `uv run pytest -q tests/test_print_export.py tests/test_webapp.py`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/spyfall_cards/card_render.py src/spyfall_cards/print_export.py src/spyfall_cards/webapp.py tests/test_print_export.py tests/test_webapp.py
git commit -m "Stabilize the shared rendering path"
```

### Task 4: Add Deterministic PDF Export And Budget Reporting

**Files:**
- Create: `src/spyfall_cards/pdf_export.py`
- Modify: `src/spyfall_cards/cli.py`
- Test: `tests/test_smoke.py`

- [ ] **Step 1: Write the failing CLI tests**

```python
def test_build_print_pdf_requires_chromium(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(shutil, "which", lambda _: None)
    exit_code = main(["build-print-pdf", "--input-dir", "data/generated/print"])
    assert exit_code == 1
```

- [ ] **Step 2: Run the targeted tests to verify they fail**

Run: `uv run pytest -q tests/test_smoke.py -k print_pdf`

Expected: FAIL because the command does not exist

- [ ] **Step 3: Implement a Chromium wrapper**

Implementation requirements:

- Use `shutil.which()` to locate `google-chrome`, `google-chrome-stable`, or `chromium`.
- Export:
  - `fronts.pdf`
  - `backs.pdf`
  - `reference-a5.pdf`
- Print with:

```python
[
    chrome_path,
    "--headless",
    "--disable-gpu",
    "--no-sandbox",
    "--print-to-pdf=/path/to/output.pdf",
    "/path/to/input.html",
]
```

- Capture file sizes after export and print a small report.
- Fail fast with a clear message if Chromium is unavailable.

- [ ] **Step 4: Add a simple PDF budget warning**

Suggested first-pass budgets:
- `fronts.pdf <= 10 MB`
- `backs.pdf <= 80 MB`
- `reference-a5.pdf <= 2 MB`

Run: `uv run pytest -q tests/test_smoke.py`

Expected: PASS

- [ ] **Step 5: Verify on real output**

Run:

```bash
uv run spyfall-cards build-print-pages --output-dir data/generated/print
uv run spyfall-cards build-print-pdf --input-dir data/generated/print
```

Expected:
- `data/generated/print/backs.pdf` is far smaller than the current manual export
- the command prints byte sizes for each PDF

- [ ] **Step 6: Commit**

```bash
git add src/spyfall_cards/pdf_export.py src/spyfall_cards/cli.py tests/test_smoke.py
git commit -m "Add deterministic Chromium PDF export"
```

### Task 5: Document The Blessed Print Flow

**Files:**
- Modify: `README.md`
- Modify: `DEV.md`
- Modify: `src/spyfall_cards/webapp.py`
- Test: `tests/test_webapp.py`

- [ ] **Step 1: Write the failing documentation/route tests**

```python
def test_index_page_mentions_browser_preview_vs_final_export() -> None:
    app = create_app(Path("tests/fixtures/spyfall_pl_PL.json"))
    client = app.test_client()
    response = client.get("/")
    html = response.get_data(as_text=True)
    assert "preview" in html.lower()
    assert "build-print-pages" in html
```

- [ ] **Step 2: Run the targeted test to verify it fails**

Run: `uv run pytest -q tests/test_webapp.py::test_index_page_mentions_browser_preview_vs_final_export`

Expected: FAIL because the route text does not describe a final-export path

- [ ] **Step 3: Update user-facing docs**

README changes:
- Document the new final-export sequence:

```bash
uv run spyfall-cards build-print-pages --output-dir data/generated/print
uv run spyfall-cards build-print-pdf --input-dir data/generated/print
```

- State clearly that Firefox is not the reference PDF viewer for print QA.
- State that the web server preview and the final PDF export use the same renderer, with Chromium as the blessed export engine.

DEV changes:
- Add the `print_assets.py` and `pdf_export.py` responsibilities.
- Document the split between:
  - original creative assets
  - prepared print assets
  - exported PDFs

- [ ] **Step 4: Add a brief preview/final-export note to the index page**

Run: `uv run pytest -q tests/test_webapp.py`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add README.md DEV.md src/spyfall_cards/webapp.py tests/test_webapp.py
git commit -m "Document the final print export workflow"
```

## Final Verification

- [ ] Run focused tests:

```bash
uv run pytest -q tests/test_print_assets.py tests/test_print_export.py tests/test_webapp.py tests/test_smoke.py
```

Expected: PASS

- [ ] Run lint:

```bash
uv run ruff check .
```

Expected: PASS with no warnings

- [ ] Run format check:

```bash
uv run ruff format --check .
```

Expected: PASS

- [ ] Run type check:

```bash
uv run ty check
```

Expected: PASS

- [ ] Run end-to-end export:

```bash
uv run spyfall-cards build-print-pages --output-dir data/generated/print
uv run spyfall-cards build-print-pdf --input-dir data/generated/print
```

Expected:
- `backs.pdf` is materially smaller than the current manual browser export
- `fronts.pdf` stays near the current small size
- exported PDFs render consistently in the blessed Chromium path

## Manual QA Checklist

- [ ] Open `data/generated/print/backs.html` in Chromium and export once through the new CLI path.
- [ ] Compare `backs.pdf` size against the old manual export.
- [ ] Confirm long location names and role names stay within the card frame without JS fitting.
- [ ] Open the resulting PDF in Firefox only as a secondary viewer, not as the source of truth.
- [ ] If Firefox still shows visible color drift on the generated PDF, write a follow-up plan for explicit sRGB/ICC normalization instead of extending this implementation mid-stream.
