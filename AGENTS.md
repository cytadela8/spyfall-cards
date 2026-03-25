# Spyfall Cards Agent Guide

Project-specific instructions for agents working in this repository.

## Purpose

Build and maintain a small Python toolkit that prepares Spyfall print-deck assets:

- locale snapshots
- normalized card manifests
- Nano Banana 2 prompt files
- browser-review pages for visual decisions

## Rules

- Keep the source of truth in files, not chat-only decisions.
- Use the live Polish Spyfall locale as the authoritative source for location and role names.
- Keep AI image generation separate from typography and print layout.
- Never ask for visual approval using text alone when the browser companion can show options.
- Prefer small, explicit modules over generic abstractions.

## Repository Conventions

- Runtime target is Python `3.13` via `uv`.
- Run tests with `uv run pytest -q`.
- Run lint with `uv run ruff check .`.
- Run formatting checks with `uv run ruff format --check .`.
- Run static typing with `uv run ty check`.

## Files That Matter

- `README.md`: human-facing usage instructions
- `DEV.md`: technical map of the project
- `docs/superpowers/specs/`: approved design specs
- `docs/superpowers/plans/`: implementation plans
- `src/spyfall_cards/`: toolkit source code
- `data/source/`: committed source snapshots
- `data/generated/`: committed generated manifests and review pages
- `data/prompts/`: generated prompt artifacts
