"""Terminal watch-mode UI for claude-cockpit.

Uses ANSI colors. Reads from core.discover_sessions(). No new deps.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from typing import List

from . import demo as demo_mod
from .core import SessionSnapshot, discover_sessions

# Windows consoles default to cp1252; force UTF-8 so block glyphs render
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
ORANGE = "\033[33m"
RED = "\033[91m"
CYAN = "\033[96m"
CLEAR = "\033[2J\033[H"

ZONE_COLORS = {"green": GREEN, "yellow": YELLOW, "orange": ORANGE, "red": RED}
ZONE_NOTES = {
    "green":  "Full performance",
    "yellow": "Mid-context recall may slip",
    "orange": "Compression active - start fresh for precision work",
    "red":    "Near limit - hallucination risk, start a new conversation",
}


def format_tokens(n: int) -> str:
    if n >= 1_000_000:
        return f"{n/1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n/1_000:.0f}k"
    return str(n)


def format_age(dt: datetime) -> str:
    now = datetime.now(timezone.utc)
    delta = now - dt
    h = int(delta.total_seconds() // 3600)
    m = int((delta.total_seconds() % 3600) // 60)
    return f"{h}h{m}m" if h else f"{m}m"


def bar(pct: float, width: int = 30) -> str:
    filled = int(pct * width)
    out = ""
    for i in range(width):
        pos = i / width
        if pos < 0.40:
            c = GREEN
        elif pos < 0.65:
            c = YELLOW
        elif pos < 0.80:
            c = ORANGE
        else:
            c = RED
        out += f"{c}\u2588{RESET}" if i < filled else f"{DIM}\u2591{RESET}"
    return out


def render(snapshots: List[SessionSnapshot]) -> None:
    print(f"{BOLD}{CYAN}  claude-cockpit - live context monitor{RESET}")
    print(f"  {DIM}{datetime.now().strftime('%H:%M:%S')}  "
          f"{sum(1 for s in snapshots if s.is_alive)} active session(s){RESET}\n")

    if not snapshots:
        print(f"  {DIM}No active sessions. Try --demo to see the dashboard in action.{RESET}\n")
        return

    for i, s in enumerate(snapshots, 1):
        zc = ZONE_COLORS[s.zone]
        print(f"  {BOLD}Session {i}{RESET}  PID:{s.pid}  Age:{format_age(s.started_at)}  "
              f"{DIM}{s.session_id[:12]}{RESET}")
        print(f"  {bar(s.context_pct)}  {zc}{s.context_pct*100:5.1f}%{RESET}  "
              f"({format_tokens(s.latest_context)} / {format_tokens(s.max_context)})")
        print(f"    {BOLD}Turns:{RESET} {s.user_turns}u / {s.turns}a   "
              f"{BOLD}Model:{RESET} {s.model}")
        print(f"    {BOLD}In:{RESET} {format_tokens(s.input_tokens):>6}  "
              f"{BOLD}Out:{RESET} {format_tokens(s.output_tokens):>6}  "
              f"{BOLD}CR:{RESET} {format_tokens(s.cache_read_tokens):>6}  "
              f"{BOLD}CW:{RESET} {format_tokens(s.cache_creation_tokens):>6}")
        print(f"    {zc}\u25A0 {s.zone.upper()}{RESET} - {ZONE_NOTES[s.zone]}")
        print(f"  {'-'*66}\n")


def run(args: argparse.Namespace) -> None:
    if args.demo:
        def source() -> List[SessionSnapshot]:
            return demo_mod.snapshots(time.monotonic() % 30 / 30)
    else:
        def source() -> List[SessionSnapshot]:
            return discover_sessions(include_dead=args.all)

    if args.json:
        snaps = source()
        print(json.dumps([s.to_json() for s in snaps], indent=2))
        return

    if args.once:
        render(source())
        return

    try:
        while True:
            sys.stdout.write(CLEAR)
            render(source())
            print(f"  {DIM}Refreshing every {args.interval}s. Ctrl+C to quit.{RESET}")
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print(f"\n{DIM}stopped.{RESET}")
