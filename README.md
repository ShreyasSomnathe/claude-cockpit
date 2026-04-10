# claude-cockpit

**The missing cockpit for Claude Code's 1M context window. Real-time. Zero dependencies. Actually beautiful.**

![hero](docs/screenshots/hero.png)

- **Real-time** — live view of every active Claude Code session, refreshed every 3 seconds
- **Empirical degradation zones** — know *when* to start fresh, not just that context windows exist
- **Zero dependencies, zero telemetry** — pure Python stdlib, runs locally, nothing leaves your machine

---

## Install

**Recommended — pipx from GitHub:**

```bash
pipx install git+https://github.com/ShreyasSomnathe/claude-cockpit
claude-cockpit
```

**Minimal — single file via curl:**

```bash
curl -fsSL https://raw.githubusercontent.com/ShreyasSomnathe/claude-cockpit/main/scripts/install.sh | bash
```

Python 3.9+. Works on Linux, macOS, and Windows.

## Usage

```bash
claude-cockpit              # launch dashboard on http://localhost:7777
claude-cockpit --cli        # terminal watch mode
claude-cockpit --demo       # dashboard with fake sessions (try it without Claude Code)
claude-cockpit --cli --once # print a snapshot once and exit
claude-cockpit --cli --json # emit JSON to stdout (pipeable)
```

Flags:

| Flag | What it does |
|---|---|
| `--cli` | run terminal watch mode instead of the dashboard |
| `--demo` | use synthetic demo sessions (no Claude Code required) |
| `--port N` | dashboard port (default: 7777) |
| `--no-browser` | don't auto-open a browser |
| `--once` | [cli] render once and exit |
| `--json` | [cli] emit JSON and exit |
| `--all` | [cli] include dead sessions |
| `--interval N` | [cli] watch refresh interval in seconds (default: 5) |

## The zones — empirical context degradation

After running long sessions on 1M-context Opus, these are the thresholds where performance measurably shifts. **This data is the actual point of the tool.** The UI is the delivery mechanism.

| Zone | Range | Observed behavior |
|---|---|---|
| **Green** | 0–40% | Full performance |
| **Yellow** | 40–65% | Mid-context recall begins to slip — verify references |
| **Orange** | 65–80% | Compression active — start fresh for precision work |
| **Red** | 80–100% | Heavy compression, hallucination risk rises, start a new conversation |

The dashboard colors sessions by zone and shifts the particle field's motion and intensity as you approach the limit. The CLI does the same with ANSI.

For smaller-context models (Sonnet, Haiku — 200k), the percentages apply to their window, not 1M. Detection is automatic from the model identifier in each transcript.

## CLI preview

```
  claude-cockpit - live context monitor
  14:08:41  4 active session(s)

  Session 1  PID:4033  Age:39m  3538419120d0
  ████████████████████████░░░░░░   83.0%  (830k / 1.0M)
    Turns: 76u / 76a   Model: claude-opus-4-6[1m]
    In:    66k  Out:    25k  CR:   623k  CW:   116k
    ■ RED - Near limit - hallucination risk, start a new conversation
  ------------------------------------------------------------------

  Session 2  PID:4022  Age:31m  e7c5262b72b9
  █████████████████████░░░░░░░░░   72.9%  (729k / 1.0M)
    Turns: 64u / 64a   Model: claude-opus-4-6[1m]
    In:    58k  Out:    22k  CR:   547k  CW:   102k
    ■ ORANGE - Compression active - start fresh for precision work
  ------------------------------------------------------------------
```

## How it works

`claude-cockpit` reads `~/.claude/sessions/*.json` (written by Claude Code itself) and the matching transcripts under `~/.claude/projects/*/<session>.jsonl`. It computes the latest-turn context size, maps it to a zone, and renders.

**Nothing is sent over the network. Nothing is written except local server output. There is no telemetry.** The dashboard binds to `127.0.0.1` only. You can verify the entire data path in `claude_cockpit/core.py` — it is ~250 lines of stdlib Python.

## FAQ

**Is this affiliated with Anthropic?** No. It's a community tool that reads files Claude Code already writes to disk.

**Does it upload my tokens anywhere?** No. Everything runs locally. The dashboard is a localhost HTTP server.

**Does it work with Sonnet / Haiku?** Yes. The context window is auto-detected from the model identifier (1M for Opus 4.6 / `[1m]`, 200k otherwise).

**Why a web dashboard and not just a CLI?** Both ship. `--cli` for the terminal people, dashboard for when you want to glance at a second monitor.

**Can I run it against multiple Claude Code instances?** Yes — that's the whole point. It shows every live session on the machine.

**Where are the empirical zone thresholds coming from?** Observation across many long sessions on 1M Opus. If you have contradictory data, open an issue — the thresholds in `core.py` are one constant and will happily take a PR.

## Contributing

Bug reports and PRs welcome. Keep the runtime zero-dependencies — stdlib only. Dev deps (pytest, ruff, playwright) are fine.

```bash
git clone https://github.com/ShreyasSomnathe/claude-cockpit
cd claude-cockpit
pip install -e ".[dev]"
pytest
```

## License

MIT — see [LICENSE](LICENSE).
