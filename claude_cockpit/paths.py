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
