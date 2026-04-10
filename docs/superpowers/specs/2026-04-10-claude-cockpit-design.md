# claude-cockpit — Design Spec

**Date:** 2026-04-10
**Status:** Approved — ready for implementation plan
**Owner:** ShreyasSomnathe

---

## 1. Positioning

**Name:** `claude-cockpit`
**Repo:** `github.com/ShreyasSomnathe/claude-cockpit`
**License:** MIT
**Tagline:** *The missing cockpit for Claude Code's 1M context window. Real-time. Zero dependencies. Actually beautiful.*

**Target user:** Claude Code power users on the Max plan, multi-session operators, anyone running long agent sessions who needs to know when they're approaching context degradation — *before* performance falls off a cliff.

**What it is not:** not a token billing tracker, not an Anthropic product, not a cloud service, not a telemetry tool. Everything runs locally against `~/.claude/sessions/` and never leaves the machine.

## 2. Why it's novel

Every developer using Claude Code past a few turns knows about context windows in the abstract. Almost none have concrete answers to:

- When does recall of mid-context details start slipping?
- At what point does compression kick in hard?
- When should I start a fresh session vs. push through?

This tool ships with **empirically-derived zone thresholds** for the 1M-context Opus model, and surfaces them in real time across every active Claude Code session on the machine. That empirical data is the actual novel content. The beautiful UI is the delivery mechanism.

**Zone thresholds (empirical, 1M Opus):**
| Zone | Range | Observed behavior |
|---|---|---|
| Green | 0–40% | Full performance |
| Yellow | 40–65% | Mid-context recall begins to slip — verify references |
| Orange | 65–80% | Compression active — start fresh for precision work |
| Red | 80–100% | Heavy compression, hallucination risk rises, start a new conversation |

These thresholds are the README's lead section, not a footnote.

## 3. Architecture

Two entry points, one shared core. Stdlib only at runtime — the "zero dependencies" promise is non-negotiable.

```
claude-cockpit/
├── claude_cockpit/
│   ├── __init__.py
│   ├── __main__.py          # python -m claude_cockpit, dispatches flags
│   ├── core.py              # session discovery, PID check, transcript parsing
│   ├── paths.py             # cross-platform ~/.claude + dynamic project glob
│   ├── dashboard.py         # HTTP server + HTML (browser UI)
│   ├── cli.py               # terminal --watch UI
│   └── demo.py              # fake-session generator for --demo
├── scripts/
│   ├── capture.py           # screenshot/GIF generator (Playwright, --demo only)
│   ├── install.sh           # curl-install for Unix
│   └── install.ps1          # curl-install for Windows
├── docs/
│   ├── superpowers/specs/   # design docs (this file)
│   └── screenshots/         # hero.png, cli.png, demo.gif
├── tests/
│   ├── fixtures/            # synthetic .jsonl only
│   └── test_core.py
├── .github/workflows/ci.yml
├── pyproject.toml           # pipx-installable, ZERO runtime deps
├── README.md
├── LICENSE                  # MIT
└── .gitignore
```

## 4. `core.py` — the shared brain

One module, cross-platform, stdlib only. Surface:

| Function | Returns | Notes |
|---|---|---|
| `discover_sessions(include_dead=False)` | `list[SessionSnapshot]` | globs `~/.claude/sessions/*.json`, filters by PID-alive |
| `is_pid_alive(pid: int) -> bool` | bool | `os.kill(pid, 0)` on Unix, `tasklist` on Windows, graceful fallback |
| `parse_transcript(session_id: str) -> TranscriptStats` | dataclass | globs `~/.claude/projects/*/{session_id}.jsonl` — **no hardcoded project slug** |
| `latest_context(session_id: str) -> int` | int | last assistant turn's `input + cache_r + cache_w + output` |
| `max_context_for(model: str) -> int` | int | `1_000_000` if model contains `opus-4-6` or `[1m]`, else `200_000` |
| `zone_for(pct: float) -> Literal["green","yellow","orange","red"]` | str | 40 / 65 / 80 thresholds |

`SessionSnapshot` is a frozen dataclass with the fields the dashboard and CLI both need: `pid`, `session_id`, `started_at`, `is_alive`, `total_tokens`, `latest_context`, `context_pct`, `zone`, `model`, `turns`, plus per-channel token counts.

No mutable global state. No hidden file writes. Pure functions from filesystem → snapshots.

## 5. `paths.py` — cross-platform location layer

One module. Single source of truth for where `.claude/` lives and how to find transcript files.

- `claude_dir() -> Path` — `~/.claude/` on all platforms (Claude Code puts it there consistently)
- `sessions_dir() -> Path` — `claude_dir() / "sessions"`
- `projects_dir() -> Path` — `claude_dir() / "projects"`
- `find_transcript(session_id: str) -> Path | None` — glob `projects_dir() / "*" / f"{session_id}.jsonl"`

