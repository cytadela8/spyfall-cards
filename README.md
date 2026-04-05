# Spyfall Cards

This repository prepares printable assets for a Polish Spyfall card deck based on the live data
from `https://spyfall.adrianocola.com/`.

The toolkit is responsible for:

- freezing the official Polish locale used by the live app
- storing explicit location-set membership such as `Spyfall 1` and `Spyfall 2`
- generating normalized location and card manifests
- generating Nano Banana 2 prompt files for illustrations
- generating browser-review HTML so visual choices happen with real options, not text only
- serving print pages directly from an in-memory Flask app

## Runtime

- Python `3.13` managed with `uv`
- image preparation with `Pillow`
- linting with `ruff`
- type checking with `ty`
- tests with `pytest`

## Current Status

The repository now includes a working asset-production pipeline:

```bash
uv run spyfall-cards --help
```

In addition to the package CLI, the repo contains focused production scripts for:

- rendering browser-review pages for card-layout decisions
- generating square Nano Banana 2 location art in the approved spy-style direction
- resuming partially completed image batches without regenerating finished assets

The current location-art workflow writes, per location:

- the exact prompt text used for generation
- the raw `infsh` output JSON
- the downloaded square PNG asset

The Nano Banana 2 workflow requires an authenticated `infsh` session with available account
credits.

## Deck Shape

The current approved print deck contains:

- `439` normal role cards
- `104` spy cards
- `543` total cards

The deck uses `2` identical spy cards per location set.

The source locale file also tags every location with its set membership:

- `Spyfall 1`: locations with `7` roles
- `Spyfall 2`: locations with `10` roles

## Web Server

Run the in-memory generator server with:

```bash
uv run spyfall-cards serve --port 63118
```

Open:

- `http://localhost:63118/`

By default the server binds to `0.0.0.0` and runs through `waitress`, not Flask's development
server.

The index page links to:

- `Awersy`
- `Rewersy`
- `Referencja A5`

Each page accepts set filters through `set` query parameters. The index exposes these as
checkboxes:

- `Spyfall 1`
- `Spyfall 2`

Examples:

- `http://localhost:63118/print/fronts?set=spyfall1&set=spyfall2`
- `http://localhost:63118/print/backs?set=spyfall1`
- `http://localhost:63118/print/reference-a5?set=spyfall2`

Page characteristics:

- `Awersy` and `Rewersy` are designed for `A4` printing
- exact `63 x 89 mm` card size
- `3 x 3` cards per sheet
- crop marks for cutting
- `Referencja A5` is a single-page `A5` insert with the full location list and a placeholder
  `Zasady` block

## Disk Print Exports

Write disk-backed print artifacts with:

```bash
uv run spyfall-cards build-print-pages --output-dir data/generated/print
```

This command now writes:

- `fronts.html`
- `backs.html`
- `reference-a5.html`
- `assets/*.jpg` print-ready raster variants used by those HTML files

The original source PNG artwork under `docs/graphics/generated/` is not modified.

## Visual Review Requirement

Visual approvals must happen in the browser companion. Text-only art direction choices are not
enough for this project.
