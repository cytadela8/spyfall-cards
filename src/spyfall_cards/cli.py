"""Command-line entry point for the Spyfall card toolkit."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence


def build_parser() -> argparse.ArgumentParser:
    """Build the top-level argument parser."""
    return argparse.ArgumentParser(
        prog="spyfall-cards",
        description="Prepare Spyfall card assets, prompts, and review artifacts.",
    )


def main(argv: Sequence[str] | None = None) -> int:
    """Parse arguments and return the process exit code."""
    parser = build_parser()
    try:
        parser.parse_args(list(argv) if argv is not None else None)
    except SystemExit as exc:
        if isinstance(exc.code, int):
            return exc.code
        if exc.code is None:
            return 0
        return 1
    return 0


def run() -> None:
    """Run the CLI entry point."""
    raise SystemExit(main(sys.argv[1:]))
