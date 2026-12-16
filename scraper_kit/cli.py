"""Command line entry point: crawl paginated quotes and export them."""
from __future__ import annotations

import argparse
import logging

from .exporters import export
from .parsers import parse_quotes

DEFAULT_START = "https://quotes.toscrape.com/"


def crawl(fetcher, start_url: str = DEFAULT_START, max_pages: int = 3) -> list[dict]:
    records, url, pages = [], start_url, 0
    while url and pages < max_pages:
        page_records, url = parse_quotes(fetcher.get(url), url)
        records.extend(page_records)
        pages += 1
    return records


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Scrape quotes.toscrape.com (demo) to CSV/JSON")
    ap.add_argument("--engine", choices=["requests", "selenium"], default="requests")
    ap.add_argument("--start-url", default=DEFAULT_START)
    ap.add_argument("--pages", type=int, default=3, help="max pages to follow")
    ap.add_argument("--out", default="output/quotes.json", help=".json or .csv path")
    ap.add_argument("--no-headless", action="store_true", help="show the browser (selenium engine)")
    ap.add_argument("--retries", type=int, default=3)
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING, format="%(levelname)s %(message)s")

    if args.engine == "selenium":
        from .fetchers import SeleniumFetcher
        fetcher = SeleniumFetcher(headless=not args.no_headless, retries=args.retries, wait_css="div.quote")
    else:
        from .fetchers import RequestsFetcher
        fetcher = RequestsFetcher(retries=args.retries)
    try:
        records = crawl(fetcher, args.start_url, args.pages)
    finally:
        fetcher.close()
    path = export(records, args.out)
    print(f"scraped {len(records)} records from {args.pages} page(s) -> {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
