# Development Notes

## Purpose

This project builds an asset-preparation toolkit for a Polish Spyfall print deck. The toolkit keeps
illustration generation separate from typography and print layout.

## Module Layout

- `src/spyfall_cards/cli.py`: top-level command surface
- `src/spyfall_cards/locale_snapshot.py`: fetch, validate, and filter the structured locale
  source, then format and merge the plain-text `Spyfall 1` edit round-trip
- `src/spyfall_cards/manifest.py`: derive location and card manifests
- `src/spyfall_cards/card_render.py`: shared HTML/CSS fragments for card faces
- `src/spyfall_cards/print_assets.py`: prepare print-sized JPEG variants from the approved source
  PNG artwork
- `src/spyfall_cards/print_export.py`: build in-memory print HTML for A4 sheets and the A4
  reference sheet, including an interleaved fronts-then-backs variant
- `src/spyfall_cards/webapp.py`: Flask routes, index page, set filtering, explicit-location
  reference selection, and asset serving
- `src/spyfall_cards/prompts.py`: generate Nano Banana 2 prompt artifacts
- `src/spyfall_cards/review_pages.py`: generate browser-review HTML
- `scripts/render_spyfall_preview.py`: render the current locked card layout in the browser
- `scripts/render_multi_card_preview.py`: render multi-card browser review pages from local files
  or cloud URLs
- `scripts/generate_spy_style_batch.py`: generate approved spy-style square location art in
  resumable batches

## Data Flow

1. Snapshot the live `pl-PL` locale from the Spyfall site.
2. Enrich the stored source file with explicit `location_sets` metadata.
3. Filter the locale in memory by selected set membership when serving pages.
4. Optionally export the `Spyfall 1` slice to a human-editable plain-text file for collaborator
   edits.
5. Optionally import an edited `Spyfall 1` text file back into a new structured locale source.
6. Normalize locations and roles into deterministic manifests.
7. Generate prompt files for shared front art, shared spy-back art, and per-location art.
8. Generate browser review pages for visual approvals when needed.
9. Serve browser-printable A4 sheet HTML and the styled A4 reference sheet directly from Flask.
10. Run the WSGI app through `waitress` for production-like local serving.

## Current Image Workflow

1. Use the approved spy square art as the style anchor for new location scenes.
2. Generate locations in explicit batches under `docs/graphics/generated/test-batch-*-spy-style/`.
3. Persist the prompt, raw `infsh` output, and downloaded PNG for every location.
4. Resume failed batches from on-disk JSON/PNG artifacts instead of regenerating finished images.

## Print Export Workflow

1. Load the structured source file from `data/source/spyfall_pl_PL.json`.
2. Parse requested `set` values such as `spyfall1` and `spyfall2`.
3. Filter the locale map in memory while leaving card builders unchanged.
4. Build the card manifest from the filtered locale.
5. Resolve each location card to the approved generated square illustration on disk.
6. Derive print-sized JPEG variants under the requested export directory while leaving the
   original PNG files untouched.
7. Render card faces through the shared `card_render.py` helpers.
8. Use the prepared print assets for both disk exports and the Flask print-preview routes.
9. Return HTML directly from Flask routes for:
   - A4 fronts
   - A4 backs
   - A4 fronts and backs interleaved page-by-page
   - A4 reference insert
   - A4 reference insert built from explicitly selected locations

## Architectural Decisions

- AI images contain no text.
- Polish labels come from the official locale snapshot.
- The stored source file is structured as `{ "locale": ..., "location_sets": ... }`.
- The collaborator edit workflow uses a deterministic plain-text block format keyed by stable
  `[location_key]` headers.
- The `Spyfall 1` import path updates translated names and roles only; it can change the number of
  roles per existing location, but it does not add, remove, or rename locations.
- `Spyfall 1` and `Spyfall 2` are currently derived from role count:
  - `7 roles` => `spyfall1`
  - `10 roles` => `spyfall2`
- Browser-based visual review is part of the core workflow, not an optional extra.
- Location scenes are generated as standalone square assets with no frame or typography.
- The shared normal-card frame and spy-card frame are composed separately from the raw scene art.
- The deck uses `2` identical spy cards per location, for `104` spy cards total.
- Print export appends `12` extra generic spy cards after the base deck order, then a special
  `12`-card tail built from the first role card of the first `10` locations plus `2` spies.
- Print export reuses the same card-face renderer as browser review to avoid diverging layouts.
- Disk-backed print exports now prepare smaller JPEG variants inside the export directory and keep
  the original PNG sources unchanged.
- The web print-preview routes now use the same prepared-asset approach as disk exports, served
  from a generated cache directory instead of the original PNG paths.
- The Flask server is the primary preview surface, while `build-print-pages` writes disk-backed
  HTML and prepared print assets for export workflows.
- The print export layer now supports a combined `fronts-and-backs-interleaved.html` artifact and
  matching web route that alternate each 9-up front sheet with its corresponding 9-up back sheet.
- The `serve` CLI command runs the app through `waitress` and binds to `0.0.0.0` by default.
- The A4 reference page is a sibling print artifact with matching palette and ornament, but it
  does not reuse the card-face renderer because it is not a card layout.
- The A4 reference page groups locations by set and renders only the selected set sections, with
  one column per included section.
- The web UI now also supports a separate explicit-location reference route; that variant omits
  set headings on the printout and balances the chosen locations across unlabeled columns.
- The A4 `Zasady` block now uses a concise Polish rules summary adapted from the official Hobby
  World Spyfall overview instead of placeholder copy.
