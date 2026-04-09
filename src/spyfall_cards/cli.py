"""Command-line entry point for the Spyfall card toolkit."""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Sequence
from pathlib import Path

from waitress import serve

from spyfall_cards.locale_snapshot import (
    LOCALE_URL,
    export_editable_set,
    fetch_live_locale,
    group_location_names_by_set,
    load_locale_fixture,
    load_locale_source,
    merge_editable_set,
    parse_editable_set_text,
    summarize_locale,
    validate_complete_editable_set,
    validate_expected_summary,
    write_locale_snapshot,
    write_locale_source,
)
from spyfall_cards.manifest import (
    build_card_manifest,
    build_location_manifest,
    write_manifest_json,
)
from spyfall_cards.print_export import write_print_exports
from spyfall_cards.prompts import (
    build_front_prompt,
    build_location_prompts,
    build_location_template,
    build_spy_back_prompt,
    write_json,
    write_text,
)
from spyfall_cards.review_pages import (
    build_front_review_html,
    build_pilot_review_html,
    build_spy_back_review_html,
    write_review_page,
)
from spyfall_cards.webapp import create_app


def _snapshot_locale(args: argparse.Namespace) -> int:
    data = fetch_live_locale(args.url)
    summary = summarize_locale(data)
    validate_expected_summary(summary)
    write_locale_snapshot(data, args.output)
    print(
        "Snapshot saved:",
        args.output,
        f"locations={summary.location_count}",
        f"roles={summary.total_role_cards}",
        f"spies={summary.spy_cards}",
        f"total={summary.total_cards}",
    )
    return 0


def _build_location_manifest(args: argparse.Namespace) -> int:
    locale = load_locale_fixture(args.input)
    manifest = build_location_manifest(locale)
    write_manifest_json(manifest, args.output)
    print(f"Location manifest saved: {args.output} entries={len(manifest)}")
    return 0


def _build_card_manifest(args: argparse.Namespace) -> int:
    locale = load_locale_fixture(args.input)
    manifest = build_card_manifest(locale)
    write_manifest_json(manifest, args.output)
    print(
        f"Card manifest saved: {args.output} "
        f"normal={len(manifest.normal_cards)} spies={len(manifest.spy_cards)}"
    )
    return 0


def _build_prompts(args: argparse.Namespace) -> int:
    locale = load_locale_fixture(args.input)
    location_prompts = build_location_prompts(locale)
    write_text(args.front_output, build_front_prompt())
    write_text(args.spy_output, build_spy_back_prompt())
    write_text(args.template_output, build_location_template())
    write_json(args.location_output, location_prompts)
    print(
        "Prompt artifacts saved:",
        args.front_output,
        args.spy_output,
        args.template_output,
        args.location_output,
        f"locations={len(location_prompts)}",
    )
    return 0


def _build_print_pages(args: argparse.Namespace) -> int:
    locale_source = load_locale_source(args.input)
    manifest = build_card_manifest(locale_source.locale)
    selected_sets = {
        set_name
        for location_sets in locale_source.location_sets.values()
        for set_name in location_sets
    }
    fronts_path, backs_path, interleaved_path, reference_path = write_print_exports(
        manifest,
        args.output_dir,
        Path("."),
        [
            (_set_label(set_name), location_names)
            for set_name, location_names in group_location_names_by_set(
                locale_source,
                selected_sets,
            )
        ],
    )
    print(
        "Print pages saved:",
        fronts_path,
        backs_path,
        interleaved_path,
        reference_path,
        f"normal={len(manifest.normal_cards)}",
        f"spies={len(manifest.spy_cards)}",
    )
    return 0


def _set_label(set_name: str) -> str:
    labels = {
        "spyfall1": "Spyfall 1",
        "spyfall2": "Spyfall 2",
    }
    if set_name in labels:
        return labels[set_name]
    spaced_name = re.sub(r"([A-Za-z])([0-9])", r"\1 \2", set_name)
    return spaced_name.replace("_", " ").replace("-", " ").title()


def _build_review_pages(args: argparse.Namespace) -> int:
    front_html = build_front_review_html(
        ["docs/graphics/front-a.png", "docs/graphics/front-b.png", "docs/graphics/front-c.png"]
    )
    spy_html = build_spy_back_review_html(
        ["docs/graphics/spy-a.png", "docs/graphics/spy-b.png", "docs/graphics/spy-c.png"]
    )
    pilot_html = build_pilot_review_html(
        {
            "Samolot": ["docs/graphics/samolot-a.png", "docs/graphics/samolot-b.png"],
            "Kasyno": ["docs/graphics/kasyno-a.png", "docs/graphics/kasyno-b.png"],
            "Szpital": ["docs/graphics/szpital-a.png", "docs/graphics/szpital-b.png"],
            "Zoo": ["docs/graphics/zoo-a.png", "docs/graphics/zoo-b.png"],
        }
    )
    write_review_page(front_html, args.front_output)
    write_review_page(spy_html, args.spy_output)
    write_review_page(pilot_html, args.pilot_output)
    print(
        "Review pages saved:",
        args.front_output,
        args.spy_output,
        args.pilot_output,
    )
    return 0


def _export_spyfall1_edit(args: argparse.Namespace) -> int:
    source = load_locale_source(args.input)
    exported = export_editable_set(source, "spyfall1")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(exported, encoding="utf-8")
    print(f"Spyfall 1 editable export saved: {args.output}")
    return 0


