import csv
import json

from scraper_kit.cli import crawl
from scraper_kit.exporters import export
from scraper_kit.parsers import parse_quotes

PAGE1 = """<html><body>
<div class="quote"><span class="text">\u201cHello world.\u201d</span>
 <small class="author">Ada Lovelace</small>
 <div class="tags"><a class="tag">code</a><a class="tag">history</a></div></div>
<div class="quote"><span class="text">\u201cSecond.\u201d</span><small class="author">Alan Turing</small></div>
<ul class="pager"><li class="next"><a href="/page/2/">Next</a></li></ul></body></html>"""
PAGE2 = """<html><body><div class="quote"><span class="text">\u201cLast.\u201d</span>
<small class="author">Grace Hopper</small></div></body></html>"""


class FakeFetcher:
    pages = {"https://example.test/": PAGE1, "https://example.test/page/2/": PAGE2}

    def get(self, url):
        return self.pages[url]


def test_parse_quotes_extracts_fields_and_next_link():
    records, nxt = parse_quotes(PAGE1, "https://example.test/")
    assert records[0] == {"text": "Hello world.", "author": "Ada Lovelace", "tags": ["code", "history"]}
    assert len(records) == 2
    assert nxt == "https://example.test/page/2/"


def test_crawl_follows_pagination_and_respects_limit():
    assert len(crawl(FakeFetcher(), "https://example.test/", max_pages=5)) == 3
    assert len(crawl(FakeFetcher(), "https://example.test/", max_pages=1)) == 2


def test_export_csv_and_json(tmp_path):
    records = crawl(FakeFetcher(), "https://example.test/")
    data = json.loads(export(records, tmp_path / "q.json").read_text(encoding="utf-8"))
    assert data[0]["author"] == "Ada Lovelace"
    rows = list(csv.DictReader((export(records, tmp_path / "q.csv")).open(encoding="utf-8")))
    assert rows[0]["tags"] == "code|history" and len(rows) == 3
