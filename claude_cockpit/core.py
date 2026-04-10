"""Core session discovery, transcript parsing, and zone logic.

Pure functions from filesystem -> SessionSnapshot. No mutable global state,
no hidden file writes. Dashboard and CLI both consume from here.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import List, Literal

from . import paths

Zone = Literal["green", "yellow", "orange", "red"]

# Empirical degradation thresholds observed on 1M Opus. README documents these.
ZONE_THRESHOLDS: tuple = (0.40, 0.65, 0.80)


@dataclass(frozen=True)
class TranscriptStats:
    """Aggregate counts from a full transcript walk."""
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_creation_tokens: int = 0
    assistant_turns: int = 0
    user_turns: int = 0
    model: str = "unknown"
    last_activity: str = ""
    latest_context: int = 0


@dataclass(frozen=True)
class SessionSnapshot:
    """Everything the UIs need to render one session."""
    session_id: str
    pid: int
    started_at: datetime
    is_alive: bool
    model: str
    turns: int
    user_turns: int
    input_tokens: int
    output_tokens: int
    cache_read_tokens: int
    cache_creation_tokens: int
    total_tokens: int
    latest_context: int
    max_context: int
    context_pct: float
    zone: Zone

    def to_json(self) -> dict:
        d = asdict(self)
        d["started_at"] = self.started_at.isoformat()
        return d
