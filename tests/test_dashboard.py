"""Smoke tests for the dashboard HTTP server in demo mode."""

import json
import socket
import threading
import urllib.request
from http.server import HTTPServer

from claude_cockpit import dashboard, demo


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def test_api_sessions_returns_demo_payload():
    port = _free_port()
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
        # Every demo session must have the new field names
        for s in data:
            assert "latest_context" in s
            assert "max_context" in s
            assert "context_pct" in s
            assert "total_tokens" in s
    finally:
        server.shutdown()


def test_index_returns_html():
    port = _free_port()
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
