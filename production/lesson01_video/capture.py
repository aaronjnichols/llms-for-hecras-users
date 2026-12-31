"""Capture the public web pages shown in the Lesson 1 video."""

from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

REPO_URL = "https://github.com/aaronjnichols/llms-for-hecras-users"
HEC_URL = "https://www.hec.usace.army.mil/software/hec-ras/download.aspx"
CHROMIUM = "/opt/pw-browsers/chromium"


def main() -> None:
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROMIUM)
        page = browser.new_page(viewport={"width": 1440, "height": 810}, device_scale_factor=2)
        page.goto(REPO_URL, wait_until="load")
        page.screenshot(path=out / "repo.png")
        page.get_by_role("button", name="Code", exact=True).last.click()
        page.get_by_text("Download ZIP").first.wait_for()
        page.wait_for_timeout(800)
        page.screenshot(path=out / "repo_code.png")
        page.goto(HEC_URL, wait_until="load")
        page.screenshot(path=out / "hec.png")
        toggle = page.locator(
            "[data-bs-target='#WINDOWS'], [data-target='#WINDOWS'], [href='#WINDOWS']"
        ).first
        toggle.evaluate("e => window.scrollTo(0, e.getBoundingClientRect().top + scrollY - 380)")
        page.wait_for_timeout(500)
        page.screenshot(path=out / "hec_archive_closed.png")
        print("toggle:", toggle.inner_text(), toggle.bounding_box())
        toggle.click()
        page.wait_for_timeout(1500)
        page.screenshot(path=out / "hec_archive.png")
        link = page.locator("a[href$='HEC-RAS_701_Setup.exe']").first
        print("7.0.1 link:", link.bounding_box())
        browser.close()


if __name__ == "__main__":
    main()
