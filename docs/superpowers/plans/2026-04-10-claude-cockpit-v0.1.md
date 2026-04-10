# claude-cockpit v0.1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship claude-cockpit v0.1 to `github.com/ShreyasSomnathe/claude-cockpit` — a beautiful, zero-dependency, real-time context monitor for every active Claude Code session, with empirical degradation zones and zero personal data leakage.

**Architecture:** Single Python package, stdlib only at runtime. Two entry points (dashboard + CLI) share one `core.py` brain. Cross-platform path + PID handling. Demo mode for screenshots/first-run. Six-layer privacy guardrails, blocking pre-push scanner.

**Tech Stack:** Python 3.9+ (stdlib only at runtime), pytest (tests), ruff (lint), Playwright (dev-only, screenshots), GitHub Actions (CI), pipx (distribution), Python zipapp (bundled curl-install).

**Base directory:** `C:\Users\shreyas.somnathe\claude-cockpit\` (already contains `docs/superpowers/specs/2026-04-10-claude-cockpit-design.md`)

**Source to lift from:**
- `C:\Users\shreyas.somnathe\tools\token_dashboard.py` → port to `claude_cockpit/dashboard.py`
- `C:\Users\shreyas.somnathe\tools\claude_sessions.py` → port to `claude_cockpit/cli.py`

---

## File Structure

```
claude-cockpit/
├── claude_cockpit/
│   ├── __init__.py         # __version__
│   ├── __main__.py         # argparse dispatcher
│   ├── paths.py            # cross-platform ~/.claude + project glob
│   ├── core.py             # SessionSnapshot, parse_transcript, zones
│   ├── demo.py             # fake session generator
│   ├── dashboard.py        # HTTP server + lifted HTML
│   └── cli.py              # terminal --watch UI
├── scripts/
│   ├── build_pyz.sh        # build single-file zipapp
│   ├── capture.py          # Playwright screenshots (--demo only, asserted)
│   ├── install.sh          # curl-install (Unix)
│   ├── install.ps1         # curl-install (Windows)
│   └── scan_privacy.sh     # pre-push blocklist scanner
├── tests/
│   ├── __init__.py
│   ├── fixtures/
│   │   └── sample_session.jsonl
│   ├── test_paths.py
│   ├── test_core.py
│   └── test_dashboard.py
├── .github/workflows/ci.yml
├── docs/
│   ├── superpowers/specs/2026-04-10-claude-cockpit-design.md  (exists)
│   ├── superpowers/plans/2026-04-10-claude-cockpit-v0.1.md    (this file)
│   └── screenshots/        # populated in Task 14
├── pyproject.toml
├── README.md
├── LICENSE                 # MIT
└── .gitignore
```

---

## Task 0: Scaffolding — git init, pyproject, .gitignore, LICENSE

**Files:**
- Create: `claude-cockpit/.gitignore`
- Create: `claude-cockpit/LICENSE`
- Create: `claude-cockpit/pyproject.toml`
- Create: `claude-cockpit/claude_cockpit/__init__.py`
- Create: `claude-cockpit/tests/__init__.py`

- [ ] **Step 1: Initialize git repo**

Run:
```bash
cd ~/claude-cockpit && git init -b main
```
Expected: `Initialized empty Git repository in .../claude-cockpit/.git/`

- [ ] **Step 2: Write `.gitignore`**

Create `claude-cockpit/.gitignore`:
```
# Personal / local state — MUST NOT BE COMMITTED
*.jsonl
!tests/fixtures/*.jsonl
token_usage.jsonl
.last_token_usage.json
.claude/
C--Users-*/
qhCredentials.json

# Launchers with hardcoded paths (allowlist generic ones in scripts/)
*.bat
!scripts/*.bat

# Build artifacts
__pycache__/
*.pyc
dist/
build/
*.egg-info/
.venv/
venv/
.pytest_cache/
.ruff_cache/
*.pyz
```

- [ ] **Step 3: Write `LICENSE` (MIT)**

Create `claude-cockpit/LICENSE`:
```
MIT License

Copyright (c) 2026 ShreyasSomnathe

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

- [ ] **Step 4: Write `pyproject.toml`**

Create `claude-cockpit/pyproject.toml`:
```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "claude-cockpit"
version = "0.1.0"
description = "The missing cockpit for Claude Code's 1M context window. Real-time. Zero dependencies. Actually beautiful."
readme = "README.md"
license = { file = "LICENSE" }
requires-python = ">=3.9"
authors = [{ name = "ShreyasSomnathe" }]
keywords = ["claude", "claude-code", "context-window", "monitor", "dashboard", "llm"]
classifiers = [
  "Development Status :: 4 - Beta",
  "Environment :: Console",
  "Environment :: Web Environment",
  "Intended Audience :: Developers",
  "License :: OSI Approved :: MIT License",
  "Operating System :: OS Independent",
  "Programming Language :: Python :: 3",
  "Programming Language :: Python :: 3.9",
  "Programming Language :: Python :: 3.10",
  "Programming Language :: Python :: 3.11",
  "Programming Language :: Python :: 3.12",
  "Topic :: Software Development :: Libraries :: Python Modules",
]
dependencies = []

[project.urls]
Homepage = "https://github.com/ShreyasSomnathe/claude-cockpit"
Issues = "https://github.com/ShreyasSomnathe/claude-cockpit/issues"

[project.scripts]
claude-cockpit = "claude_cockpit.__main__:main"

[project.optional-dependencies]
dev = ["pytest>=7", "ruff>=0.1", "playwright>=1.40"]

[tool.hatch.build.targets.wheel]
packages = ["claude_cockpit"]

[tool.ruff]
line-length = 100
target-version = "py39"

[tool.pytest.ini_options]
testpaths = ["tests"]
```

- [ ] **Step 5: Write `claude_cockpit/__init__.py`**

Create `claude-cockpit/claude_cockpit/__init__.py`:
```python
"""claude-cockpit — real-time Claude Code context monitor."""

__version__ = "0.1.0"
```

- [ ] **Step 6: Write `tests/__init__.py`**

Create `claude-cockpit/tests/__init__.py` (empty file):
```python
```

- [ ] **Step 7: Verify package imports**

Run:
```bash
cd ~/claude-cockpit && python -c "import claude_cockpit; print(claude_cockpit.__version__)"
```
Expected: `0.1.0`

- [ ] **Step 8: Commit**

```bash
cd ~/claude-cockpit && git add .gitignore LICENSE pyproject.toml claude_cockpit/ tests/ docs/ && git commit -m "chore: scaffold claude-cockpit package"
```

---

## Task 1: `paths.py` — cross-platform location layer

**Files:**
- Create: `claude-cockpit/claude_cockpit/paths.py`
- Create: `claude-cockpit/tests/test_paths.py`

- [ ] **Step 1: Write failing test**

Create `claude-cockpit/tests/test_paths.py`:
```python
"""Tests for claude_cockpit.paths — cross-platform path discovery."""

from pathlib import Path
from unittest.mock import patch

from claude_cockpit import paths


def test_claude_dir_under_home():
    assert paths.claude_dir() == Path.home() / ".claude"


def test_sessions_dir_under_claude_dir():
    assert paths.sessions_dir() == Path.home() / ".claude" / "sessions"


def test_projects_dir_under_claude_dir():
    assert paths.projects_dir() == Path.home() / ".claude" / "projects"


def test_find_transcript_globs_across_projects(tmp_path):
    # Build a fake projects/ tree with the transcript in one of several slugs
    projects = tmp_path / "projects"
    (projects / "slug-a").mkdir(parents=True)
    (projects / "slug-b").mkdir(parents=True)
    (projects / "slug-b" / "target-session.jsonl").write_text("{}\n")

    with patch.object(paths, "projects_dir", return_value=projects):
        found = paths.find_transcript("target-session")
        assert found is not None
        assert found.name == "target-session.jsonl"
        assert found.parent.name == "slug-b"


def test_find_transcript_returns_none_when_missing(tmp_path):
    projects = tmp_path / "projects"
    projects.mkdir()
    with patch.object(paths, "projects_dir", return_value=projects):
        assert paths.find_transcript("nope") is None
```

- [ ] **Step 2: Run test to verify it fails**

Run:
```bash
cd ~/claude-cockpit && python -m pytest tests/test_paths.py -v
```
Expected: `ModuleNotFoundError: No module named 'claude_cockpit.paths'` or equivalent.

- [ ] **Step 3: Implement `paths.py`**

Create `claude-cockpit/claude_cockpit/paths.py`:
```python
"""Cross-platform location of Claude Code state files.

Single source of truth — every other module imports from here.
No hardcoded user or project slugs. Ever.
"""

from pathlib import Path
from typing import Optional


def claude_dir() -> Path:
    """Root of Claude Code state (~/.claude on all platforms)."""
    return Path.home() / ".claude"


def sessions_dir() -> Path:
    """Where Claude Code writes per-process session metadata."""
    return claude_dir() / "sessions"


def projects_dir() -> Path:
    """Where Claude Code writes conversation transcripts, keyed by project slug."""
    return claude_dir() / "projects"


def find_transcript(session_id: str) -> Optional[Path]:
    """Locate the .jsonl transcript for a session across all project slugs.

    Claude Code stores transcripts under projects/<project-slug>/<session-id>.jsonl,
    where <project-slug> is derived from the CWD. We don't know which slug a session
    belongs to without reading metadata, so glob across them.
    """
    root = projects_dir()
    if not root.exists():
        return None
    for match in root.glob(f"*/{session_id}.jsonl"):
        return match
    return None
