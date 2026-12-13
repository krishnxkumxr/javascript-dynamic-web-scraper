"""SQLite storage for quote records with duplicate prevention."""

import sqlite3
from pathlib import Path
from typing import Any, Iterable


CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS quotes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    quote_text TEXT NOT NULL,
    author TEXT NOT NULL,
    tags TEXT NOT NULL DEFAULT '',
    page_number INTEGER NOT NULL,
    source_url TEXT NOT NULL,
    scraped_at TEXT NOT NULL,
    UNIQUE (quote_text, author)
)
"""


def save_quotes(quotes: Iterable[dict[str, Any]], database_path: str | Path) -> int:
    """Create the schema and insert new records using parameterized SQL.

    Returns the number of rows inserted. Duplicate quote/author pairs are
    ignored by the database's unique constraint.
    """
    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [
        (
            quote["quote_text"], quote["author"], quote.get("tags", ""),
            quote["page_number"], quote["source_url"], quote["scraped_at"],
        )
        for quote in quotes
    ]

    with sqlite3.connect(path) as connection:
        connection.execute(CREATE_TABLE_SQL)
        before = connection.total_changes
        connection.executemany(
            """INSERT INTO quotes
               (quote_text, author, tags, page_number, source_url, scraped_at)
               VALUES (?, ?, ?, ?, ?, ?)
               ON CONFLICT(quote_text, author) DO NOTHING""",
            rows,
        )
        return connection.total_changes - before


def count_quotes(database_path: str | Path) -> int:
    """Return the number of stored unique quotes, or zero if no DB exists."""
    path = Path(database_path)
    if not path.exists():
        return 0
    with sqlite3.connect(path) as connection:
        row = connection.execute("SELECT COUNT(*) FROM quotes").fetchone()
        return int(row[0])