This is the module that kills the `C--Users-shreyas-somnathe` hardcode from the original source.

## 6. `dashboard.py` — browser UI

Lift the current `token_dashboard.py` HTML/CSS/JS almost verbatim. Changes:

1. Parsing moves to `core.py`; `dashboard.py` only renders and serves
2. Context-% divisor becomes dynamic per session via `max_context_for(model)` — no more hardcoded `MAX_CONTEXT = 1_000_000`
3. New flags: `--port N` (default 7777), `--no-browser`, `--demo`
4. `--demo` mode swaps the data source for `demo.py` — fake sessions that animate through all four zones. Critical for first-run experience, screenshots, and for users without active sessions
5. Header tweak: "Claude Cockpit" instead of "Context Monitor" to match the product name

The particle flow field, 3D tilt, entrance animation, zone color crossfades — all of that lifts as-is. It's already beautiful.

## 7. `cli.py` — terminal UI

Lift `claude_sessions.py` almost verbatim. Changes:

1. Parsing moves to `core.py`
2. Flags: `--watch` (default refresh 5s), `--once`, `--json`, `--all`, `--interval N`
3. Refuses to run if terminal doesn't support ANSI — falls back to plain text
4. No new dependencies

## 8. Entry point: `__main__.py`

Thin dispatcher:

```python
def main():
    args = parse_args()
    if args.cli:
        from .cli import run
        run(args)
    else:
        from .dashboard import run
        run(args)
```

Commands:
- `claude-cockpit` → dashboard + auto-opens browser
- `claude-cockpit --cli` → terminal watch mode
- `claude-cockpit --demo` → dashboard with fake data (no CC sessions needed)
- `claude-cockpit --once` → one-shot JSON dump to stdout (pipeable)
- `claude-cockpit --port 8080` → custom port
- `claude-cockpit --no-browser` → don't auto-open

## 9. Install paths

**Primary — pipx:**
```bash
pipx install claude-cockpit
claude-cockpit
```

**Secondary — curl-install single file:**
```bash
curl -fsSL https://raw.githubusercontent.com/ShreyasSomnathe/claude-cockpit/main/scripts/install.sh | bash
```

The install script fetches a pre-bundled `claude-cockpit.pyz` (Python zipapp) from a GitHub release and drops it in `~/.local/bin/claude-cockpit`. Zero runtime deps, still works. Windows equivalent: `install.ps1` → `%USERPROFILE%\.local\bin\claude-cockpit.cmd`.

The `.pyz` bundle is built via `python -m zipapp` in CI and attached to each tagged release.

## 10. Screenshots — `scripts/capture.py`

Uses Playwright (dev-only dependency, not shipped to users). Hard-coded to `--demo` mode — see Privacy Layer 3.

Three artifacts:
1. `docs/screenshots/hero.png` — 1400×900, dashboard in a mid-yellow state with 3 fake sessions, particle field settled
2. `docs/screenshots/cli.png` — 900×600, terminal CLI running `--watch` against demo data
3. `docs/screenshots/demo.gif` — 8–10 s, dashboard cycling green → yellow → orange → red

Generation is reproducible: checked into CI as a manual workflow, not on every push. Artifacts commit to `docs/screenshots/`.

No AI image generation. Real UI > generated art for devtools.

## 11. Privacy guardrails — zero personal data leakage

This is a hard requirement. Multiple independent layers.

### Layer 1 — Source code scrub
- No `C--Users-shreyas-somnathe` anywhere; path discovery is dynamic via `projects_dir().glob("*")`
- No hardcoded Windows profile paths in batch/shell launchers — use `python -m claude_cockpit`
- No references to personal project names (qh_alpha_engine, fcpo_research, quant_research, energy_fly_research, ATLAS-SWARM, stormfront, kvasi, tax-dashboard, crude-macro, SOP.xlsx, qhCredentials.json) anywhere in source, tests, fixtures, docs, or comments
- No hardcoded PIDs, session IDs, CWDs, or model strings from the owner's machine

### Layer 2 — Test fixtures are synthetic
`tests/fixtures/*.jsonl` are hand-written with:
- Made-up session IDs like `sess_demo_0001`
- Generic model names like `claude-opus-4-6[1m]` (public model IDs only)
- Fake token counts, fake timestamps
- Zero real transcripts, ever

### Layer 3 — Screenshots are `--demo`-only
`scripts/capture.py` contains a hard assertion at module top:

```python
assert "--demo" in sys.argv, "capture.py REFUSES to run without --demo"
```

Demo mode generates sessions with:
- Random PIDs (4-digit, not real)
- Synthetic session IDs via `secrets.token_hex(6)`
- CWDs like `~/projects/example-app`, `~/work/my-service`
- Fake token counts that cycle through zones

