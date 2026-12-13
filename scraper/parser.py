"""Parse quotes from the rendered DOM snapshot returned by Playwright."""

import re
from datetime import datetime, timezone
from typing import Any

from bs4 import BeautifulSoup, Tag


WHITESPACE_RE = re.compile(r"\s+")


def clean_text(value: str | None) -> str | None:
    """Collapse whitespace and turn an empty field into ``None``."""
    if value is None:
        return None
    cleaned = WHITESPACE_RE.sub(" ", value).strip()
    return cleaned or None


def _element_text(container: Tag, selector: str) -> str | None:
    element = container.select_one(selector)
    return clean_text(element.get_text(" ", strip=True)) if element else None


def parse_quotes_html(
    rendered_html: str,
    page_number: int,
    source_url: str,
    scraped_at: str | None = None,
) -> list[dict[str, Any]]:
    """Extract quote records from the rendered HTML snapshot.

    ``rendered_html`` comes from ``page.content()`` after Playwright has waited
    for JavaScript-generated quote elements to appear.
    """
    soup = BeautifulSoup(rendered_html, "html.parser")
    timestamp = scraped_at or datetime.now(timezone.utc).isoformat(timespec="seconds")
    records: list[dict[str, Any]] = []

    for quote in soup.select(".quote"):
        quote_text = _element_text(quote, ".text")
        author = _element_text(quote, ".author")
        if not quote_text or not author:
            continue

        tags = [
            text
            for tag in quote.select(".tags .tag")
            if (text := clean_text(tag.get_text(" ", strip=True)))
        ]
        records.append(
            {
                "quote_text": quote_text,
                "author": author,
                "tags": " | ".join(tags),
                "page_number": page_number,
                "source_url": source_url,
                "scraped_at": timestamp,
            }
        )
    return records
