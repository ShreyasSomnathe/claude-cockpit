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


def is_pid_alive(pid: int) -> bool:
    """Cross-platform PID liveness check.

    Unix: os.kill(pid, 0) — raises OSError if the process doesn't exist.
    Windows: tasklist /FI "PID eq N" — parses the output.
    """
    if pid <= 0:
        return False
    if sys.platform == "win32":
        try:
            result = subprocess.run(
                ["tasklist", "/FI", f"PID eq {pid}", "/NH", "/FO", "CSV"],
                capture_output=True, text=True, timeout=5,
            )
            return str(pid) in result.stdout
        except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
            return False
    try:
        os.kill(pid, 0)
        return True
    except (ProcessLookupError, PermissionError):
        return False
    except OSError:
        return False


def discover_sessions(include_dead: bool = False) -> List[SessionSnapshot]:
    """Scan ~/.claude/sessions/*.json and build a SessionSnapshot per live session.

    Args:
        include_dead: if True, include sessions whose PID is no longer running.
    """
    snapshots: List[SessionSnapshot] = []
    sdir = paths.sessions_dir()
    if not sdir.exists():
        return snapshots

    for sf in sdir.glob("*.json"):
        try:
            with open(sf, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, json.JSONDecodeError):
            continue

        sid = data.get("sessionId", "")
        pid = int(data.get("pid", 0) or 0)
        started_ms = data.get("startedAt", 0) or 0
        if not sid:
            continue

        alive = is_pid_alive(pid)
        if not alive and not include_dead:
            continue

        stats = parse_transcript(sid)
        max_ctx = max_context_for(stats.model)
        latest = stats.latest_context
        pct = (latest / max_ctx) if max_ctx else 0.0
        zone = zone_for(pct)
        started_at = datetime.fromtimestamp(started_ms / 1000, tz=timezone.utc)

        snapshots.append(SessionSnapshot(
            session_id=sid,
            pid=pid,
            started_at=started_at,
            is_alive=alive,
            model=stats.model,
            turns=stats.assistant_turns,
            user_turns=stats.user_turns,
            input_tokens=stats.input_tokens,
            output_tokens=stats.output_tokens,
            cache_read_tokens=stats.cache_read_tokens,
            cache_creation_tokens=stats.cache_creation_tokens,
            total_tokens=(
                stats.input_tokens + stats.output_tokens
                + stats.cache_read_tokens + stats.cache_creation_tokens
            ),
            latest_context=latest,
            max_context=max_ctx,
            context_pct=round(pct, 4),
            zone=zone,
        ))

    snapshots.sort(key=lambda s: s.context_pct, reverse=True)
    return snapshots
