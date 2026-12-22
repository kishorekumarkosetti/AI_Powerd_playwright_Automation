from playwright.sync_api import sync_playwright


def capture_context(url: str, max_chars: int = 15000) -> str:
    """Return the ARIA snapshot of the page so the AI can use real roles/labels."""
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(url, wait_until='domcontentloaded')
        snapshot = page.locator('body').aria_snapshot()
        browser.close()
    return snapshot[:max_chars]
