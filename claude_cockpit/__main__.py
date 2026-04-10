"""Entry point for `claude-cockpit` command and `python -m claude_cockpit`."""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from . import __version__


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="claude-cockpit",
        description="Real-time context monitor for Claude Code sessions.",
    )
    p.add_argument("--version", action="version", version=f"claude-cockpit {__version__}")
    p.add_argument("--cli", action="store_true",
                   help="run terminal watch mode instead of the dashboard")
    p.add_argument("--demo", action="store_true",
                   help="use synthetic demo sessions (no Claude Code required)")
    p.add_argument("--port", type=int, default=7777,
                   help="dashboard port (default: 7777)")
    p.add_argument("--no-browser", action="store_true",
                   help="don't auto-open a browser")
    p.add_argument("--once", action="store_true",
                   help="[cli] render once and exit")
    p.add_argument("--json", action="store_true",
                   help="[cli] emit JSON to stdout and exit")
    p.add_argument("--all", action="store_true",
                   help="[cli] include dead sessions")
    p.add_argument("--interval", type=int, default=5,
                   help="[cli] watch refresh interval seconds")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cli:
        from .cli import run
        run(args)
    else:
        from .dashboard import run
        run(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
