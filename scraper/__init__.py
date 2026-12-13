"""Playwright-based dynamic quote scraper package."""

from .parser import parse_quotes_html
from .scraper import scrape_quotes

__all__ = ["parse_quotes_html", "scrape_quotes"]
