"""Chromium launch helpers."""

from playwright.async_api import Browser, Playwright

from config import HEADLESS


async def launch_browser(playwright: Playwright) -> Browser:
    """Launch Chromium in headless mode unless configuration says otherwise."""
    return await playwright.chromium.launch(headless=HEADLESS)
