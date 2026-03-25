"""Command-line entry point for the Spyfall card toolkit."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from spyfall_cards.locale_snapshot import (
    LOCALE_URL,
    fetch_live_locale,
    load_locale_fixture,
    summarize_locale,
    validate_expected_summary,
    write_locale_snapshot,
)
from spyfall_cards.manifest import (
    build_card_manifest,
    build_location_manifest,
    write_manifest_json,
)
from spyfall_cards.prompts import (
    build_front_prompt,
    build_location_prompts,
    build_location_template,
    build_spy_back_prompt,
    write_json,
    write_text,
)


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
