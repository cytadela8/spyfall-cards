# Spyfall Card Assets Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a small asset-preparation toolkit that freezes the official Polish Spyfall data, generates the full card manifest and Nano Banana 2 prompt library, and uses browser-based visual checkpoints before any full illustration rollout.

**Architecture:** Use a minimal Python 3.13 package to normalize the live `pl-PL` locale into deterministic card data, then derive prompt artifacts and browser-review screens from that normalized source. Keep image generation separate from text/layout so the illustrations remain reusable and the Polish labels stay editable and print-safe.

**Tech Stack:** Python 3.13, `uv`, `pytest`, `ruff`, `ty`, Markdown, JSON, HTML, `infsh` (Nano Banana 2 CLI), browser companion

---

## File Structure

### Files To Create

- `pyproject.toml`
- `README.md`
- `DEV.md`
- `src/spyfall_cards/__init__.py`
- `src/spyfall_cards/cli.py`
- `src/spyfall_cards/locale_snapshot.py`
- `src/spyfall_cards/manifest.py`
- `src/spyfall_cards/prompts.py`
- `src/spyfall_cards/review_pages.py`
- `tests/conftest.py`
- `tests/fixtures/spyfall_pl_PL.json`
- `tests/test_smoke.py`
- `tests/test_locale_snapshot.py`
- `tests/test_manifest.py`
- `tests/test_prompts.py`
- `tests/test_review_pages.py`
- `data/source/.gitkeep`
- `data/generated/.gitkeep`
- `data/prompts/.gitkeep`
- `docs/graphics/.gitkeep`

### Files To Modify

- `README.md`

### Generated Files Produced By The Tooling

- `data/source/spyfall_pl_PL.json`
- `data/generated/location_manifest.json`
- `data/generated/card_manifest.json`
- `data/prompts/front.txt`
- `data/prompts/spy_back.txt`
- `data/prompts/location_template.txt`
- `data/prompts/location_prompts.json`
- `data/generated/review/front_options.html`
- `data/generated/review/spy_back_options.html`
- `data/generated/review/pilot_locations.html`

### Responsibility Map

- `locale_snapshot.py`: fetch and validate the live Polish locale, then normalize locations and roles.
- `manifest.py`: derive the card counts and full deck manifest from normalized locale data.
- `prompts.py`: generate reusable Nano Banana prompt templates and per-location prompt outputs.
- `review_pages.py`: render HTML comparison pages for browser-based art review.
- `cli.py`: expose one command surface for snapshot, manifest, prompts, and review generation.
- `README.md`: operator-facing usage instructions.
- `DEV.md`: technical structure, data flow, and architectural decisions.

### Naming And Directory Rules

- Keep source code under `src/spyfall_cards/`.
- Keep committed reference data under `data/source/` and `data/generated/`.
- Keep human-authored prompt templates in code, not in ad hoc shell scripts.
- Keep browser-review HTML as generated artifacts under `data/generated/review/`.

### Task 1: Bootstrap The Project Skeleton

**Files:**
- Create: `pyproject.toml`
- Create: `src/spyfall_cards/__init__.py`
- Create: `src/spyfall_cards/cli.py`
- Create: `tests/test_smoke.py`
- Modify: `README.md`
- Create: `DEV.md`

- [ ] **Step 1: Write the failing smoke test**

```python
from spyfall_cards.cli import main


def test_main_returns_zero_for_help() -> None:
    assert main(["--help"]) == 0
```

- [ ] **Step 2: Run the smoke test to verify it fails**

Run: `uv run pytest tests/test_smoke.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'spyfall_cards'`

- [ ] **Step 3: Create the Python project skeleton**

Create `pyproject.toml` with:

- Python `>=3.13,<3.14`
- package layout rooted at `src/`
- dev dependencies for `pytest`, `ruff`, and `ty`
- console entry point `spyfall-cards = spyfall_cards.cli:run`

Create `src/spyfall_cards/__init__.py` and minimal `src/spyfall_cards/cli.py` that:

- accepts `--help`
- returns `0`
- exposes `main(argv: list[str]) -> int`
- exposes `run() -> None`

- [ ] **Step 4: Re-run the smoke test**

Run: `uv run pytest tests/test_smoke.py -v`
Expected: PASS

- [ ] **Step 5: Add the project docs baseline**

Update `README.md` with:

- project purpose
- required tools
- current command surface
- note that visual approvals happen in the browser companion

