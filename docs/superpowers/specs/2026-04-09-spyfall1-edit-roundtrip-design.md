# Spyfall 1 Edit Round-Trip Design

Date: 2026-04-09

## Goal

Add a human-editable export and import workflow for the `Spyfall 1` portion of the structured
locale source so a non-technical collaborator can edit location and role names outside the codebase
and the project can merge those edits back safely.

## Constraints

- Do not allow this workflow to add or remove locations.
- Keep stable internal location keys as the import anchor.
- Preserve the existing structured source shape:
  `{ "locale": ..., "location_sets": ... }`.
- Export only `spyfall1` locations.
- Keep the format simple enough to edit in a plain text editor.

## Chosen Format

The export format is a deterministic plain-text block format:

```text
# Spyfall 1 editable export
# Edit only the location name and role lines.
# Do not change the [location_key] headers.

[airplane]
location: Samolot
- Pilot
- Drugi pilot
- Stewardesa
- Pasażer biznesowy
- Mechanik
- Ochroniarz
- Turysta
```

Format rules:

- A section starts with `[location_key]`.
- The next non-comment line must be `location: <translated name>`.
- Each role is one `- <translated role>` line.
- Blank lines and `#` comments are ignored.
- Import requires exactly one section per exported location.
- Import requires exactly `7` non-empty roles per section.

## Why This Format

Compared with CSV or TOML, this format is easier to scan and edit for a non-technical collaborator
while still being deterministic to parse. It keeps the stable key visible for round-tripping but
separates that key from the editable Polish text.

## Tool Behavior

### Export

- Read the structured locale source from disk.
- Filter to `spyfall1` locations using the stored `location_sets`.
- Emit the plain-text block file in stable key order.
- Include a short comment header with editing instructions.

### Import

- Read the structured locale source and an edited export file.
- Parse the edited file into location sections keyed by stable location key.
- Validate:
  - every exported `spyfall1` location appears exactly once
  - no unknown location key appears
  - every section has one non-empty `location:` line
  - every section has exactly `7` non-empty roles
- Merge only the editable text fields back into `locale`.
- Preserve `location_sets` and all non-`spyfall1` locale entries unchanged.
- Write the merged structured source to an explicit output path.

## Code Boundaries

- `locale_snapshot.py` should own the editable export parsing, formatting, and merge logic because
  the behavior operates on the structured locale source.
- `cli.py` should expose:
  - one export command
  - one import command
- Tests should cover the formatter, parser, validation failures, and CLI round-trip behavior.

## Error Handling

Import should fail fast with actionable messages that identify the location key and the specific
format problem, such as missing `location:` lines, duplicate sections, unknown keys, or the wrong
number of roles.

## Out Of Scope

- Adding or deleting locations
- Renaming stable location keys
- Editing `Spyfall 2`
- Spreadsheet export
