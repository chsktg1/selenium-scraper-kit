"""HTML parsers. The demo target is the public practice site https://quotes.toscrape.com."""
from __future__ import annotations

from urllib.parse import urljoin

from bs4 import BeautifulSoup


def parse_quotes(html: str, base_url: str) -> tuple[list[dict], str | None]:
    """Return (records, next_page_url) for a quotes.toscrape.com listing page."""
    soup = BeautifulSoup(html, "html.parser")
    records = []
    for q in soup.select("div.quote"):
        records.append({
            "text": q.select_one("span.text").get_text(strip=True).strip("\u201c\u201d"),
            "author": q.select_one("small.author").get_text(strip=True),
            "tags": [t.get_text(strip=True) for t in q.select("a.tag")],
        })
    nxt = soup.select_one("li.next > a")
    return records, (urljoin(base_url, nxt["href"]) if nxt else None)
