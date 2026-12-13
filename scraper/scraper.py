"""Use Playwright Chromium to collect JavaScript-rendered quotes."""

import asyncio
import logging
from typing import Any
from urllib.parse import urljoin, urlparse

from playwright.async_api import Browser, Page, Playwright, TimeoutError as PlaywrightTimeoutError
from playwright.async_api import async_playwright

from config import (
    ALLOWED_HOST,
    NAVIGATION_TIMEOUT_MS,
    NEXT_SELECTOR,
    QUOTE_SELECTOR,
    REQUEST_DELAY_SECONDS,
    START_URL,
)
from .browser import launch_browser
from .parser import parse_quotes_html


LOGGER = logging.getLogger(__name__)


def _is_allowed_url(url: str) -> bool:
    """Keep browser navigation on the target site's JavaScript endpoint."""
    parsed = urlparse(url)
    return (
        parsed.scheme == "https"
        and parsed.netloc == ALLOWED_HOST
        and (parsed.path == "/js" or parsed.path.startswith("/js/"))
    )


async def _open_page(page: Page, url: str, timeout_ms: int) -> bool:
    """Navigate and wait until JavaScript-rendered quote cards exist."""
    try:
        response = await page.goto(
            url, wait_until="domcontentloaded", timeout=timeout_ms
        )
        if response is not None and response.status >= 400:
            LOGGER.error("HTTP %s while opening %s", response.status, url)
            return False
        if not _is_allowed_url(page.url):
            LOGGER.error("Navigation redirected outside the allowed path: %s", page.url)
            return False
        await page.locator(QUOTE_SELECTOR).first.wait_for(
            state="visible", timeout=timeout_ms
        )
        return True
    except PlaywrightTimeoutError:
        LOGGER.error("Timed out waiting for rendered quote content at %s", url)
    except Exception as exc:  # Playwright can report browser and navigation errors.
        LOGGER.error("Could not navigate to %s: %s", url, exc)
    return False


async def _collect_pages(
    page: Page,
    delay: float,
    timeout_ms: int,
    max_pages: int | None,
) -> list[dict[str, Any]]:
    """Collect pages until pagination ends, fails, repeats, or reaches a limit."""
    jobs: list[dict[str, Any]] = []
    visited_urls: set[str] = set()
    current_url: str | None = START_URL
    page_number = 1

    while current_url and (max_pages is None or page_number <= max_pages):
        if not _is_allowed_url(current_url):
            LOGGER.warning("Stopping at out-of-scope URL: %s", current_url)
            break
        if current_url in visited_urls:
            LOGGER.warning("Stopping because the page URL repeated: %s", current_url)
            break
        visited_urls.add(current_url)

        LOGGER.info("Opening page %d: %s", page_number, current_url)
        if not await _open_page(page, current_url, timeout_ms):
            break

        # The locator confirms JavaScript content exists; page.content() captures
        # the rendered DOM for the dedicated Beautiful Soup parser.
        rendered_count = await page.locator(QUOTE_SELECTOR).count()
        rendered_html = await page.content()
        page_records = parse_quotes_html(rendered_html, page_number, page.url)
        LOGGER.info(
            "Page %d: rendered locator count=%d, parsed records=%d",
            page_number,
            rendered_count,
            len(page_records),
        )
        jobs.extend(page_records)

        next_link = page.locator(NEXT_SELECTOR).first
        if await next_link.count() == 0:
            LOGGER.info("No Next Page link found; pagination is complete.")
            break
        if not await next_link.is_visible() or not await next_link.is_enabled():
            LOGGER.info("Next Page link is hidden or disabled; pagination is complete.")
            break

        href = await next_link.get_attribute("href")
        if not href:
            LOGGER.info("Next Page link has no href; pagination is complete.")
            break
        next_url = urljoin(page.url, href)
        if not _is_allowed_url(next_url) or next_url in visited_urls:
            LOGGER.warning("Ignoring invalid or repeated Next Page URL: %s", next_url)
            break

        if delay:
            await asyncio.sleep(delay)
        current_url = next_url
        page_number += 1

    # Some practice sites repeat a record on adjacent pages; keep the first copy.
    unique: dict[tuple[str, str], dict[str, Any]] = {}
    for record in jobs:
        unique.setdefault((record["quote_text"], record["author"]), record)
    LOGGER.info("Finished: %d unique quote records from %d pages.", len(unique), len(visited_urls))
    return list(unique.values())


async def _scrape_with_browser(
    playwright: Playwright,
    delay: float,
    timeout_ms: int,
    max_pages: int | None,
) -> list[dict[str, Any]]:
    """Launch and always close a Chromium browser for one scrape session."""
    browser: Browser | None = None
    try:
        browser = await launch_browser(playwright)
        page = await browser.new_page()
        page.set_default_timeout(timeout_ms)
        return await _collect_pages(page, delay, timeout_ms, max_pages)
    finally:
        if browser is not None:
            await browser.close()
            LOGGER.info("Chromium browser closed.")


async def scrape_quotes(
    delay: float = REQUEST_DELAY_SECONDS,
    timeout_ms: int = NAVIGATION_TIMEOUT_MS,
    max_pages: int | None = None,
) -> list[dict[str, Any]]:
    """Scrape all available practice pages using headless Chromium."""
    if delay < 0:
        raise ValueError("delay must be zero or greater")
    if timeout_ms < 1:
        raise ValueError("timeout_ms must be a positive integer")
    if max_pages is not None and max_pages < 1:
        raise ValueError("max_pages must be at least 1")

    async with async_playwright() as playwright:
        return await _scrape_with_browser(playwright, delay, timeout_ms, max_pages)