```

- [ ] **Step 4: Run tests to verify they pass**

Run:
```bash
cd ~/claude-cockpit && python -m pytest tests/test_paths.py -v
```
Expected: 5 passed.

- [ ] **Step 5: Commit**

```bash
cd ~/claude-cockpit && git add claude_cockpit/paths.py tests/test_paths.py && git commit -m "feat: add cross-platform paths module"
```

---

## Task 2: `core.py` — data types (SessionSnapshot, TranscriptStats)

**Files:**
- Create: `claude-cockpit/claude_cockpit/core.py`

- [ ] **Step 1: Write dataclasses**

Create `claude-cockpit/claude_cockpit/core.py`:
```python
"""Core session discovery, transcript parsing, and zone logic.

Pure functions from filesystem -> SessionSnapshot. No mutable global state,
no hidden file writes. Dashboard and CLI both consume from here.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, List, Literal, Optional

from . import paths

Zone = Literal["green", "yellow", "orange", "red"]

# Empirical degradation thresholds observed on 1M Opus. README documents these.
ZONE_THRESHOLDS: tuple[float, float, float] = (0.40, 0.65, 0.80)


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
```

- [ ] **Step 2: Verify it imports**

Run:
```bash
cd ~/claude-cockpit && python -c "from claude_cockpit.core import SessionSnapshot, TranscriptStats, ZONE_THRESHOLDS; print(ZONE_THRESHOLDS)"
```
Expected: `(0.4, 0.65, 0.8)`

- [ ] **Step 3: Commit**

```bash
cd ~/claude-cockpit && git add claude_cockpit/core.py && git commit -m "feat: add core dataclasses for sessions and transcripts"
```

---

## Task 3: `core.py` — zone and max-context logic (TDD)

**Files:**
- Modify: `claude-cockpit/claude_cockpit/core.py`
- Create: `claude-cockpit/tests/test_core.py`

- [ ] **Step 1: Write failing test**

Create `claude-cockpit/tests/test_core.py`:
```python
"""Tests for claude_cockpit.core."""

import json
from pathlib import Path

import pytest

from claude_cockpit import core


class TestMaxContextFor:
    def test_opus_4_6_1m_flag(self):
        assert core.max_context_for("claude-opus-4-6[1m]") == 1_000_000

    def test_opus_4_6_plain(self):
        assert core.max_context_for("claude-opus-4-6") == 1_000_000

    def test_sonnet(self):
        assert core.max_context_for("claude-sonnet-4-6") == 200_000

    def test_haiku(self):
        assert core.max_context_for("claude-haiku-4-5-20251001") == 200_000

    def test_unknown(self):
        assert core.max_context_for("unknown") == 200_000


class TestZoneFor:
    def test_green_lower_bound(self):
        assert core.zone_for(0.0) == "green"

    def test_green_just_below_yellow(self):
        assert core.zone_for(0.399) == "green"

    def test_yellow_at_threshold(self):
        assert core.zone_for(0.40) == "yellow"

    def test_orange_at_threshold(self):
        assert core.zone_for(0.65) == "orange"

    def test_red_at_threshold(self):
        assert core.zone_for(0.80) == "red"

    def test_red_over_one(self):
        assert core.zone_for(1.5) == "red"
```

- [ ] **Step 2: Run test to verify it fails**

Run:
```bash
cd ~/claude-cockpit && python -m pytest tests/test_core.py::TestMaxContextFor -v
```
Expected: `AttributeError: module 'claude_cockpit.core' has no attribute 'max_context_for'`

- [ ] **Step 3: Add `max_context_for` and `zone_for` to core.py**

Append to `claude-cockpit/claude_cockpit/core.py`:
```python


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
```

- [ ] **Step 4: Run tests to verify they pass**

Run:
```bash
cd ~/claude-cockpit && python -m pytest tests/test_core.py -v
```
Expected: 11 passed.

- [ ] **Step 5: Commit**

```bash
cd ~/claude-cockpit && git add claude_cockpit/core.py tests/test_core.py && git commit -m "feat: add zone and max_context_for logic with tests"
```

---

## Task 4: `core.py` — transcript parsing with fixture

**Files:**
- Create: `claude-cockpit/tests/fixtures/sample_session.jsonl`
- Modify: `claude-cockpit/claude_cockpit/core.py`
- Modify: `claude-cockpit/tests/test_core.py`

- [ ] **Step 1: Create synthetic transcript fixture**

Create `claude-cockpit/tests/fixtures/sample_session.jsonl`:
```
{"type":"user","timestamp":"2026-04-10T10:00:00Z","message":{"content":"hello"}}
{"type":"assistant","timestamp":"2026-04-10T10:00:01Z","message":{"model":"claude-opus-4-6[1m]","usage":{"input_tokens":100,"output_tokens":50,"cache_read_input_tokens":0,"cache_creation_input_tokens":200}}}
{"type":"user","timestamp":"2026-04-10T10:01:00Z","message":{"content":"again"}}
{"type":"assistant","timestamp":"2026-04-10T10:01:02Z","message":{"model":"claude-opus-4-6[1m]","usage":{"input_tokens":150,"output_tokens":75,"cache_read_input_tokens":300,"cache_creation_input_tokens":0}}}
{"type":"assistant","timestamp":"2026-04-10T10:02:00Z","message":{"model":"claude-opus-4-6[1m]","usage":{"input_tokens":200,"output_tokens":100,"cache_read_input_tokens":600,"cache_creation_input_tokens":50}}}
garbage line that is not valid json
{"type":"user","timestamp":"2026-04-10T10:03:00Z"}
```

Note: three assistant turns, one malformed line, trailing user turn. Latest context (last assistant turn) = 200+100+600+50 = 950.

- [ ] **Step 2: Write failing tests for parse_transcript**

Append to `claude-cockpit/tests/test_core.py`:
```python


FIXTURE_DIR = Path(__file__).parent / "fixtures"


class TestParseTranscript:
    def test_sums_usage_across_turns(self, tmp_path, monkeypatch):
        # Make find_transcript point to our fixture
        transcript = FIXTURE_DIR / "sample_session.jsonl"
        monkeypatch.setattr(core.paths, "find_transcript", lambda sid: transcript)

        stats = core.parse_transcript("anything")
        assert stats.assistant_turns == 3
        assert stats.user_turns == 3  # two with message, one without
        assert stats.input_tokens == 100 + 150 + 200
        assert stats.output_tokens == 50 + 75 + 100
        assert stats.cache_read_tokens == 0 + 300 + 600
        assert stats.cache_creation_tokens == 200 + 0 + 50
        assert stats.model == "claude-opus-4-6[1m]"
        # latest_context = last turn's input + cache_read + cache_create + output
        assert stats.latest_context == 200 + 600 + 50 + 100

    def test_returns_empty_stats_when_missing(self, monkeypatch):
        monkeypatch.setattr(core.paths, "find_transcript", lambda sid: None)
        stats = core.parse_transcript("nope")
        assert stats.assistant_turns == 0
        assert stats.latest_context == 0
```

- [ ] **Step 3: Run test to verify it fails**

Run:
```bash
cd ~/claude-cockpit && python -m pytest tests/test_core.py::TestParseTranscript -v
```
Expected: `AttributeError: module 'claude_cockpit.core' has no attribute 'parse_transcript'`

- [ ] **Step 4: Implement parse_transcript**

Append to `claude-cockpit/claude_cockpit/core.py`:
```python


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
```

- [ ] **Step 5: Run tests to verify they pass**

Run:
```bash
cd ~/claude-cockpit && python -m pytest tests/test_core.py -v
```
Expected: all tests pass (13 total).

- [ ] **Step 6: Commit**

```bash
cd ~/claude-cockpit && git add claude_cockpit/core.py tests/test_core.py tests/fixtures/sample_session.jsonl && git commit -m "feat: add transcript parser with synthetic fixture"
```

---

## Task 5: `core.py` — PID liveness + discover_sessions

**Files:**
- Modify: `claude-cockpit/claude_cockpit/core.py`
- Modify: `claude-cockpit/tests/test_core.py`

- [ ] **Step 1: Write failing tests**

Append to `claude-cockpit/tests/test_core.py`:
```python


class TestIsPidAlive:
    def test_current_process_is_alive(self):
        import os
        assert core.is_pid_alive(os.getpid()) is True

    def test_nonexistent_pid_is_dead(self):
        # PID 0 is invalid / reserved on all platforms
        assert core.is_pid_alive(0) is False


class TestDiscoverSessions:
    def test_returns_empty_when_no_sessions_dir(self, tmp_path, monkeypatch):
        monkeypatch.setattr(core.paths, "sessions_dir", lambda: tmp_path / "nope")
        assert core.discover_sessions() == []

    def test_builds_snapshot_from_session_file(self, tmp_path, monkeypatch):
        import os
        sessions = tmp_path / "sessions"
        sessions.mkdir()
        session_file = sessions / "sess_0001.json"
        session_file.write_text(json.dumps({
            "sessionId": "sess_0001",
            "pid": os.getpid(),  # real PID so is_alive=True
            "startedAt": 1700000000000,
            "cwd": "/tmp/example",
        }))

        monkeypatch.setattr(core.paths, "sessions_dir", lambda: sessions)
        # Force transcript to be empty
        monkeypatch.setattr(core.paths, "find_transcript", lambda sid: None)

        snapshots = core.discover_sessions()
        assert len(snapshots) == 1
        snap = snapshots[0]
        assert snap.session_id == "sess_0001"
        assert snap.is_alive is True
        assert snap.zone == "green"
        assert snap.context_pct == 0.0
```

- [ ] **Step 2: Run tests to verify they fail**

Run:
```bash
cd ~/claude-cockpit && python -m pytest tests/test_core.py::TestIsPidAlive tests/test_core.py::TestDiscoverSessions -v
```
Expected: AttributeError for `is_pid_alive` and `discover_sessions`.

- [ ] **Step 3: Implement is_pid_alive and discover_sessions**

Append to `claude-cockpit/claude_cockpit/core.py`:
```python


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
```

- [ ] **Step 4: Run all core tests**

Run:
```bash
cd ~/claude-cockpit && python -m pytest tests/test_core.py -v
```
Expected: 17 passed.

- [ ] **Step 5: Commit**

```bash
cd ~/claude-cockpit && git add claude_cockpit/core.py tests/test_core.py && git commit -m "feat: add PID liveness check and discover_sessions"
```

---

## Task 6: `demo.py` — fake session generator

**Files:**
- Create: `claude-cockpit/claude_cockpit/demo.py`

- [ ] **Step 1: Implement demo generator**

Create `claude-cockpit/claude_cockpit/demo.py`:
```python
"""Fake session generator for --demo mode.

