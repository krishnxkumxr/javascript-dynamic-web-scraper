"""Command-line entry point for the JavaScript Dynamic Web Scraper."""

import argparse
import asyncio
import logging
import sqlite3
from pathlib import Path

from config import (
    CSV_PATH,
    DATABASE_PATH,
    LOG_FORMAT,
    NAVIGATION_TIMEOUT_MS,
    OUTPUT_DIR,
    REQUEST_DELAY_SECONDS,
)
from scraper.database import save_quotes
from scraper.exporter import export_csv
from scraper.scraper import scrape_quotes


LOGGER = logging.getLogger("javascript_web_scraper")


def build_argument_parser() -> argparse.ArgumentParser:
    """Define the command-line options."""
    parser = argparse.ArgumentParser(
        description="Scrape JavaScript-rendered quotes from the Quotes to Scrape practice site."
    )
    parser.add_argument("--max-pages", type=int, help="Optional cap on pages to visit.")
    parser.add_argument("--delay", type=float, default=REQUEST_DELAY_SECONDS,
                        help="Seconds to wait between page navigations (default: 1).")
    parser.add_argument("--timeout", type=int, default=NAVIGATION_TIMEOUT_MS,
                        help="Navigation and rendering timeout in milliseconds.")
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR,
                        help="Folder for quotes.csv and quotes.db.")
    parser.add_argument("--verbose", action="store_true", help="Show detailed progress logs.")
    return parser


def main() -> int:
    """Run the browser scraper, export CSV, and persist records in SQLite."""
    args = build_argument_parser().parse_args()
    logging.basicConfig(
        level=logging.INFO if args.verbose else logging.WARNING,
        format=LOG_FORMAT,
    )
    csv_path = args.output_dir / CSV_PATH.name
    database_path = args.output_dir / DATABASE_PATH.name

    try:
        quotes = asyncio.run(
            scrape_quotes(
                delay=args.delay,
                timeout_ms=args.timeout,
                max_pages=args.max_pages,
            )
        )
        written_csv = export_csv(quotes, csv_path)
        inserted = save_quotes(quotes, database_path)
    except (OSError, ValueError, sqlite3.Error) as exc:
        LOGGER.exception("The scraper could not complete: %s", exc)
        return 1
    except Exception as exc:  # Includes Playwright browser/launch/navigation errors.
        LOGGER.exception("Unexpected scraping or browser error: %s", exc)
        return 1

    print(f"Extracted {len(quotes)} unique quotes.")
    print(f"CSV:    {written_csv}")
    print(f"SQLite: {database_path} ({inserted} new rows)")
    return 0 if quotes else 1


if __name__ == "__main__":
    raise SystemExit(main())
