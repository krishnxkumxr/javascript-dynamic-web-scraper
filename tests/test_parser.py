"""Parser tests using small local HTML fixtures (no network access)."""

from scraper.parser import parse_quotes_html


def test_parse_quote_fields_and_normalize_tags() -> None:
    html = """
    <div class="quote">
      <span class="text"> “ A quote\n with extra spacing. ” </span>
      <small class="author">  Ada   Lovelace </small>
      <div class="tags"><a class="tag"> test </a><a class="tag"> python </a></div>
    </div>
    """
    records = parse_quotes_html(
        html, page_number=3, source_url="https://quotes.toscrape.com/js/page/3/",
        scraped_at="2026-12-13T12:00:00+00:00",
    )

    assert records == [
        {
            "quote_text": "“ A quote with extra spacing. ”",
            "author": "Ada Lovelace",
            "tags": "test | python",
            "page_number": 3,
            "source_url": "https://quotes.toscrape.com/js/page/3/",
            "scraped_at": "2026-12-13T12:00:00+00:00",
        }
    ]


def test_missing_author_or_quote_is_skipped_and_missing_tags_are_empty() -> None:
    html = '''
    <div class="quote"><span class="text">Keep this</span><small class="author"> Author </small></div>
    <div class="quote"><span class="text">No author here</span></div>
    <div class="quote"><small class="author">No text</small></div>
    '''
    records = parse_quotes_html(html, 1, "https://quotes.toscrape.com/js/")

    assert len(records) == 1
    assert records[0]["quote_text"] == "Keep this"
    assert records[0]["tags"] == ""


def test_empty_page_returns_no_quotes() -> None:
    assert parse_quotes_html("<html><body>No cards</body></html>", 1, "https://quotes.toscrape.com/js/") == []
