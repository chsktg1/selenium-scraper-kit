# selenium-scraper-kit

> **Demo / portfolio project.** A small, readable scraping toolkit showing how I structure scrapers for clients. It targets [quotes.toscrape.com](https://quotes.toscrape.com), a public site built for scraping practice.

## What it does
- **Two engines, one interface:** `requests` + BeautifulSoup for static pages, or **Selenium headless Chrome** for JavaScript-rendered pages (`--engine selenium`).
- **Resilience:** HTTP retries with exponential backoff on 429/5xx, driver-level retries and explicit waits in Selenium, optional politeness delay.
- **Pagination:** follows "Next" links up to `--pages`.
- **Export:** CSV or JSON, picked by the output file extension.
- **Tested offline:** parser, crawler and exporters are covered by pytest using a fake fetcher (no network needed).

## Layout
```
scraper_kit/
  fetchers.py   RequestsFetcher (retries) and SeleniumFetcher (headless Chrome)
  parsers.py    BeautifulSoup parser for the demo site
  exporters.py  CSV / JSON writers
  cli.py        crawl loop + command line
tests/          pytest suite
```

## Run it
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# static pages (no browser needed)
python -m scraper_kit.cli --pages 3 --out output/quotes.json
python -m scraper_kit.cli --pages 2 --out output/quotes.csv

# JavaScript-rendered variant of the site, via headless Chrome (needs Chrome installed)
python -m scraper_kit.cli --engine selenium --start-url https://quotes.toscrape.com/js/ --out output/quotes_js.json

pytest -q
```

Example output:
```
scraped 30 records from 3 page(s) -> output/quotes.json
```

## Adapting it
Write a new `parse_<site>(html, base_url) -> (records, next_url)` in `parsers.py` and pass it to the crawl loop. Always check a site's terms and `robots.txt` before scraping it.

## License
MIT
