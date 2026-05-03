# Spyfall Cards

Note: this is a very messy AI project.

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
Print export appends `12` extra generic spy cards, then a special 12-card tail made from the
first role card of the first `10` locations plus `2` spies, for `567` generated cards.

The source locale file also tags every location with its set membership:

- `Spyfall 1`: locations with `7` roles
- `Spyfall 2`: locations with `10` roles

## Spyfall 1 Edit Round-Trip

Export the `Spyfall 1` locations and roles to a plain-text file with:

```bash
uv run spyfall-cards export-spyfall1-edit \
  --input data/source/spyfall_pl_PL.json \
  --output data/generated/spyfall1-edit.txt
```

Share `data/generated/spyfall1-edit.txt` with your collaborator. The file is meant to be edited in
plain text:

- keep each `[location_key]` header unchanged
- edit only the `location:` line and `- role` lines
- you can add or remove role lines for each existing Spyfall 1 location
- keep all `27` `Spyfall 1` sections in the file

Import the edited file back into a structured locale source with:

```bash
uv run spyfall-cards import-spyfall1-edit \
  --source data/source/spyfall_pl_PL.json \
  --input data/generated/spyfall1-edit.txt \
  --output data/source/spyfall_pl_PL.updated.json
```

This import flow updates only `Spyfall 1` translated text and preserves:

- stable location keys
- `location_sets`
- all `Spyfall 2` entries
- interface strings and the spy label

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
- `Awersy i rewersy`
- `Referencja A4`

The same page also exposes a dedicated `Referencja A4: wybrane lokacje` form with location
checkboxes grouped by set. Use it when you want a reference insert that lists only specific
locations instead of whole `Spyfall 1` or `Spyfall 2` sections.

The print preview routes now use prepared JPEG print assets, matching the disk export path more
closely than the original source-PNG preview path.

Each page accepts set filters through `set` query parameters. The index exposes these as
checkboxes:

- `Spyfall 1`
- `Spyfall 2`

Examples:

- `http://localhost:63118/print/fronts?set=spyfall1&set=spyfall2`
- `http://localhost:63118/print/backs?set=spyfall1`
- `http://localhost:63118/print/fronts-and-backs-interleaved?set=spyfall1&set=spyfall2`
- `http://localhost:63118/print/reference-a4?set=spyfall2`
- `http://localhost:63118/print/reference-a4-selected-locations?location=airplane&location=amusement_park`

Page characteristics:

- `Awersy`, `Rewersy`, `Awersy i rewersy`, and `Referencja A4` are designed for `A4` printing
- exact `63 x 89 mm` card size
- `3 x 3` cards per sheet
- crop marks for cutting
- `Awersy i rewersy` alternates `9` fronts on one page, then the matching `9` backs on the next
- `Referencja A4` is a single-page `A4` insert with one location column per included set section
  and a short Polish `Zasady` summary based on the official Hobby World Spyfall overview
- `Referencja A4: wybrane lokacje` renders only the requested locations and omits `Spyfall 1` /
  `Spyfall 2` labels on the printed insert

## Disk Print Exports

Write disk-backed print artifacts with:

```bash
uv run spyfall-cards build-print-pages --output-dir data/generated/print
```

This command now writes:

- `fronts.html`
- `backs.html`
- `fronts-and-backs-interleaved.html`
- `reference-a4.html`
- `assets/*.jpg` print-ready raster variants used by those HTML files

The original source PNG artwork under `docs/graphics/generated/` is not modified.

## Visual Review Requirement

Visual approvals must happen in the browser companion. Text-only art direction choices are not
enough for this project.
