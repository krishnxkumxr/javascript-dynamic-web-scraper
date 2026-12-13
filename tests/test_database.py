"""SQLite schema and duplicate handling tests."""

import sqlite3

from scraper.database import count_quotes, save_quotes


def test_database_saves_records_and_ignores_duplicates(tmp_path) -> None:
    path = tmp_path / "quotes.db"
    record = {
        "quote_text": "A fixture quote for a database unit test.",
        "author": "Unit Test Author",
        "tags": "fixture | test",
        "page_number": 2,
        "source_url": "https://quotes.toscrape.com/js/page/2/",
        "scraped_at": "2026-12-13T12:00:00+00:00",
    }

    assert save_quotes([record, record], path) == 1
    assert save_quotes([record], path) == 0
    assert count_quotes(path) == 1

    with sqlite3.connect(path) as connection:
        columns = {row[1] for row in connection.execute("PRAGMA table_info(quotes)")}
        stored = connection.execute(
            "SELECT quote_text, author, tags, page_number FROM quotes"
        ).fetchone()

    assert columns == {
        "id", "quote_text", "author", "tags", "page_number", "source_url", "scraped_at"
    }
    assert stored == (
        "A fixture quote for a database unit test.", "Unit Test Author",
        "fixture | test", 2,
    )


def test_count_is_zero_for_missing_database(tmp_path) -> None:
    assert count_quotes(tmp_path / "not-created.db") == 0