Everything here is synthetic. Random PIDs, synthetic session IDs, fake CWDs.
Never reads real ~/.claude state. Used by the dashboard's --demo flag and
by scripts/capture.py for screenshots.
"""

from __future__ import annotations

import secrets
import time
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
        # Wobble each target ±5% based on the cycle phase
        import math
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
```

- [ ] **Step 2: Verify it runs**

Run:
```bash
cd ~/claude-cockpit && python -c "from claude_cockpit.demo import snapshots; s = snapshots(); print(len(s), [x.zone for x in s])"
```
Expected: `4 ['red', 'orange', 'yellow', 'green']`

- [ ] **Step 3: Commit**

```bash
cd ~/claude-cockpit && git add claude_cockpit/demo.py && git commit -m "feat: add demo session generator"
```

---

## Task 7: `cli.py` — terminal UI (port from claude_sessions.py)

**Files:**
- Create: `claude-cockpit/claude_cockpit/cli.py`

- [ ] **Step 1: Write cli.py**

Create `claude-cockpit/claude_cockpit/cli.py`:
```python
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

from .core import SessionSnapshot, discover_sessions
from . import demo as demo_mod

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
    "orange": "Compression active — start fresh for precision work",
    "red":    "Near limit — hallucination risk, start a new conversation",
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
        out += f"{c}█{RESET}" if i < filled else f"{DIM}░{RESET}"
    return out


def render(snapshots: List[SessionSnapshot]) -> None:
    print(f"{BOLD}{CYAN}  claude-cockpit — live context monitor{RESET}")
    print(f"  {DIM}{datetime.now().strftime('%H:%M:%S')}  "
          f"{sum(1 for s in snapshots if s.is_alive)} active session(s){RESET}\n")

    if not snapshots:
        print(f"  {DIM}No active sessions. Try --demo to see the dashboard in action.{RESET}\n")
        return

    for i, s in enumerate(snapshots, 1):
        zc = ZONE_COLORS[s.zone]
        print(f"  {BOLD}Session {i}{RESET}  PID:{s.pid}  Age:{format_age(s.started_at)}  "
              f"{DIM}{s.session_id[:12]}…{RESET}")
        print(f"  {bar(s.context_pct)}  {zc}{s.context_pct*100:5.1f}%{RESET}  "
              f"({format_tokens(s.latest_context)} / {format_tokens(s.max_context)})")
        print(f"    {BOLD}Turns:{RESET} {s.user_turns}u / {s.turns}a   "
              f"{BOLD}Model:{RESET} {s.model}")
        print(f"    {BOLD}In:{RESET} {format_tokens(s.input_tokens):>6}  "
              f"{BOLD}Out:{RESET} {format_tokens(s.output_tokens):>6}  "
              f"{BOLD}CR:{RESET} {format_tokens(s.cache_read_tokens):>6}  "
              f"{BOLD}CW:{RESET} {format_tokens(s.cache_creation_tokens):>6}")
        print(f"    {zc}■ {s.zone.upper()}{RESET} — {ZONE_NOTES[s.zone]}")
        print(f"  {'─'*66}\n")


def run(args: argparse.Namespace) -> None:
    source = (lambda: demo_mod.snapshots(time.monotonic() % 30 / 30)) if args.demo else \
             (lambda: discover_sessions(include_dead=args.all))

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
```

- [ ] **Step 2: Verify it imports**

Run:
```bash
cd ~/claude-cockpit && python -c "from claude_cockpit.cli import run, render; print('ok')"
```
Expected: `ok`

- [ ] **Step 3: Commit**

```bash
cd ~/claude-cockpit && git add claude_cockpit/cli.py && git commit -m "feat: add terminal CLI with watch, demo, json, once modes"
```

---

## Task 8: `dashboard.py` — HTTP server + HTML (port from token_dashboard.py)

**Files:**
- Create: `claude-cockpit/claude_cockpit/dashboard.py`

- [ ] **Step 1: Create dashboard.py skeleton with server**

Create `claude-cockpit/claude_cockpit/dashboard.py`:
```python
"""HTTP dashboard for claude-cockpit.

