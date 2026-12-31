"""Render the scripted fly-through of the 3D viewer to numbered stills.

Usage: python clip.py <viewer html> <output folder> [first fraction]
"""

from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

FRAMES, WORKERS = 1500, 4
FLAGS = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]


def render(job: tuple[Path, Path, list[int]]) -> int:
    viewer, out, numbers = job
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/opt/pw-browsers/chromium", args=FLAGS)
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.goto(viewer.as_uri() + "#clip")
        page.wait_for_function("window.ready === true", timeout=90_000)
        for i in numbers:
            page.evaluate("u => clipAt(u)", i / (FRAMES - 1))
            page.screenshot(path=out / f"{i:04d}.jpg", type="jpeg", quality=92)
        browser.close()
    return len(numbers)


if __name__ == "__main__":
    source, target = (Path(a).resolve() for a in sys.argv[1:3])
    first = int(float(sys.argv[3]) * FRAMES) if len(sys.argv) > 3 else 0
    target.mkdir(parents=True, exist_ok=True)
    jobs = [(source, target, list(range(first + k, FRAMES, WORKERS))) for k in range(WORKERS)]
    with ProcessPoolExecutor(WORKERS) as pool:
        print("Stills:", sum(pool.map(render, jobs)))
