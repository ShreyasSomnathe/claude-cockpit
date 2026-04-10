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