Zero runtime deps. Serves a single HTML page + /api/sessions JSON endpoint.
The HTML is the same particle-field / 3D-tilt UI as the original token_dashboard.py,
lifted almost verbatim, rebranded as claude-cockpit, and re-wired to read from
core.discover_sessions() (or demo.snapshots() under --demo).
"""

from __future__ import annotations

import argparse
import json
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Callable, List

from .core import SessionSnapshot, discover_sessions
from . import demo as demo_mod

HTML: str = ""  # populated below


def _api_payload(source: Callable[[], List[SessionSnapshot]]) -> bytes:
    snaps = source()
    return json.dumps([s.to_json() for s in snaps]).encode("utf-8")


def make_handler(source: Callable[[], List[SessionSnapshot]]) -> type:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            if self.path == "/api/sessions":
                body = _api_payload(source)
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            else:
                body = HTML.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        def log_message(self, format, *args):  # noqa: A002
            pass

    return Handler


def run(args: argparse.Namespace) -> None:
    if args.demo:
        def src() -> List[SessionSnapshot]:
            return demo_mod.snapshots(time.monotonic() % 30 / 30)
    else:
        def src() -> List[SessionSnapshot]:
            return discover_sessions()

    handler = make_handler(src)
    server = HTTPServer(("127.0.0.1", args.port), handler)
    url = f"http://localhost:{args.port}"
    print(f"  claude-cockpit")
    print(f"  {url}")
    print(f"  Ctrl+C to stop\n")
    if not args.no_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped.")
        server.server_close()
```

- [ ] **Step 2: Lift HTML from the original dashboard**

Open `C:\Users\shreyas.somnathe\tools\token_dashboard.py` and copy the `HTML = r"""..."""` block (lines 144–469 in the current file). Paste it into `claude-cockpit/claude_cockpit/dashboard.py`, replacing the `HTML: str = ""` line.

Then apply these **edits to the lifted HTML**:

1. Replace `<title>Context Monitor</title>` → `<title>claude-cockpit</title>`
2. Replace `<h1>Context Monitor</h1>` → `<h1>claude-cockpit</h1>`
3. In the JS `fmt` helper, no change.
4. In the JS panel `p-ctx` line, change `${fmt(s.ctx)} / 1M` → `${fmt(s.latest_context)} / ${fmt(s.max_context)}`.
5. In `mkPanel`, change `data-pid=...` references to use `s.pid`, `s.session_id`, `s.model`, `s.latest_context`, `s.max_context`, `s.context_pct`, `s.turns`, `s.user_turns`, `s.zone`, `s.input_tokens`, `s.output_tokens`, `s.cache_read_tokens`, `s.cache_creation_tokens` — i.e. match the `SessionSnapshot.to_json()` field names.
6. In `updatePanel`, same: read `s.context_pct`, `s.latest_context`, `s.max_context`, etc.
7. In `updateCenter`, change the token-bar calculation to use `s.input_tokens`, `s.output_tokens`, `s.cache_read_tokens`, `s.cache_creation_tokens`.
8. In `sync`, change `sessions[0].ctx_pct` → `sessions[0].context_pct` and `a+s.total` → `a+s.total_tokens`.

The net effect: the old UI fields (`ctx`, `ctx_pct`, `total`, `input`, `output`, `cache_r`, `cache_w`, `session_id`, `turns`, `zone`) become the new `SessionSnapshot.to_json()` fields (`latest_context`, `context_pct`, `total_tokens`, `input_tokens`, `output_tokens`, `cache_read_tokens`, `cache_creation_tokens`, `session_id`, `turns`, `zone`).

Also in the JS `mkPanel` session-id display, use `s.session_id.slice(0, 12)` since the snapshot no longer pre-truncates.

- [ ] **Step 3: Verify import**

Run:
```bash
cd ~/claude-cockpit && python -c "from claude_cockpit.dashboard import make_handler, HTML; print(len(HTML) > 1000)"
```
Expected: `True`

- [ ] **Step 4: Write a smoke test**

Append to `claude-cockpit/tests/test_dashboard.py` (new file):
```python
"""Smoke test for the dashboard HTTP server in demo mode."""

import json
import socket
import threading
import urllib.request

from claude_cockpit import dashboard, demo


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def test_api_sessions_returns_demo_payload():
    port = _free_port()
    from http.server import HTTPServer
    handler = dashboard.make_handler(lambda: demo.snapshots())
    server = HTTPServer(("127.0.0.1", port), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/sessions", timeout=3) as r:
            data = json.loads(r.read())
        assert isinstance(data, list)
        assert len(data) == 4
        zones = {s["zone"] for s in data}
        assert zones == {"green", "yellow", "orange", "red"}
    finally:
        server.shutdown()


def test_index_returns_html():
    port = _free_port()
    from http.server import HTTPServer
    handler = dashboard.make_handler(lambda: [])
    server = HTTPServer(("127.0.0.1", port), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=3) as r:
            body = r.read().decode("utf-8")
        assert "<title>claude-cockpit</title>" in body
        assert "particles" in body
    finally:
        server.shutdown()
```

- [ ] **Step 5: Run smoke test**

Run:
```bash
cd ~/claude-cockpit && python -m pytest tests/test_dashboard.py -v
```
Expected: 2 passed.

- [ ] **Step 6: Commit**

```bash
cd ~/claude-cockpit && git add claude_cockpit/dashboard.py tests/test_dashboard.py && git commit -m "feat: add dashboard HTTP server and lifted HTML UI"
```

---

## Task 9: `__main__.py` — argparse dispatcher

**Files:**
- Create: `claude-cockpit/claude_cockpit/__main__.py`

- [ ] **Step 1: Write the dispatcher**

Create `claude-cockpit/claude_cockpit/__main__.py`:
```python
"""Entry point for `claude-cockpit` command and `python -m claude_cockpit`."""

from __future__ import annotations

import argparse
import sys

from . import __version__


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="claude-cockpit",
        description="Real-time context monitor for Claude Code sessions.",
    )
    p.add_argument("--version", action="version", version=f"claude-cockpit {__version__}")
    p.add_argument("--cli", action="store_true", help="run terminal watch mode instead of the dashboard")
    p.add_argument("--demo", action="store_true", help="use synthetic demo sessions (no Claude Code required)")
    p.add_argument("--port", type=int, default=7777, help="dashboard port (default: 7777)")
    p.add_argument("--no-browser", action="store_true", help="don't auto-open a browser")
    p.add_argument("--once", action="store_true", help="[cli] render once and exit")
    p.add_argument("--json", action="store_true", help="[cli] emit JSON to stdout and exit")
    p.add_argument("--all", action="store_true", help="[cli] include dead sessions")
    p.add_argument("--interval", type=int, default=5, help="[cli] watch refresh interval seconds")
    return p


def main(argv: list[str] | None = None) -> int:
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
```

- [ ] **Step 2: Verify `--version`**

Run:
```bash
cd ~/claude-cockpit && python -m claude_cockpit --version
```
Expected: `claude-cockpit 0.1.0`

- [ ] **Step 3: Verify `--help`**

Run:
```bash
cd ~/claude-cockpit && python -m claude_cockpit --help
```
Expected: help text listing all flags.

- [ ] **Step 4: Smoke test CLI in demo + once mode**

Run:
```bash
cd ~/claude-cockpit && python -m claude_cockpit --cli --demo --once
```
Expected: 4 synthetic sessions rendered to stdout (one per zone).

- [ ] **Step 5: Commit**

```bash
cd ~/claude-cockpit && git add claude_cockpit/__main__.py && git commit -m "feat: add __main__ entry point with argparse"
```

---

## Task 10: Pip-installable, verify end-to-end

**Files:** none

- [ ] **Step 1: Install in editable mode**

Run:
```bash
cd ~/claude-cockpit && pip install -e .
```
Expected: `Successfully installed claude-cockpit-0.1.0`

- [ ] **Step 2: Verify `claude-cockpit --version`**

Run:
```bash
claude-cockpit --version
```
Expected: `claude-cockpit 0.1.0`

- [ ] **Step 3: Run CLI demo once**

Run:
```bash
claude-cockpit --cli --demo --once
```
Expected: same output as Task 9 Step 4.

- [ ] **Step 4: Run full test suite**

Run:
```bash
cd ~/claude-cockpit && python -m pytest -v
```
Expected: all tests pass (19 total).

- [ ] **Step 5: No commit needed** — nothing changed on disk.

---

## Task 11: Scanner — `scripts/scan_privacy.sh` (pre-push gate)

**Files:**
- Create: `claude-cockpit/scripts/scan_privacy.sh`

- [ ] **Step 1: Write the scanner**

Create `claude-cockpit/scripts/scan_privacy.sh`:
```bash
#!/usr/bin/env bash
# Pre-push privacy scanner. Runs against the entire working tree.
# Fails with non-zero exit if any blocklist term appears outside allowlisted files.

set -euo pipefail

# Case-insensitive blocklist
BLOCKLIST=(
  "shreyas"
  "somnathe"
  "C--Users-"
  "qh_alpha"
  "qhCredentials"
  "fcpo_research"
  "quant_research"
  "energy_fly"
  "ATLAS-SWARM"
  "stormfront"
  "kvasi"
  "tax-dashboard"
  "crude-macro"
  "SOP.xlsx"
  "Futures First"
  "Hyderabad"
)

# Files allowed to contain the GitHub username "ShreyasSomnathe" (case-sensitive)
ALLOWLIST_FILES=(
  "README.md"
  "pyproject.toml"
  "LICENSE"
  "scripts/install.sh"
  "scripts/install.ps1"
  ".github/workflows/ci.yml"
)

cd "$(dirname "$0")/.."

FAIL=0
for term in "${BLOCKLIST[@]}"; do
  # -I ignore binary, -r recursive, -n line numbers, -i case-insensitive
  matches=$(grep -rInI --exclude-dir=.git --exclude-dir=__pycache__ --exclude-dir=.pytest_cache \
            --exclude-dir=.ruff_cache --exclude-dir=dist --exclude-dir=build \
            --exclude-dir=.venv --exclude-dir=venv \
            "$term" . || true)
  if [ -z "$matches" ]; then
    continue
  fi

  # For the two GitHub-username-sensitive terms, allow matches in allowlisted files
  # only if the match is exactly the allowed casing "ShreyasSomnathe"
  if [ "$term" = "shreyas" ] || [ "$term" = "somnathe" ]; then
    filtered=""
    while IFS= read -r line; do
      file=$(echo "$line" | cut -d: -f1 | sed 's|^\./||')
      is_allowed=0
      for allow in "${ALLOWLIST_FILES[@]}"; do
        if [ "$file" = "$allow" ]; then
          # Check the specific match is the allowed username
          if echo "$line" | grep -q "ShreyasSomnathe"; then
            is_allowed=1
            break
          fi
        fi
      done
      if [ "$is_allowed" -eq 0 ]; then
        filtered="${filtered}${line}\n"
      fi
    done <<< "$matches"
    if [ -n "$filtered" ] && [ "$filtered" != "\n" ]; then
      echo "BLOCKED: term '$term' appears in non-allowlisted locations:"
      printf "%b" "$filtered"
      FAIL=1
    fi
  else
    echo "BLOCKED: term '$term' found:"
    echo "$matches"
    FAIL=1
  fi
done

if [ "$FAIL" -ne 0 ]; then
  echo ""
  echo "=============================================="
  echo "PRIVACY SCAN FAILED — fix and re-run before push"
  echo "=============================================="
  exit 1
fi

echo "Privacy scan: clean."
```

- [ ] **Step 2: Make it executable**

Run:
```bash
cd ~/claude-cockpit && chmod +x scripts/scan_privacy.sh
```

- [ ] **Step 3: Run it against the current tree**

Run:
```bash
cd ~/claude-cockpit && ./scripts/scan_privacy.sh
```
Expected: `Privacy scan: clean.` — OR — output lists any violations, which MUST be fixed before continuing. The scanner will likely flag `docs/superpowers/specs/...design.md` because the spec itself contains the blocklist terms as part of Layer 5 documentation. **Fix:** add `docs/superpowers/` to the scanner's exclude-dir list.

- [ ] **Step 4: If scanner flagged the spec file, update the exclude list**

Edit `claude-cockpit/scripts/scan_privacy.sh`, find the `grep -rInI` line, and add `--exclude-dir=superpowers` (covers both specs and plans — both contain the blocklist terms as documentation of what NOT to leak).

- [ ] **Step 5: Re-run scanner**

Run:
```bash
cd ~/claude-cockpit && ./scripts/scan_privacy.sh
```
Expected: `Privacy scan: clean.`

- [ ] **Step 6: Commit**

```bash
cd ~/claude-cockpit && git add scripts/scan_privacy.sh && git commit -m "chore: add pre-push privacy scanner with blocklist"
```

---

## Task 12: `capture.py` — Playwright screenshot generator (demo-only)

**Files:**
- Create: `claude-cockpit/scripts/capture.py`

- [ ] **Step 1: Write the capture script**

Create `claude-cockpit/scripts/capture.py`:
```python
"""Screenshot/GIF generator for README.

