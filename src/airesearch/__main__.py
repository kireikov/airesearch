"""CLI entry: `python -m airesearch`."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .runner import run


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="airesearch")
    p.add_argument("--topics", default="config/topics.yaml", type=Path)
    p.add_argument("--sources", default="config/sources.yaml", type=Path)
    p.add_argument("--settings", default="config/settings.yaml", type=Path)
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Use offline stub scorer — no LLM calls, no keys required.",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    run(
        topics_path=args.topics,
        sources_path=args.sources,
        settings_path=args.settings,
        dry_run=args.dry_run,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
