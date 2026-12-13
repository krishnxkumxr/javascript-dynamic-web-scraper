"""CSV export for extracted quote records."""

from pathlib import Path
from typing import Any

import pandas as pd


QUOTE_FIELDS = [
    "quote_text", "author", "tags", "page_number", "source_url", "scraped_at"
]


def export_csv(quotes: list[dict[str, Any]], csv_path: str | Path) -> Path:
    """Write quote records to a UTF-8 CSV file and return its path."""
    path = Path(csv_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    frame = pd.DataFrame(quotes, columns=QUOTE_FIELDS)
    frame.to_csv(path, index=False, encoding="utf-8")
    return path