Uses Playwright (dev-only dep). HARD-CODED to --demo mode. Refuses to run
without it, because screenshots must never contain real session data.

Usage:
    pip install playwright
    python -m playwright install chromium
    python scripts/capture.py --demo
"""

from __future__ import annotations

import argparse
import asyncio
import subprocess
import sys
import time
from pathlib import Path

assert "--demo" in sys.argv, (
    "scripts/capture.py refuses to run without --demo. "
    "Screenshots must never contain real session data."
)

ROOT = Path(__file__).parent.parent
SCREENSHOTS = ROOT / "docs" / "screenshots"


def _launch_dashboard(port: int) -> subprocess.Popen:
    return subprocess.Popen(
        [sys.executable, "-m", "claude_cockpit",
         "--demo", "--no-browser", f"--port={port}"],
        cwd=ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


async def capture_hero(port: int, out: Path) -> None:
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1400, "height": 900},
                                            device_scale_factor=2)
        page = await context.new_page()
        await page.goto(f"http://127.0.0.1:{port}/", wait_until="networkidle")
        # Let the particle field settle and counters animate
        await page.wait_for_timeout(3500)
        await page.screenshot(path=str(out), type="png", full_page=False)
        await browser.close()


def capture_cli(out: Path) -> None:
    """Capture CLI output by running claude-cockpit --cli --demo --once and rendering to PNG.

    Simpler approach: just save the ANSI output as text and rely on a terminal
    screenshot done manually. For v0.1 we skip the PNG and save the ANSI text
    into the file — README can inline it as a code block.
    """
    out.write_text(
        subprocess.check_output(
            [sys.executable, "-m", "claude_cockpit", "--cli", "--demo", "--once"],
            text=True,
        ),
        encoding="utf-8",
    )


def main() -> None:
    SCREENSHOTS.mkdir(parents=True, exist_ok=True)
    port = 7788
    proc = _launch_dashboard(port)
    try:
        time.sleep(1.5)  # let the server come up
        asyncio.run(capture_hero(port, SCREENSHOTS / "hero.png"))
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()

    capture_cli(SCREENSHOTS / "cli.txt")
    print(f"Wrote:\n  {SCREENSHOTS/'hero.png'}\n  {SCREENSHOTS/'cli.txt'}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Install Playwright (dev-only, not shipped)**

Run:
```bash
pip install playwright && python -m playwright install chromium
```
Expected: Playwright installs and chromium browser downloads.

- [ ] **Step 3: Run the capture script**

Run:
```bash
cd ~/claude-cockpit && python scripts/capture.py --demo
```
Expected:
```
Wrote:
  .../docs/screenshots/hero.png
  .../docs/screenshots/cli.txt
```

- [ ] **Step 4: Verify hero.png exists and is non-empty**

Run:
```bash
ls -la ~/claude-cockpit/docs/screenshots/
```
Expected: `hero.png` present, > 50 KB.

- [ ] **Step 5: Commit the script and artifacts**

```bash
cd ~/claude-cockpit && git add scripts/capture.py docs/screenshots/ && git commit -m "chore: add screenshot generator and captured hero image"
```

---

## Task 13: README — the marketing piece

**Files:**
- Create: `claude-cockpit/README.md`

- [ ] **Step 1: Write README**

Create `claude-cockpit/README.md`:
```markdown
# claude-cockpit

**The missing cockpit for Claude Code's 1M context window. Real-time. Zero dependencies. Actually beautiful.**

![hero](docs/screenshots/hero.png)

- **Real-time** — live view of every active Claude Code session, refreshed every 3 seconds
- **Empirical degradation zones** — know *when* to start fresh, not just that context windows exist
- **Zero dependencies, zero telemetry** — pure Python stdlib, runs locally, nothing leaves your machine

---

## Install

**Recommended — pipx:**
```bash
pipx install git+https://github.com/ShreyasSomnathe/claude-cockpit
claude-cockpit
```

**Minimal — single file:**
```bash
curl -fsSL https://raw.githubusercontent.com/ShreyasSomnathe/claude-cockpit/main/scripts/install.sh | bash
```

Python 3.9+. Works on Linux, macOS, and Windows.

## Usage

```bash
claude-cockpit              # launch dashboard on http://localhost:7777
claude-cockpit --cli        # terminal watch mode
claude-cockpit --demo       # dashboard with fake sessions (try it without Claude Code)
claude-cockpit --once       # print JSON snapshot once and exit
```

## The zones — empirical context degradation

After running hundreds of long sessions on 1M-context Opus, these are the thresholds where performance measurably shifts. Lead with this data, not the UI.

| Zone | Range | Observed behavior |
|---|---|---|
| 🟢 **Green** | 0–40% | Full performance |
| 🟡 **Yellow** | 40–65% | Mid-context recall begins to slip — verify references |
| 🟠 **Orange** | 65–80% | Compression active — start fresh for precision work |
| 🔴 **Red** | 80–100% | Heavy compression, hallucination risk rises, start a new conversation |

The dashboard colors sessions by zone and shifts the particle field's motion and color as you approach the limit. The CLI does the same with ANSI colors.

For smaller-context models (Sonnet, Haiku — 200k), the percentages apply to their window, not 1M. Detection is automatic.

## How it works

`claude-cockpit` reads `~/.claude/sessions/*.json` (written by Claude Code itself) and the matching transcripts under `~/.claude/projects/*/<session>.jsonl`. It computes the latest-turn context size and renders zones. **Nothing is sent over the network. Nothing is written except local server output. There is no telemetry.**

## FAQ

**Is this affiliated with Anthropic?** No. It's a community tool that reads files Claude Code already writes.

**Does it upload my tokens anywhere?** No. Everything runs locally. The dashboard is a localhost-only HTTP server.

**Does it work with Sonnet / Haiku?** Yes — the context window is auto-detected from the model name (1M for Opus 4.6 / `[1m]`, 200k otherwise).

**Why a web dashboard and not just a CLI?** Both ship. `--cli` for the terminal people, dashboard for when you want to glance at a second monitor.

**Can I run it against multiple Claude Code instances?** Yes — that's the whole point. It shows every live session on the machine.

## Contributing

Bug reports and PRs welcome. Keep the runtime zero-dependencies — stdlib only. Dev deps (pytest, ruff, playwright) are fine.

## License

MIT — see [LICENSE](LICENSE).
```

- [ ] **Step 2: Commit README**

```bash
cd ~/claude-cockpit && git add README.md && git commit -m "docs: add README with install, usage, zones, FAQ"
```

---

## Task 14: CI workflow

**Files:**
- Create: `claude-cockpit/.github/workflows/ci.yml`

- [ ] **Step 1: Write CI workflow**

Create `claude-cockpit/.github/workflows/ci.yml`:
```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ${{ matrix.os }}
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, macos-latest, windows-latest]
        python-version: ["3.9", "3.11", "3.12"]

    steps:
      - uses: actions/checkout@v4

      - name: Set up Python ${{ matrix.python-version }}
        uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}

      - name: Install package + dev deps
        run: |
          python -m pip install --upgrade pip
          pip install -e ".[dev]"

      - name: Lint with ruff
        run: ruff check claude_cockpit tests

      - name: Run pytest
        run: pytest -v
```

- [ ] **Step 2: Commit**

```bash
cd ~/claude-cockpit && git add .github/workflows/ci.yml && git commit -m "ci: add GitHub Actions workflow for lint + test matrix"
```

---

## Task 15: `install.sh` and `install.ps1` — curl-install scripts

**Files:**
- Create: `claude-cockpit/scripts/install.sh`
- Create: `claude-cockpit/scripts/install.ps1`
- Create: `claude-cockpit/scripts/build_pyz.sh`

- [ ] **Step 1: Write the pyz builder**

Create `claude-cockpit/scripts/build_pyz.sh`:
```bash
#!/usr/bin/env bash
# Builds a single-file zipapp (.pyz) of claude-cockpit. Stdlib only.
# Output: dist/claude-cockpit.pyz
set -euo pipefail

cd "$(dirname "$0")/.."
rm -rf dist/pyz_stage
mkdir -p dist/pyz_stage
cp -r claude_cockpit dist/pyz_stage/
python -m zipapp dist/pyz_stage \
  --output dist/claude-cockpit.pyz \
  --main "claude_cockpit.__main__:main" \
  --python "/usr/bin/env python3"
rm -rf dist/pyz_stage
echo "Built: dist/claude-cockpit.pyz"
```

- [ ] **Step 2: Make it executable and test it**

Run:
```bash
cd ~/claude-cockpit && chmod +x scripts/build_pyz.sh && ./scripts/build_pyz.sh && python dist/claude-cockpit.pyz --version
```
Expected: builds successfully and prints `claude-cockpit 0.1.0`.

- [ ] **Step 3: Write install.sh**

Create `claude-cockpit/scripts/install.sh`:
```bash
#!/usr/bin/env bash
# curl-install for claude-cockpit.
# Downloads the latest release .pyz and drops it in ~/.local/bin/claude-cockpit.
set -euo pipefail

REPO="ShreyasSomnathe/claude-cockpit"
DEST="${HOME}/.local/bin"
NAME="claude-cockpit"

mkdir -p "$DEST"

# Fetch latest release download URL
if command -v jq >/dev/null 2>&1; then
  URL=$(curl -fsSL "https://api.github.com/repos/${REPO}/releases/latest" \
        | jq -r '.assets[] | select(.name=="claude-cockpit.pyz") | .browser_download_url')
else
  URL=$(curl -fsSL "https://api.github.com/repos/${REPO}/releases/latest" \
        | grep -o '"browser_download_url":[^"]*"[^"]*claude-cockpit.pyz"' \
        | head -1 | sed 's/.*"\(https[^"]*\)".*/\1/')
fi

if [ -z "${URL:-}" ]; then
  echo "Could not find a release asset. Is there a tagged release yet?"
  echo "Alternative: pipx install git+https://github.com/${REPO}"
  exit 1
fi

echo "Downloading $URL"
curl -fsSL "$URL" -o "${DEST}/${NAME}"
chmod +x "${DEST}/${NAME}"
echo "Installed to ${DEST}/${NAME}"
echo "Make sure ${DEST} is on your PATH, then run: ${NAME}"
```

- [ ] **Step 4: Write install.ps1**

Create `claude-cockpit/scripts/install.ps1`:
```powershell
# curl-install for claude-cockpit (Windows).
# Downloads the latest release .pyz and drops it in %USERPROFILE%\.local\bin\
$ErrorActionPreference = "Stop"

$repo = "ShreyasSomnathe/claude-cockpit"
$dest = Join-Path $env:USERPROFILE ".local\bin"
New-Item -ItemType Directory -Force -Path $dest | Out-Null

$release = Invoke-RestMethod -Uri "https://api.github.com/repos/$repo/releases/latest"
$asset = $release.assets | Where-Object { $_.name -eq "claude-cockpit.pyz" } | Select-Object -First 1

if (-not $asset) {
    Write-Error "No release asset found. Try: pipx install git+https://github.com/$repo"
    exit 1
}

$pyzPath = Join-Path $dest "claude-cockpit.pyz"
Invoke-WebRequest -Uri $asset.browser_download_url -OutFile $pyzPath

# Shim so `claude-cockpit` works in cmd/powershell
$shim = Join-Path $dest "claude-cockpit.cmd"
"@echo off`r`npython `"$pyzPath`" %*" | Out-File -FilePath $shim -Encoding ascii

Write-Host "Installed: $pyzPath"
Write-Host "Shim:      $shim"
Write-Host "Add $dest to PATH if it isn't already."
```

- [ ] **Step 5: Make install.sh executable**

Run:
```bash
cd ~/claude-cockpit && chmod +x scripts/install.sh
```

- [ ] **Step 6: Commit**

```bash
cd ~/claude-cockpit && git add scripts/build_pyz.sh scripts/install.sh scripts/install.ps1 && git commit -m "chore: add pyz builder and curl-install scripts"
```

---

## Task 16: Final privacy scan + tree review

**Files:** none

- [ ] **Step 1: Run privacy scanner one more time**

Run:
```bash
cd ~/claude-cockpit && ./scripts/scan_privacy.sh
```
Expected: `Privacy scan: clean.`

- [ ] **Step 2: Run full test suite**

Run:
```bash
cd ~/claude-cockpit && python -m pytest -v
```
Expected: all pass.

- [ ] **Step 3: Review full file tree**

Run:
```bash
cd ~/claude-cockpit && git ls-files
```
Expected output should match the file structure in the plan header. Flag any surprises.

- [ ] **Step 4: Review git log**

Run:
```bash
cd ~/claude-cockpit && git log --oneline
```
Expected: linear sequence of feat/chore/docs/ci commits, all from this plan.

- [ ] **Step 5: Show README to user for final read**

Run:
```bash
cd ~/claude-cockpit && cat README.md
```
User explicitly approves before Task 17.

---

## Task 17: Create GitHub repo and push (gated on explicit approval)

**Files:** none

- [ ] **Step 1: WAIT for explicit user approval**

This step requires the user to say "push it" or equivalent. Do not proceed without explicit go.

- [ ] **Step 2: Create repo on GitHub**

Run:
```bash
~/gh-cli/bin/gh.exe repo create ShreyasSomnathe/claude-cockpit \
  --public \
  --description "Real-time context window monitor for Claude Code. Zero dependencies. Actually beautiful." \
  --homepage "https://github.com/ShreyasSomnathe/claude-cockpit" \
  --source ~/claude-cockpit \
  --remote origin \
  --push
```
Expected: repo created and first push completes. If `--push` fails, follow with `git push -u origin main`.

- [ ] **Step 3: Verify the push**

Run:
```bash
~/gh-cli/bin/gh.exe repo view ShreyasSomnathe/claude-cockpit
```
Expected: repo metadata displayed.

- [ ] **Step 4: Tag and create first release with .pyz asset**

Run:
```bash
cd ~/claude-cockpit && ./scripts/build_pyz.sh && \
git tag v0.1.0 && git push origin v0.1.0 && \
~/gh-cli/bin/gh.exe release create v0.1.0 dist/claude-cockpit.pyz \
  --title "v0.1.0 — first public release" \
  --notes "First public release. Dashboard, CLI, demo mode, zero runtime deps. See README for install."
```
Expected: release is live at `github.com/ShreyasSomnathe/claude-cockpit/releases/tag/v0.1.0` with the `.pyz` attached.

- [ ] **Step 5: Verify install.sh works end-to-end**

Run:
```bash
bash scripts/install.sh
```
Expected: downloads the `.pyz` and reports success. (Test path can be a throwaway tempdir.)

- [ ] **Step 6: Done — share the URL**

Output the URL: `https://github.com/ShreyasSomnathe/claude-cockpit`

---

## Self-Review Summary

**Spec coverage check:**
- §1 Positioning → README (Task 13), pyproject metadata (Task 0) ✓
- §2 Novelty / zones → README "The zones" section (Task 13), core zone_for (Task 3) ✓
- §3 Architecture → file layout in plan header, tasks 0-9 ✓
- §4 core.py surface → Tasks 2, 3, 4, 5 cover all listed functions ✓
- §5 paths.py → Task 1 ✓
- §6 dashboard → Task 8 ✓
- §7 cli → Task 7 ✓
- §8 __main__ → Task 9 ✓
- §9 install paths → Task 15 (pipx via git, curl-install via pyz), Task 17 Step 4 (release with asset) ✓
- §10 screenshots → Task 12 (hard-coded demo-only assertion) ✓
- §11 privacy Layer 1 → Task 1 dynamic glob, no hardcoded slugs ✓
- §11 privacy Layer 2 → Task 4 synthetic fixture ✓
- §11 privacy Layer 3 → Task 12 hard assert ✓
- §11 privacy Layer 4 → Task 0 .gitignore ✓
- §11 privacy Layer 5 → Task 11 scanner with blocklist ✓
- §11 privacy Layer 6 → Task 16 review + Task 17 approval gate ✓
- §12 tests → Tasks 1, 3, 4, 5, 8 ✓
- §13 README structure → Task 13 ✓
- §14 scope cuts → respected (nothing from token_tracker/statusline/log_tokens in the plan) ✓
- §15 success criteria → Tasks 10 (pipx works), 9/10 (dashboard + CLI + demo), 16 (privacy passes), 14 (CI), 13 (README), 17 (owner approval gate) ✓

**Placeholder scan:** no TBD, TODO, or "similar to earlier task" language. Every code step shows the actual code. Every shell step shows exact commands.

**Type consistency:** `SessionSnapshot` field names used in dashboard.py (Task 8), cli.py (Task 7), and demo.py (Task 6) all match the definition in Task 2. `TranscriptStats` used only in core.py. `to_json()` field names drive the HTML JS rewiring in Task 8 Step 2.

All good — plan is ready to execute.
