# Spyfall Card Design

Date: 2026-03-25

## Goal

Design a printable Spyfall card system for `63 x 89 mm` two-sided cards that matches the live
Spyfall web app data, uses the official Polish localization from the app, and prepares a clear
asset list plus a reusable Nano Banana 2 prompt system for illustration generation.

## Research Baseline

The design is anchored to the live project referenced by the user:

- Site: `https://spyfall.adrianocola.com/`
- Settings: `https://spyfall.adrianocola.com/settings`
- Polish locale: `https://spyfall.adrianocola.com/i18n/pl-PL.json`
- Repository: `https://github.com/adrianocola/spyfall`

Key facts verified from the live site and locale:

- The Polish locale is available as `pl-PL` and marked `100%`.
- The site currently exposes `52` translated locations.
- The translated location set consists of `27` locations with `7` roles and `25` locations with
  `10` roles.
- The full printed deck implied by the live data is `439` normal role cards plus `52` spy cards,
  for `491` cards total.
- The official in-app Polish term for spy is `Szpieg`.

## Approved Decisions

### Card Logic

- Every card front is identical.
- Spy cards must not reveal or hint at any location.
- Normal role cards display the location on the back.
- The back of a normal card contains:
  - shared location illustration for that location
  - Polish location name
  - Polish role name
  - short Polish player instruction
- The back of a spy card is identical across the whole deck and contains:
  - spy illustration or emblem only
  - Polish spy instruction
  - no location clue

### Asset Strategy

- Generate `raw illustrations only` with Nano Banana 2.
- Do not bake text into generated images.
- Add all Polish text in layout after image generation.
- Use one shared illustration per location, not one illustration per role.

### Visual Direction

- Chosen direction: bright cartoon board-game style.
- The shared card front uses a neutral spy-emblem concept:
  - strong symmetry
  - no location-specific scene elements
  - playful secrecy tone
  - high readability in hand
- Normal backs use a readable cartoon scene with:
  - thick outlines
  - simplified shapes
  - clean focal point
  - limited clutter near edges
  - print-friendly contrast
- Spy back uses the same overall visual family as the normal backs but with no environmental clue.

## Polish Card Copy

The deck must use the official Polish location and role names from the live locale JSON.

Approved player-aid copy for the back layout:

- Normal card:
  `Przekonaj innych, że nie jesteś szpiegiem i że wiesz, gdzie jesteście, ale uważaj, by nie zdradzić zbyt wiele. Szpieg próbuje odkryć lokalizację!`
- Spy card:
  `Musisz odkryć, jaka to lokalizacja, nie zdradzając, że jej nie znasz. Gdy uznasz, że już wiesz, odkryj kartę i podaj lokalizację.`

Note: the location and role names must stay aligned with the live locale. The short instruction copy
is approved as custom card text for this print deck.

## Print And Layout Assumptions

- Final physical size: `63 x 89 mm`
- The illustration generation stage should work on a larger canvas using the same aspect ratio.
- Layout is a separate stage and handles:
  - bleed
  - safe area
  - title placement
  - role placement
  - instruction placement
- Generated illustrations should preserve a quiet text area and avoid dense edge detail.

## Asset List

### AI-Generated Illustration Assets

- `1` shared front illustration
- `1` shared spy-back illustration
- `52` location illustrations, one per translated location

### Layout Assets

- `1` shared front layout template
- `1` normal-back layout template
- `1` spy-back layout template
- `1` data source mapping location key -> Polish location name -> Polish roles

### Production Outputs

- `439` normal role cards composed from layout plus location art
- `52` spy cards composed from layout plus shared spy-back art
- print-ready exports for the full `491`-card deck

## Browser Companion Requirement

The browser companion is the default visual decision surface for this work. It is not optional.

During implementation:

- show side-by-side visual options in the browser
- use browser screens for front, spy-back, and pilot location art decisions
- do not ask the user to choose art direction from text alone
- review a small pilot set visually before scaling to all `52` locations

Expected review order:

1. shared front options
2. shared spy-back options
3. pilot location set options, for example `Samolot`, `Kasyno`, `Szpital`, `Zoo`
4. full prompt-library rollout after visual lock

## Out Of Scope

- Baking typography into AI images
- Creating a unique illustration per role
- Generating the full `491` card faces directly in the image model
- Introducing new locations or custom roles beyond the current live site set

## Implementation Handoff

The next phase should produce:

- a concrete implementation plan
- the prompt template system for Nano Banana 2
- the concrete asset inventory grouped by illustration, layout, and final export
- browser-based visual checkpoints with real image options before mass generation
