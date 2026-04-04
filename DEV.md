# Development Notes

## Purpose

This project builds an asset-preparation toolkit for a Polish Spyfall print deck. The toolkit keeps
illustration generation separate from typography and print layout.

## Module Layout

- `src/spyfall_cards/cli.py`: top-level command surface
- `src/spyfall_cards/locale_snapshot.py`: fetch and validate the live Polish locale
- `src/spyfall_cards/manifest.py`: derive location and card manifests
- `src/spyfall_cards/card_render.py`: shared HTML/CSS fragments for card faces
- `src/spyfall_cards/print_export.py`: build A4 print-sheet HTML and the A5 reference sheet
  from the card manifest
- `src/spyfall_cards/prompts.py`: generate Nano Banana 2 prompt artifacts
- `src/spyfall_cards/review_pages.py`: generate browser-review HTML
- `scripts/render_spyfall_preview.py`: render the current locked card layout in the browser
- `scripts/render_multi_card_preview.py`: render multi-card browser review pages from local files
  or cloud URLs
- `scripts/generate_spy_style_batch.py`: generate approved spy-style square location art in
  resumable batches

## Data Flow

1. Snapshot the live `pl-PL` locale from the Spyfall site.
2. Normalize locations and roles into deterministic manifests.
3. Generate prompt files for shared front art, shared spy-back art, and per-location art.
4. Generate browser review pages for visual approvals.
5. Build browser-printable A4 sheet HTML from the approved art and card manifest.
6. Build a styled browser-printable A5 reference sheet with the full location list and rules box.

## Current Image Workflow

1. Use the approved spy square art as the style anchor for new location scenes.
2. Generate locations in explicit batches under `docs/graphics/generated/test-batch-*-spy-style/`.
3. Persist the prompt, raw `infsh` output, and downloaded PNG for every location.
4. Resume failed batches from on-disk JSON/PNG artifacts instead of regenerating finished images.

## Print Export Workflow

1. Build the card manifest from the frozen locale snapshot.
2. Resolve each location card to the approved generated square illustration on disk.
3. Render card faces through the shared `card_render.py` helpers.
4. Place those faces into fixed `A4` `3 x 3` print sheets with crop marks.
5. Export two HTML documents: one for fronts and one for backs.
6. Export a third HTML document for the single-page `A5` location reference insert.

## Architectural Decisions

- AI images contain no text.
- Polish labels come from the official locale snapshot.
- Browser-based visual review is part of the core workflow, not an optional extra.
- Location scenes are generated as standalone square assets with no frame or typography.
- The shared normal-card frame and spy-card frame are composed separately from the raw scene art.
- The deck uses `2` identical spy cards per location, for `104` spy cards total.
- Print export reuses the same card-face renderer as browser review to avoid diverging layouts.
- The A5 reference page is a sibling print artifact with matching palette and ornament, but it
  does not reuse the card-face renderer because it is not a card layout.
