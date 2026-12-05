"""Open the hosted dashboard in a headless browser so Streamlit Community Cloud keeps it awake.

Community Cloud puts an app to sleep after a stretch with no visitors, and a sleeping app shows
"This app has gone to sleep" instead of the dashboard. A plain HTTP request does not count as a
visit; a real browser session does. This script is run on a schedule by
.github/workflows/keep-awake.yml. It only reads the page; it never submits anything in the app.
"""

from __future__ import annotations

import sys
import time

from playwright.sync_api import TimeoutError as PlaywrightTimeout
from playwright.sync_api import sync_playwright

APP_URL = "https://yusenrong46-afk-burnaby-verificat-dashboardstreamlit-app-rcvryj.streamlit.app/"
WAKE_BUTTON = "Yes, get this app back up!"
READY_TEXT = "Zoning Bylaw Verification Overview"  # The dashboard's own title bar.


def main(url: str = APP_URL) -> int:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.goto(url, wait_until="domcontentloaded", timeout=60_000)
        wake = page.get_by_role("button", name=WAKE_BUTTON)
        try:
            wake.wait_for(timeout=15_000)
            print("App was asleep; waking it.")
            wake.click()
        except PlaywrightTimeout:
            print("App was awake.")
        # On Community Cloud the app renders inside an iframe; run locally, it is the page itself.
        deadline = time.monotonic() + 240
        while not any(frame.get_by_text(READY_TEXT).count() for frame in page.frames):
            if time.monotonic() > deadline:
                print("The dashboard did not render within 4 minutes.", file=sys.stderr)
                browser.close()
                return 1
            page.wait_for_timeout(2_000)
        print("Dashboard rendered.")
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:2]))
