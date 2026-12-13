# JavaScript Dynamic Web Scraper

A beginner-friendly Python project that uses Playwright and headless Chromium to collect JavaScript-rendered quotes from the public Quotes to Scrape practice site. It follows the site's Next link, cleans the rendered content, exports a CSV with pandas, and stores unique records in SQLite.

> **Practice site only:** the target is `https://quotes.toscrape.com/js/`. The ToScrape sandbox describes this endpoint as its JavaScript-generated quotes challenge. The extracted quotes are public practice content, not job, account, or private data. The scraper stays on the `/js/` path, uses a one-second delay between pages, and does not use proxies or bypass any protections. Check the site guidance again before adapting this project to another source.

## Objective

Demonstrate the complete browser-automation workflow for a site where quote cards are added by JavaScript: launch Chromium, wait for rendered elements, read the rendered DOM, follow pagination, normalize records, and persist verified results.

## Why Playwright?

The `/js/` endpoint generates quote cards in the browser. A plain HTTP response does not represent the same rendered page content that a visitor sees. Playwright launches Chromium, executes the page's JavaScript, waits for `.quote` elements to appear, and then gives the scraper access to the rendered DOM. Beautiful Soup parses that DOM snapshot into Python records. Requests alone is deliberately not used to extract the quotes.

## Features

- Uses Python Playwright with Chromium in headless mode by default.
- Waits for visible quote elements after page navigation.
- Extracts quote text, author, normalized tags, page number, source URL, and UTC scrape timestamp.
- Finds and follows the Next Page link until it is missing, hidden, disabled, invalid, or repeats.
- Uses a one-second delay between page navigations and accepts a configurable delay.
- Deduplicates records by quote text and author both in memory and through a SQLite unique constraint.
- Exports actual scraped records to `output/quotes.csv` and `output/quotes.db`.
- Logs page progress and handles browser launch, navigation, HTTP status, and rendering timeouts.
- Includes local fixture-based parser tests and SQLite tests.

## Technologies

Python 3, Playwright, Chromium, Beautiful Soup 4, pandas, SQLite3, CSV, logging, and pytest.

## Installation

Clone the repository and enter the project directory:

```bash
git clone https://github.com/krishnxkumxr/javascript-dynamic-web-scraper.git
cd javascript-dynamic-web-scraper
```

Create and activate a virtual environment, then install packages and Chromium:

```powershell
# Windows PowerShell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
playwright install chromium
```

```bash
# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

`playwright install chromium` downloads the browser binary used by Playwright.

## Execute the scraper

```bash
python main.py
```

See detailed page progress:

```bash
python main.py --verbose
```

Set a shorter page limit while trying the program or adjust navigation pacing:

```bash
python main.py --max-pages 2 --verbose
python main.py --delay 1.5 --timeout 30000
python main.py --help
```

The default run writes the CSV and SQLite database into `output/`.

### Example terminal output

```text
2026-12-13 18:16:38 | INFO | scraper.scraper | Opening page 1: https://quotes.toscrape.com/js/
2026-12-13 18:16:40 | INFO | scraper.scraper | Page 1: rendered locator count=10, parsed records=10
...
2026-12-13 18:16:56 | INFO | scraper.scraper | Finished: 100 unique quote records from 10 pages.
Extracted 100 unique quotes.
CSV:    output/quotes.csv
SQLite: output/quotes.db (100 new rows)
```

Counts can change if the practice site content changes. A repeated run keeps the rows already stored and reports zero new inserts when no new quotes were added.

## Sample CSV output

The checked-in CSV is generated from the actual Playwright run. Its columns are:

```csv
quote_text,author,tags,page_number,source_url,scraped_at
“The world as we have created it is a process of our thinking. It cannot be changed without changing our thinking.”,Albert Einstein,change | deep-thoughts | thinking | world,1,https://quotes.toscrape.com/js/,2026-12-13T12:46:40+00:00
```

This is the first actual row from `output/quotes.csv`; the timestamp is UTC.

## SQLite database

`output/quotes.db` contains a `quotes` table:

| Column | Type | Purpose |
| --- | --- | --- |
| `id` | INTEGER primary key | Local record identifier |
| `quote_text` | TEXT | Normalized quote text |
| `author` | TEXT | Cleaned author name |
| `tags` | TEXT | Tags joined with ` | ` |
| `page_number` | INTEGER | Listing page where the quote was found |
| `source_url` | TEXT | URL of that rendered page |
| `scraped_at` | TEXT | UTC ISO 8601 timestamp |

All writes use parameterized SQL. The `(quote_text, author)` pair is unique, so repeated runs do not insert duplicate records. The SQLite context manager commits successful writes and rolls back on database errors.

## Pagination approach

After reading each page, the scraper checks the Playwright locator `li.next a, a.next`. It resolves the link relative to the current page, checks that it remains on the authorized `/js/` path, waits one second, navigates, and waits again for `.quote` elements. A set of visited URLs prevents loops. When there is no visible, enabled Next link, pagination ends. The output page number is incremented as each next page is visited.

## Project architecture

```text
javascript-web-scraper/
├── scraper/
│   ├── __init__.py
│   ├── browser.py    # Chromium launch helper
│   ├── scraper.py    # Browser lifecycle, pagination, and scraping loop
│   ├── parser.py     # Quote extraction and text cleanup
│   ├── database.py   # SQLite schema and duplicate-safe inserts
│   └── exporter.py   # pandas CSV export
├── output/
│   ├── .gitkeep
│   ├── quotes.csv   # Genuine scraped sample output
│   └── quotes.db    # Genuine scraped sample output
├── tests/
│   ├── test_parser.py
│   └── test_database.py
├── main.py
├── config.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Error handling

- Playwright navigation and rendering operations use configurable timeouts.
- HTTP responses with an error status are logged and stop the affected traversal.
- Browser and navigation failures are logged, and Chromium is closed in a `finally` block.
- Missing quote text or authors are skipped; missing tags become an empty string.
- Invalid, repeated, or out-of-scope next links stop pagination safely.
- SQLite errors are handled by the CLI and transactions are rolled back by `sqlite3`.

## Tests

The pytest suite uses small local HTML snippets and temporary SQLite databases, not network requests:

```bash
pytest -v
```

## Limitations

- Selectors are tailored to the practice site's current markup and may need updates if it changes.
- The delay is between listing-page navigations; each page currently renders all of its quote cards without further scrolling.
- This is a learning project for a dedicated sandbox, not a general scraper for arbitrary websites.
- It stores quotes and tags in a compact CSV/SQLite layout; tags are represented as a pipe-separated string.

## Future improvements

- Add browser tests using a local JavaScript fixture server for pagination edge cases.
- Add retry/backoff for transient navigation failures while keeping a strict request budget.
- Add optional JSON export or a small search interface over the database.
- Add schema/version metadata and a compact scrape summary report.
