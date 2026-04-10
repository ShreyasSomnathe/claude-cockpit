"""Fake session generator for --demo mode.

Everything here is synthetic. Random PIDs, synthetic session IDs, fake CWDs.
Never reads real ~/.claude state. Used by the dashboard's --demo flag and
by scripts/capture.py for screenshots.
"""

from __future__ import annotations

import math
import secrets
from datetime import datetime, timedelta, timezone
from typing import List

from .core import SessionSnapshot, max_context_for, zone_for

# Synthetic demo sessions — chosen to span all four zones
_DEMO_SEED = [
    {"cwd": "~/projects/example-app", "model": "claude-opus-4-6[1m]", "pct_target": 0.18},
    {"cwd": "~/work/my-service",      "model": "claude-opus-4-6[1m]", "pct_target": 0.52},
    {"cwd": "~/hack/weekend-toy",     "model": "claude-opus-4-6[1m]", "pct_target": 0.73},
    {"cwd": "~/legacy/crunch",        "model": "claude-opus-4-6[1m]", "pct_target": 0.88},
]


def _fake_pid(i: int) -> int:
    # 4-digit PIDs, deterministic per slot, not real processes
    return 4000 + i * 11


def _fake_session_id() -> str:
    return secrets.token_hex(6)


def snapshots(cycle_phase: float = 0.0) -> List[SessionSnapshot]:
    """Return a list of fake SessionSnapshot objects.

    cycle_phase (0.0-1.0) slowly shifts zone targets so animated GIFs show the
    color transitions. Dashboards in demo mode pass `time.monotonic() % 30 / 30`.
    """
    out: List[SessionSnapshot] = []
    now = datetime.now(timezone.utc)
    for i, seed in enumerate(_DEMO_SEED):
        max_ctx = max_context_for(seed["model"])
        wobble = 0.05 * math.sin(2 * math.pi * (cycle_phase + i * 0.25))
        pct = max(0.0, min(0.99, seed["pct_target"] + wobble))
        latest = int(pct * max_ctx)
        out.append(SessionSnapshot(
            session_id=_fake_session_id(),
            pid=_fake_pid(i),
            started_at=now - timedelta(minutes=15 + i * 8),
            is_alive=True,
            model=seed["model"],
            turns=40 + i * 12,
            user_turns=40 + i * 12,
            input_tokens=int(latest * 0.08),
            output_tokens=int(latest * 0.03),
            cache_read_tokens=int(latest * 0.75),
            cache_creation_tokens=int(latest * 0.14),
            total_tokens=latest,
            latest_context=latest,
            max_context=max_ctx,
            context_pct=round(pct, 4),
            zone=zone_for(pct),
        ))
    out.sort(key=lambda s: s.context_pct, reverse=True)
    return out
