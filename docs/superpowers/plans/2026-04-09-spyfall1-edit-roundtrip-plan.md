# Spyfall 1 Edit Round-Trip Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add export and import CLI commands for a plain-text `Spyfall 1` editing format that a
non-technical collaborator can modify and the toolkit can merge back into the structured locale
source.

**Architecture:** Keep the round-trip behavior in `locale_snapshot.py` so the structured locale
source remains the single source of truth. Expose narrow CLI wrappers in `cli.py`, validate import
strictly, and update docs so the workflow is repeatable from the repository.

**Tech Stack:** Python 3.13, `uv`, `pytest`, `ruff`, `ty`, Markdown, JSON, plain text

---

## File Structure

### Files To Modify

- `src/spyfall_cards/locale_snapshot.py`
- `src/spyfall_cards/cli.py`
- `tests/test_locale_snapshot.py`
- `README.md`
- `DEV.md`

### Files To Create

- `tests/test_cli_edit_roundtrip.py`

### Responsibility Map

- `locale_snapshot.py`: format the export text, parse the edited text, validate it, and merge
  edits back into the structured source.
- `cli.py`: expose export/import commands with clear defaults and status output.
- `tests/test_locale_snapshot.py`: behavior tests for formatter, parser, and merge validation.
- `tests/test_cli_edit_roundtrip.py`: CLI command tests for export/import integration.
- `README.md`: operator instructions for sharing the editable file and importing it back.
- `DEV.md`: technical map of the new round-trip workflow.

### Task 1: Add The Round-Trip Behavior In Tests First

**Files:**
- Modify: `tests/test_locale_snapshot.py`
- Create: `tests/test_cli_edit_roundtrip.py`

- [ ] **Step 1: Write failing locale round-trip tests**

Add tests for:

- exporting only `spyfall1` entries in stable order
- parsing the plain-text block format
- rejecting malformed imports
- merging edited names and roles back into the structured source while preserving `location_sets`

- [ ] **Step 2: Run the targeted tests to verify they fail**

Run: `uv run pytest tests/test_locale_snapshot.py tests/test_cli_edit_roundtrip.py -q`
Expected: FAIL with missing export/import helpers and CLI commands

### Task 2: Implement The Minimal Locale Export And Import Logic

**Files:**
- Modify: `src/spyfall_cards/locale_snapshot.py`

- [ ] **Step 1: Add plain-text export formatting**

Implement a formatter that:

- reads `LocaleSource`
- filters to `spyfall1`
- emits the approved block format

- [ ] **Step 2: Add plain-text import parsing and validation**

Implement a parser/validator that:

- ignores blank lines and `#` comments
- requires `[location_key]` headers
- requires one `location:` line
- requires exactly `7` role lines
- errors on duplicate or unknown keys

- [ ] **Step 3: Add merge behavior**

Implement merging back into the structured source without changing non-`spyfall1` entries or
`location_sets`.

- [ ] **Step 4: Re-run the targeted tests**

Run: `uv run pytest tests/test_locale_snapshot.py tests/test_cli_edit_roundtrip.py -q`
Expected: PASS

### Task 3: Expose The CLI Commands

**Files:**
- Modify: `src/spyfall_cards/cli.py`

- [ ] **Step 1: Write the failing CLI integration tests**

Cover:

- exporting to a chosen text file
- importing the edited text file into a chosen output JSON file

- [ ] **Step 2: Run the CLI integration tests to verify they fail**

Run: `uv run pytest tests/test_cli_edit_roundtrip.py -q`
Expected: FAIL with missing CLI subcommands

- [ ] **Step 3: Add minimal CLI commands**

Add:

- `export-spyfall1-edit`
- `import-spyfall1-edit`

Both commands should use explicit input/output paths and print short status summaries.

- [ ] **Step 4: Re-run the CLI integration tests**

Run: `uv run pytest tests/test_cli_edit_roundtrip.py -q`
Expected: PASS

### Task 4: Update Operator And Technical Docs

**Files:**
- Modify: `README.md`
- Modify: `DEV.md`

- [ ] **Step 1: Document the workflow**

Add:

- export command
- file-edit instructions
- import command
- note that only `Spyfall 1` text is editable in this workflow

- [ ] **Step 2: Run the relevant verification commands**

Run:

- `uv run pytest tests/test_locale_snapshot.py tests/test_cli_edit_roundtrip.py -q`
- `uv run ruff check .`
- `uv run ruff format --check .`
- `uv run ty check`

Expected: all pass with no warnings
