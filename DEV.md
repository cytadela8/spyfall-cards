# Development Notes

## Purpose

This project builds an asset-preparation toolkit for a Polish Spyfall print deck. The toolkit keeps
illustration generation separate from typography and print layout.

## Planned Module Layout

- `src/spyfall_cards/cli.py`: top-level command surface
- `src/spyfall_cards/locale_snapshot.py`: fetch and validate the live Polish locale
- `src/spyfall_cards/manifest.py`: derive location and card manifests
- `src/spyfall_cards/prompts.py`: generate Nano Banana 2 prompt artifacts
- `src/spyfall_cards/review_pages.py`: generate browser-review HTML

## Data Flow

1. Snapshot the live `pl-PL` locale from the Spyfall site.
2. Normalize locations and roles into deterministic manifests.
3. Generate prompt files for shared front art, shared spy-back art, and per-location art.
4. Generate browser review pages for visual approvals.
5. Feed approved illustrations into a later print-layout stage.

## Architectural Decisions

- AI images contain no text.
- Polish labels come from the official locale snapshot.
- Browser-based visual review is part of the core workflow, not an optional extra.