Create `DEV.md` with:

- module map
- generated artifact map
- decision that text stays out of AI images

- [ ] **Step 6: Commit**

```bash
git add pyproject.toml README.md DEV.md src/spyfall_cards/__init__.py src/spyfall_cards/cli.py tests/test_smoke.py
git commit -m "Bootstrap Spyfall card assets toolkit"
```

### Task 2: Freeze The Official Polish Locale Snapshot

**Files:**
- Create: `src/spyfall_cards/locale_snapshot.py`
- Create: `tests/fixtures/spyfall_pl_PL.json`
- Create: `tests/test_locale_snapshot.py`
- Create: `data/source/.gitkeep`

- [ ] **Step 1: Save a committed fixture from the live locale**

Fetch `https://spyfall.adrianocola.com/i18n/pl-PL.json` once and save it to
`tests/fixtures/spyfall_pl_PL.json`.

- [ ] **Step 2: Write the failing locale snapshot tests**

```python
from pathlib import Path

from spyfall_cards.locale_snapshot import load_locale_fixture, summarize_locale


def test_locale_fixture_has_expected_counts() -> None:
    data = load_locale_fixture(Path("tests/fixtures/spyfall_pl_PL.json"))
    summary = summarize_locale(data)
    assert summary.location_count == 52
    assert summary.total_role_cards == 439
    assert summary.spy_cards == 52
    assert summary.total_cards == 491


def test_locale_fixture_uses_polish_spy_term() -> None:
    data = load_locale_fixture(Path("tests/fixtures/spyfall_pl_PL.json"))
    assert data["spy"] == "Szpieg"
```

- [ ] **Step 3: Run the locale tests to verify they fail**

Run: `uv run pytest tests/test_locale_snapshot.py -v`
Expected: FAIL with missing imports from `spyfall_cards.locale_snapshot`

- [ ] **Step 4: Implement locale loading and summary logic**

Implement `locale_snapshot.py` with:

- `load_locale_fixture(path: Path) -> dict[str, str]`
- `fetch_live_locale(url: str) -> dict[str, str]`
- `write_locale_snapshot(data: dict[str, str], path: Path) -> None`
- `summarize_locale(data: dict[str, str]) -> LocaleSummary`

`LocaleSummary` should expose:

- `location_count`
- `total_role_cards`
- `spy_cards`
- `total_cards`

- [ ] **Step 5: Add a CLI command for snapshot refresh**

Add `snapshot-locale` to `cli.py`:

- default source URL is `https://spyfall.adrianocola.com/i18n/pl-PL.json`
- output path is `data/source/spyfall_pl_PL.json`
- fail fast if the file does not summarize to the approved counts

- [ ] **Step 6: Re-run the locale tests**

Run: `uv run pytest tests/test_locale_snapshot.py -v`
Expected: PASS

- [ ] **Step 7: Refresh the committed source snapshot**

Run: `uv run spyfall-cards snapshot-locale`
Expected: `data/source/spyfall_pl_PL.json` created and summary printed with `52`, `439`, `52`, `491`

- [ ] **Step 8: Commit**

```bash
git add src/spyfall_cards/locale_snapshot.py src/spyfall_cards/cli.py tests/fixtures/spyfall_pl_PL.json tests/test_locale_snapshot.py data/source/spyfall_pl_PL.json
git commit -m "Freeze official Polish Spyfall locale"
```

### Task 3: Generate The Deck Manifest

**Files:**
- Create: `src/spyfall_cards/manifest.py`
- Create: `tests/test_manifest.py`
- Create: `data/generated/.gitkeep`

- [ ] **Step 1: Write the failing manifest tests**

```python
from pathlib import Path

from spyfall_cards.locale_snapshot import load_locale_fixture
from spyfall_cards.manifest import build_card_manifest, build_location_manifest


def test_location_manifest_contains_52_locations() -> None:
    data = load_locale_fixture(Path("tests/fixtures/spyfall_pl_PL.json"))
    manifest = build_location_manifest(data)
    assert len(manifest) == 52


def test_card_manifest_contains_all_printed_cards() -> None:
    data = load_locale_fixture(Path("tests/fixtures/spyfall_pl_PL.json"))
    manifest = build_card_manifest(data)
    assert len(manifest.normal_cards) == 439
    assert len(manifest.spy_cards) == 52
```

- [ ] **Step 2: Run the manifest tests to verify they fail**

