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


def max_context_for(model: str) -> int:
    """Detect the context window size from a model identifier.

    1M if the model is Opus 4.6 or explicitly tagged [1m], else 200k (current
    Anthropic default for Sonnet/Haiku).
    """
    if not model:
        return 200_000
    m = model.lower()
    if "[1m]" in m or "opus-4-6" in m:
        return 1_000_000
    return 200_000


def zone_for(pct: float) -> Zone:
    """Map a context-usage percentage (0.0-1.0+) to a zone label."""
    y, o, r = ZONE_THRESHOLDS
    if pct < y:
        return "green"
    if pct < o:
        return "yellow"
    if pct < r:
        return "orange"
    return "red"


def parse_transcript(session_id: str) -> TranscriptStats:
    """Walk a session's JSONL transcript and return aggregate stats.

    Malformed JSON lines are skipped silently (Claude Code transcripts can have
    partial writes mid-rotation). Returns zeroed TranscriptStats if the transcript
    file is missing.
    """
    path = paths.find_transcript(session_id)
    if path is None or not path.exists():
        return TranscriptStats()

    input_t = output_t = cache_r = cache_w = 0
    a_turns = u_turns = 0
    model = "unknown"
    last_activity = ""
    last_usage: dict = {}

    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    msg = json.loads(line)
                except json.JSONDecodeError:
                    continue

                t = msg.get("type", "")
                ts = msg.get("timestamp", "")

                if t == "user":
                    u_turns += 1
                    if ts:
                        last_activity = ts
                elif t == "assistant":
                    a_turns += 1
                    if ts:
                        last_activity = ts
                    inner = msg.get("message", {})
                    usage = inner.get("usage", {}) or {}
                    if usage:
                        input_t += usage.get("input_tokens", 0)
                        output_t += usage.get("output_tokens", 0)
                        cache_r += usage.get("cache_read_input_tokens", 0)
                        cache_w += usage.get("cache_creation_input_tokens", 0)
                        last_usage = usage
                    m = inner.get("model", "")
                    if m:
                        model = m
    except OSError:
        return TranscriptStats()

    latest = (
        last_usage.get("input_tokens", 0)
        + last_usage.get("cache_read_input_tokens", 0)
        + last_usage.get("cache_creation_input_tokens", 0)
        + last_usage.get("output_tokens", 0)
    )

    return TranscriptStats(
        input_tokens=input_t,
        output_tokens=output_t,
        cache_read_tokens=cache_r,
        cache_creation_tokens=cache_w,
        assistant_turns=a_turns,
        user_turns=u_turns,
        model=model,
        last_activity=last_activity,
        latest_context=latest,
    )