def _import_spyfall1_edit(args: argparse.Namespace) -> int:
    source = load_locale_source(args.source)
    edits = parse_editable_set_text(args.input.read_text(encoding="utf-8"))
    validate_complete_editable_set(source, "spyfall1", edits)
    merged = merge_editable_set(source, "spyfall1", edits)
    write_locale_source(merged, args.output)
    print(f"Spyfall 1 editable export imported: {args.output}")
    return 0


def _serve(args: argparse.Namespace) -> int:
    app = create_app(args.input, Path("."))
    serve(app, host=args.host, port=args.port)
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Build the top-level argument parser."""
    parser = argparse.ArgumentParser(
        prog="spyfall-cards",
        description="Prepare Spyfall card assets, prompts, and review artifacts.",
    )
    subparsers = parser.add_subparsers(dest="command")

    snapshot_parser = subparsers.add_parser(
        "snapshot-locale",
        help="Fetch the official Polish Spyfall locale and store a local snapshot.",
    )
    snapshot_parser.add_argument("--url", default=LOCALE_URL)
    snapshot_parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/source/spyfall_pl_PL.json"),
    )
    snapshot_parser.set_defaults(handler=_snapshot_locale)

    location_manifest_parser = subparsers.add_parser(
        "build-location-manifest",
        help="Build the translated location manifest from the frozen locale snapshot.",
    )
    location_manifest_parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/source/spyfall_pl_PL.json"),
    )
    location_manifest_parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/generated/location_manifest.json"),
    )
    location_manifest_parser.set_defaults(handler=_build_location_manifest)

    card_manifest_parser = subparsers.add_parser(
        "build-card-manifest",
        help="Build the full printed card manifest from the frozen locale snapshot.",
    )
    card_manifest_parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/source/spyfall_pl_PL.json"),
    )
    card_manifest_parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/generated/card_manifest.json"),
    )
    card_manifest_parser.set_defaults(handler=_build_card_manifest)

    prompts_parser = subparsers.add_parser(
        "build-prompts",
        help="Build shared and per-location prompt artifacts for image generation.",
    )
    prompts_parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/source/spyfall_pl_PL.json"),
    )
    prompts_parser.add_argument(
        "--front-output",
        type=Path,
        default=Path("data/prompts/front.txt"),
    )
    prompts_parser.add_argument(
        "--spy-output",
        type=Path,
        default=Path("data/prompts/spy_back.txt"),
    )
    prompts_parser.add_argument(
        "--template-output",
        type=Path,
        default=Path("data/prompts/location_template.txt"),
    )
    prompts_parser.add_argument(
        "--location-output",
        type=Path,
        default=Path("data/prompts/location_prompts.json"),
    )
    prompts_parser.set_defaults(handler=_build_prompts)

    print_parser = subparsers.add_parser(
        "build-print-pages",
        help="Build A4 browser-printable front and back sheet HTML from the approved deck.",
    )
    print_parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/source/spyfall_pl_PL.json"),
    )
    print_parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/generated/print"),
    )
    print_parser.set_defaults(handler=_build_print_pages)

    review_parser = subparsers.add_parser(
        "build-review-pages",
        help="Build browser companion HTML pages for visual review checkpoints.",
    )
    review_parser.add_argument(
        "--front-output",
        type=Path,
        default=Path("data/generated/review/front_options.html"),
    )
    review_parser.add_argument(
        "--spy-output",
        type=Path,
        default=Path("data/generated/review/spy_back_options.html"),
    )
    review_parser.add_argument(
        "--pilot-output",
        type=Path,
        default=Path("data/generated/review/pilot_locations.html"),
    )
    review_parser.set_defaults(handler=_build_review_pages)

    export_spyfall1_parser = subparsers.add_parser(
        "export-spyfall1-edit",
        help="Export Spyfall 1 locations and roles to a plain-text edit file.",
    )
    export_spyfall1_parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/source/spyfall_pl_PL.json"),
    )
    export_spyfall1_parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/generated/spyfall1-edit.txt"),
    )
    export_spyfall1_parser.set_defaults(handler=_export_spyfall1_edit)

    import_spyfall1_parser = subparsers.add_parser(
        "import-spyfall1-edit",
        help="Import a plain-text Spyfall 1 edit file back into the structured locale source.",
    )
    import_spyfall1_parser.add_argument(
        "--source",
        type=Path,
        default=Path("data/source/spyfall_pl_PL.json"),
    )
    import_spyfall1_parser.add_argument(
        "--input",
        type=Path,
        required=True,
    )
    import_spyfall1_parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/source/spyfall_pl_PL.updated.json"),
    )
    import_spyfall1_parser.set_defaults(handler=_import_spyfall1_edit)

    serve_parser = subparsers.add_parser(
        "serve",
        help="Run the in-memory Flask server for print pages and navigation.",
    )
    serve_parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/source/spyfall_pl_PL.json"),
    )
    serve_parser.add_argument("--host", default="0.0.0.0")
    serve_parser.add_argument("--port", type=int, default=63118)
    serve_parser.set_defaults(handler=_serve)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Parse arguments and return the process exit code."""
    parser = build_parser()
    try:
        args = parser.parse_args(list(argv) if argv is not None else None)
    except SystemExit as exc:
        if isinstance(exc.code, int):
            return exc.code
        if exc.code is None:
            return 0
        return 1
    handler = getattr(args, "handler", None)
    if handler is None:
        return 0
    return handler(args)


def run() -> None:
    """Run the CLI entry point."""
    raise SystemExit(main(sys.argv[1:]))
