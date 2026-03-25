"""Command-line entry point for the Spyfall card toolkit."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from spyfall_cards.locale_snapshot import (
    LOCALE_URL,
    fetch_live_locale,
    summarize_locale,
    validate_expected_summary,
    write_locale_snapshot,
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
    return 0


def run() -> None:
    """Run the CLI entry point."""
    raise SystemExit(main(sys.argv[1:]))
