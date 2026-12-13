"""Runtime configuration for Quotes to Scrape's JavaScript endpoint."""

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
START_URL = "https://quotes.toscrape.com/js/"
ALLOWED_HOST = "quotes.toscrape.com"
QUOTE_SELECTOR = ".quote"
NEXT_SELECTOR = "li.next a, a.next"
NAVIGATION_TIMEOUT_MS = 20_000
REQUEST_DELAY_SECONDS = 1.0
HEADLESS = True
OUTPUT_DIR = BASE_DIR / "output"
CSV_PATH = OUTPUT_DIR / "quotes.csv"
DATABASE_PATH = OUTPUT_DIR / "quotes.db"
LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
