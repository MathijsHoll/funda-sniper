import re
from contextlib import contextmanager

from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth

# Text Funda's anti-bot challenge page shows instead of real content.
BLOCK_MARKERS = [
    "verifiëren dat onze bezoekers echte mensen zijn",
    "We houden ons platform graag veilig en spamvrij",
]

COOKIE_ACCEPT_NAME = re.compile("Alles accepteren", re.IGNORECASE)


class BlockedError(Exception):
    pass


def is_blocked(html: str) -> bool:
    return any(marker in html for marker in BLOCK_MARKERS)


def accept_cookies(page) -> None:
    try:
        page.get_by_role("button", name=COOKIE_ACCEPT_NAME).click(timeout=4000)
        page.wait_for_timeout(500)
    except Exception:
        pass


@contextmanager
def browser_page():
    # Plain headless Playwright is fingerprinted and blocked by Funda even from a
    # residential IP; playwright-stealth patches the automation tells that trigger it.
    with Stealth().use_sync(sync_playwright()) as pw:
        browser = pw.chromium.launch(headless=True)
        context = browser.new_context(locale="nl-NL", viewport={"width": 1366, "height": 900})
        page = context.new_page()
        try:
            yield page
        finally:
            context.close()
            browser.close()
