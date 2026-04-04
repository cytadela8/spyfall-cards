# Spyfall Cards

This repository prepares printable assets for a Polish Spyfall card deck based on the live data
from `https://spyfall.adrianocola.com/`.

The toolkit is responsible for:

- freezing the official Polish locale used by the live app
- generating normalized location and card manifests
- generating Nano Banana 2 prompt files for illustrations
- generating browser-review HTML so visual choices happen with real options, not text only
- generating A4 browser-printable HTML sheets for final export

## Runtime

- Python `3.13` managed with `uv`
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

## Print Export

Build the final printable HTML sheets with:

```bash
uv run spyfall-cards build-print-pages --output-dir data/generated/print
```

This generates:

- `data/generated/print/fronts.html`
- `data/generated/print/backs.html`
- `data/generated/print/reference-a5.html`

These pages are designed for `A4` printing with:

- `3 x 3` cards per sheet
- exact `63 x 89 mm` card size
- crop marks for cutting
- one shared front page sequence and one back page sequence

Serve the repository root locally and open the pages in a browser:

```bash
python3 -m http.server 63118 --directory /home/ubuntu/spyfall
```

Then open:

- `http://localhost:63118/data/generated/print/fronts.html`
- `http://localhost:63118/data/generated/print/backs.html`
- `http://localhost:63118/data/generated/print/reference-a5.html`

The A5 reference sheet contains:

- the full Polish location list on a single printable page
- a styled placeholder `Zasady` block filled with `lorem ipsum` text for later editing
- the same warm paper palette and ornamental visual language as the deck

## Visual Review Requirement

Visual approvals must happen in the browser companion. Text-only art direction choices are not
enough for this project.
