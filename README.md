# Spyfall Cards

This repository prepares printable assets for a Polish Spyfall card deck based on the live data
from `https://spyfall.adrianocola.com/`.

The toolkit is responsible for:

- freezing the official Polish locale used by the live app
- generating normalized location and card manifests
- generating Nano Banana 2 prompt files for illustrations
- generating browser-review HTML so visual choices happen with real options, not text only

## Runtime

- Python `3.13` managed with `uv`
- linting with `ruff`
- type checking with `ty`
- tests with `pytest`

## Current Status

The repository is in bootstrap phase. The initial CLI surface is:

```bash
uv run spyfall-cards --help
```

Implementation will add commands for locale snapshots, manifests, prompts, and browser review
pages.

## Visual Review Requirement

Visual approvals must happen in the browser companion. Text-only art direction choices are not
enough for this project.
