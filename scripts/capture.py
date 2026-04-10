"""Screenshot generator for README.

Uses Playwright (dev-only dep). HARD-CODED to --demo mode. Refuses to run
without it, because screenshots must never contain real session data.

Usage:
    pip install playwright
    python -m playwright install chromium
    python scripts/capture.py --demo
"""

from __future__ import annotations

import asyncio
import subprocess
import sys
import time
from pathlib import Path

# Layer 3 privacy guardrail: this script MUST NOT run without --demo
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
        cwd=str(ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


async def capture_hero(port: int, out: Path) -> None:
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={"width": 1400, "height": 900},
            device_scale_factor=2,
        )
        page = await context.new_page()
        await page.goto(f"http://127.0.0.1:{port}/", wait_until="networkidle")
        # Let the particle field settle and counters animate
        await page.wait_for_timeout(3500)
        await page.screenshot(path=str(out), type="png", full_page=False)
        await browser.close()


def capture_cli(out: Path) -> None:
    """Capture CLI output as ANSI text — README inlines it as a code block."""
    text = subprocess.check_output(
        [sys.executable, "-m", "claude_cockpit", "--cli", "--demo", "--once"],
        text=True,
    )
    out.write_text(text, encoding="utf-8")


def main() -> None:
    SCREENSHOTS.mkdir(parents=True, exist_ok=True)
    port = 7788
    proc = _launch_dashboard(port)
    try:
        time.sleep(2.0)  # let the server come up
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