Run: `uv run pytest tests/test_manifest.py -v`
Expected: FAIL with missing imports from `spyfall_cards.manifest`

- [ ] **Step 3: Implement normalized location and card manifests**

Implement `manifest.py` with:

- `build_location_manifest(locale: dict[str, str]) -> list[LocationEntry]`
- `build_card_manifest(locale: dict[str, str]) -> CardManifest`
- `write_manifest_json(obj: object, path: Path) -> None`

Each `LocationEntry` should include:

- stable location key
- Polish location name
- ordered Polish role list
- role count
- illustration output filename

Each normal card entry should include:

- location key
- location name
- role key
- role name
- shared illustration filename
- shared front filename

Each spy card entry should include:

- location key
- location name
- shared spy-back filename
- shared front filename

- [ ] **Step 4: Add CLI commands**

Add to `cli.py`:

- `build-location-manifest`
- `build-card-manifest`

Outputs:

- `data/generated/location_manifest.json`
- `data/generated/card_manifest.json`

- [ ] **Step 5: Re-run the manifest tests**

Run: `uv run pytest tests/test_manifest.py -v`
Expected: PASS

- [ ] **Step 6: Generate the manifests**

Run:

- `uv run spyfall-cards build-location-manifest`
- `uv run spyfall-cards build-card-manifest`

Expected:

- `location_manifest.json` contains `52` entries
- `card_manifest.json` contains `439` normal entries and `52` spy entries

- [ ] **Step 7: Commit**

```bash
git add src/spyfall_cards/manifest.py src/spyfall_cards/cli.py tests/test_manifest.py data/generated/location_manifest.json data/generated/card_manifest.json
git commit -m "Generate Spyfall card manifests"
```

### Task 4: Generate The Nano Banana Prompt Library

**Files:**
- Create: `src/spyfall_cards/prompts.py`
- Create: `tests/test_prompts.py`
- Create: `data/prompts/.gitkeep`

- [ ] **Step 1: Write the failing prompt tests**

```python
from pathlib import Path

from spyfall_cards.locale_snapshot import load_locale_fixture
from spyfall_cards.prompts import build_front_prompt, build_location_prompts, build_spy_back_prompt


def test_front_prompt_forbids_location_clues() -> None:
    prompt = build_front_prompt()
    assert "no location clues" in prompt.lower()
    assert "no text" in prompt.lower()


def test_location_prompts_cover_all_locations() -> None:
    data = load_locale_fixture(Path("tests/fixtures/spyfall_pl_PL.json"))
    prompts = build_location_prompts(data)
    assert len(prompts) == 52
    assert prompts[0]["location_name"]
```

- [ ] **Step 2: Run the prompt tests to verify they fail**

Run: `uv run pytest tests/test_prompts.py -v`
Expected: FAIL with missing imports from `spyfall_cards.prompts`

- [ ] **Step 3: Implement prompt generation**

Implement `prompts.py` with:

- `build_front_prompt() -> str`
- `build_spy_back_prompt() -> str`
- `build_location_prompt(location_name: str, role_count: int) -> str`
- `build_location_prompts(locale: dict[str, str]) -> list[dict[str, str]]`

Each prompt must enforce:

- bright cartoon board-game style
- no text in image
- print-friendly composition
- quiet area for later typography
- no accidental location clues on the shared front
- no environmental location clues on the shared spy back

- [ ] **Step 4: Add CLI command to write prompt outputs**

Add `build-prompts` to `cli.py` and write:

- `data/prompts/front.txt`
- `data/prompts/spy_back.txt`
- `data/prompts/location_template.txt`
- `data/prompts/location_prompts.json`

- [ ] **Step 5: Re-run the prompt tests**

Run: `uv run pytest tests/test_prompts.py -v`
Expected: PASS

- [ ] **Step 6: Generate the prompt artifacts**

Run: `uv run spyfall-cards build-prompts`
Expected: all four prompt files created under `data/prompts/`

- [ ] **Step 7: Commit**

```bash
git add src/spyfall_cards/prompts.py src/spyfall_cards/cli.py tests/test_prompts.py data/prompts/front.txt data/prompts/spy_back.txt data/prompts/location_template.txt data/prompts/location_prompts.json
git commit -m "Generate Nano Banana prompt library"
```

### Task 5: Build Browser-Based Art Review Pages