The hero PNG, CLI PNG, and demo GIF will never contain a single real token from the owner's machine.

### Layer 4 — `.gitignore` blocklist
```
# Personal / local state — MUST NOT BE COMMITTED
*.jsonl
!tests/fixtures/*.jsonl
token_usage.jsonl
.last_token_usage.json
.claude/
C--Users-*/
qhCredentials.json

# Launchers with hardcoded paths (blanket, allowlist generic ones in scripts/)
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
```

### Layer 5 — Pre-push scanner (blocking gate)
Before `git push`, run a scanner over the staged tree (all committed files) for a blocklist of personal strings. If *any* match appears outside an allowlist, push is aborted.

**Blocklist (case-insensitive):**
```
shreyas
somnathe
C--Users-
qh_alpha
qhCredentials
fcpo_research
quant_research
energy_fly
ATLAS-SWARM
stormfront
kvasi
tax-dashboard
crude-macro
SOP.xlsx
Futures First
Hyderabad
```

**Allowlist (explicit exceptions, each justified):**
- `ShreyasSomnathe` — GitHub username, appears only in the install URL and repo link in README. Reviewed manually.

Implementation: simple shell script, runs as the last step before `git push`. Diff shown before push regardless.

### Layer 6 — Owner review before push
Before any `git push`, the owner sees:
1. Full file tree of the repo
2. `git log --oneline` (should be one commit)
3. Scanner output (should be empty)
4. The full README rendered

Only on explicit "push it" does the push happen. No auto-push.

## 12. Tests

Minimal but real — not performative:

- `test_parse_transcript_sums_usage` — fixture `.jsonl` with 3 assistant turns, known token counts, assert totals match
- `test_parse_transcript_handles_malformed_lines` — fixture with broken JSON lines interspersed, assert parsing doesn't crash
- `test_latest_context_returns_last_turn_only` — fixture with escalating usage, assert only the final turn's numbers come back
- `test_max_context_for_opus_1m` — `claude-opus-4-6[1m]` → 1_000_000
- `test_max_context_for_sonnet` → 200_000
- `test_zone_for_boundaries` — exact thresholds 0.40, 0.65, 0.80
- `test_is_pid_alive_dead_pid` — mock `os.kill` / `subprocess`, assert false
- `test_dashboard_api_sessions_demo_mode` — spin up server in `--demo`, hit `/api/sessions`, assert valid JSON with 3 fake sessions

CI matrix: Python 3.9, 3.11, 3.12 on ubuntu-latest, windows-latest, macos-latest. ruff + pytest. One workflow file, runs on push and PR.

## 13. README structure

Order is the marketing order:

1. **Hero screenshot** — `docs/screenshots/hero.png`
2. **Tagline + 3-bullet value prop**
   - Real-time context monitoring for every active Claude Code session
   - Empirically-derived degradation thresholds — know *when* to start fresh
   - Zero dependencies, zero telemetry, works everywhere Python does
3. **Install** — pipx one-liner first, curl-install second
4. **Usage** — 4 commands (`claude-cockpit`, `--cli`, `--demo`, `--once`)
5. **The zones — empirical context degradation** ← novel content, lead here
6. **Screenshot gallery** — hero + cli.png + demo.gif
7. **How it works** — reads `~/.claude/sessions/`, no network, no telemetry, nothing leaves your box. One short paragraph.
8. **FAQ**
   - Not affiliated with Anthropic
   - Python 3.9+
   - Linux / macOS / Windows
   - Does this send my tokens anywhere? No.
   - Does it work with Sonnet / Haiku too? Yes, auto-detects the context size from the model.
9. **Contributing** — short
10. **License** — MIT

Two badges at the top: PyPI version, license. No vanity badges.

## 14. Scope cuts — v0.1 only

Deferred to later versions to keep the story clean:
- `token_tracker.py` (stdin ingestor — different model, muddies story)
- `token_statusline.py` (niche, v0.2 if requested)
- `log_tokens.py` (purpose unclear, drop)
- Historical session database / trend charts (v0.2)
- Slack / Discord webhooks on red zone (v0.3)
- Multi-user support, cloud sync, team dashboards — not in scope, ever (would break the zero-telemetry promise)

## 15. Success criteria

v0.1 is done when:
1. `pipx install claude-cockpit` works on a fresh machine with no prior setup
2. `claude-cockpit` launches the dashboard, detects any live CC sessions, shows accurate zone coloring
3. `claude-cockpit --demo` works without any CC sessions present — anyone can try it immediately
4. `claude-cockpit --cli` runs in terminal with `--watch`
5. All privacy layers pass — scanner returns empty, screenshots are demo-only, no personal data in any committed file
6. CI green on Linux/macOS/Windows × Python 3.9/3.11/3.12
7. README loads with hero image on github.com
8. Owner explicitly approves the final `git push`
