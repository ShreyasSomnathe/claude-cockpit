"""Tests for claude_cockpit.core."""

import json
import os
from pathlib import Path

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

    def test_empty(self):
        assert core.max_context_for("") == 200_000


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


FIXTURE_DIR = Path(__file__).parent / "fixtures"


class TestParseTranscript:
    def test_sums_usage_across_turns(self, monkeypatch):
        transcript = FIXTURE_DIR / "sample_session.jsonl"
        monkeypatch.setattr(core.paths, "find_transcript", lambda sid: transcript)

        stats = core.parse_transcript("anything")
        assert stats.assistant_turns == 3
        assert stats.user_turns == 3
        assert stats.input_tokens == 100 + 150 + 200
        assert stats.output_tokens == 50 + 75 + 100
        assert stats.cache_read_tokens == 0 + 300 + 600
        assert stats.cache_creation_tokens == 200 + 0 + 50
        assert stats.model == "claude-opus-4-6[1m]"
        assert stats.latest_context == 200 + 600 + 50 + 100

    def test_returns_empty_stats_when_missing(self, monkeypatch):
        monkeypatch.setattr(core.paths, "find_transcript", lambda sid: None)
        stats = core.parse_transcript("nope")
        assert stats.assistant_turns == 0
        assert stats.latest_context == 0


class TestIsPidAlive:
    def test_current_process_is_alive(self):
        assert core.is_pid_alive(os.getpid()) is True

    def test_nonexistent_pid_is_dead(self):
        assert core.is_pid_alive(0) is False


class TestDiscoverSessions:
    def test_returns_empty_when_no_sessions_dir(self, tmp_path, monkeypatch):
        monkeypatch.setattr(core.paths, "sessions_dir", lambda: tmp_path / "nope")
        assert core.discover_sessions() == []

    def test_builds_snapshot_from_session_file(self, tmp_path, monkeypatch):
        sessions = tmp_path / "sessions"
        sessions.mkdir()
        session_file = sessions / "sess_0001.json"
        session_file.write_text(json.dumps({
            "sessionId": "sess_0001",
            "pid": os.getpid(),
            "startedAt": 1700000000000,
            "cwd": "/tmp/example",
        }))

        monkeypatch.setattr(core.paths, "sessions_dir", lambda: sessions)
        monkeypatch.setattr(core.paths, "find_transcript", lambda sid: None)

        snapshots = core.discover_sessions()
        assert len(snapshots) == 1
        snap = snapshots[0]
        assert snap.session_id == "sess_0001"
        assert snap.is_alive is True
        assert snap.zone == "green"
        assert snap.context_pct == 0.0