**Files:**
- Create: `src/spyfall_cards/review_pages.py`
- Create: `tests/test_review_pages.py`

- [ ] **Step 1: Write the failing review-page tests**

```python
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
```

- [ ] **Step 2: Run the review-page tests to verify they fail**

Run: `uv run pytest tests/test_review_pages.py -v`
Expected: FAIL with missing imports from `spyfall_cards.review_pages`

- [ ] **Step 3: Implement HTML generators for browser review**

Implement `review_pages.py` with:

- `build_front_review_html(image_paths: list[str]) -> str`
- `build_spy_back_review_html(image_paths: list[str]) -> str`
- `build_pilot_review_html(image_map: dict[str, list[str]]) -> str`
- `write_review_page(html: str, path: Path) -> None`

The HTML must use the browser companion selection pattern:

- clickable option cards
- concise labels
- room for side-by-side image comparison

- [ ] **Step 4: Add CLI command to generate browser review pages**

Add `build-review-pages` to `cli.py`.

Default outputs:

- `data/generated/review/front_options.html`
- `data/generated/review/spy_back_options.html`
- `data/generated/review/pilot_locations.html`

- [ ] **Step 5: Re-run the review-page tests**

Run: `uv run pytest tests/test_review_pages.py -v`
Expected: PASS

- [ ] **Step 6: Generate sample review pages**

Run: `uv run spyfall-cards build-review-pages`
Expected: three HTML files created under `data/generated/review/`

- [ ] **Step 7: Commit**

```bash
git add src/spyfall_cards/review_pages.py src/spyfall_cards/cli.py tests/test_review_pages.py data/generated/review
git commit -m "Add browser review page generation"
```

### Task 6: Document The End-To-End Operator Workflow

**Files:**
- Modify: `README.md`
- Modify: `DEV.md`

- [ ] **Step 1: Write the documentation checklist**

Document in `README.md`:

- how to install dependencies with `uv`
- how to refresh the official Polish locale snapshot
- how to generate manifests
- how to generate prompt outputs
- how to stage Nano Banana image batches
- how to review front, spy-back, and pilot images in the browser companion

Document in `DEV.md`:

- module responsibilities
- source of truth order
- generated artifact flow
- why text stays outside AI images
- where browser-review outputs live

- [ ] **Step 2: Verify the commands in the docs**

Run:

- `uv run pytest -q`
- `uv run ruff check .`
- `uv run ruff format --check .`
- `uv run ty check`

Expected: all commands PASS with no warnings

- [ ] **Step 3: Commit**

```bash
git add README.md DEV.md
git commit -m "Document Spyfall card asset workflow"
```

### Task 7: Final Verification And Handoff

**Files:**
- Modify: `README.md`
- Modify: `DEV.md`
- Modify: `data/generated/location_manifest.json`
- Modify: `data/generated/card_manifest.json`
- Modify: `data/prompts/front.txt`
- Modify: `data/prompts/spy_back.txt`
- Modify: `data/prompts/location_template.txt`
- Modify: `data/prompts/location_prompts.json`
- Modify: `data/generated/review/front_options.html`
- Modify: `data/generated/review/spy_back_options.html`
- Modify: `data/generated/review/pilot_locations.html`

- [ ] **Step 1: Run the full quality gate**

Run:

- `uv run pytest -q`
- `uv run ruff check .`
- `uv run ruff format --check .`
- `uv run ty check`

Expected: PASS with zero warnings

- [ ] **Step 2: Smoke-test the CLI**

Run:

- `uv run spyfall-cards snapshot-locale`
- `uv run spyfall-cards build-location-manifest`
- `uv run spyfall-cards build-card-manifest`
- `uv run spyfall-cards build-prompts`
- `uv run spyfall-cards build-review-pages`

Expected:

- all generated files refreshed successfully
- printed summary still shows `52` locations, `439` normal cards, `52` spy cards

- [ ] **Step 3: Review generated artifacts manually**

Check:

- `data/generated/location_manifest.json`
- `data/generated/card_manifest.json`
- `data/prompts/location_prompts.json`
- `data/generated/review/pilot_locations.html`

Confirm:

- Polish names match the locale snapshot
- prompt outputs do not ask the model to render text
- review pages are ready for browser-based visual selection

- [ ] **Step 4: Commit**

```bash
git add README.md DEV.md data/generated data/prompts
git commit -m "Finalize Spyfall card asset pipeline"
```
