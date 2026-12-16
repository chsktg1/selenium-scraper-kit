"""Page fetchers: a requests-based fetcher with retries, and an optional headless-Chrome fetcher."""
from __future__ import annotations

import logging
import time

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

log = logging.getLogger(__name__)
DEFAULT_UA = "Mozilla/5.0 (compatible; scraper-kit-demo/0.1; +https://github.com/chsktg1)"


class RequestsFetcher:
    """Fetch static HTML with connection pooling, automatic retries and backoff."""

    def __init__(self, retries: int = 3, backoff: float = 0.5, timeout: float = 15.0, delay: float = 0.0):
        self.timeout = timeout
        self.delay = delay  # politeness delay between requests
        self.session = requests.Session()
        self.session.headers["User-Agent"] = DEFAULT_UA
        retry = Retry(total=retries, backoff_factor=backoff,
                      status_forcelist=(429, 500, 502, 503, 504), allowed_methods=("GET",))
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

    def get(self, url: str) -> str:
        if self.delay:
            time.sleep(self.delay)
        log.info("GET %s", url)
        resp = self.session.get(url, timeout=self.timeout)
        resp.raise_for_status()
        return resp.text

    def close(self) -> None:
        self.session.close()


class SeleniumFetcher:
    """Fetch JavaScript-rendered pages with Chrome (headless by default).

    Requires Chrome installed; Selenium Manager resolves the driver automatically.
    """

    def __init__(self, headless: bool = True, retries: int = 3, wait_css: str | None = None, timeout: float = 15.0):
        from selenium import webdriver  # imported lazily so the requests path has no Chrome dependency

        opts = webdriver.ChromeOptions()
        if headless:
            opts.add_argument("--headless=new")
        for arg in ("--no-sandbox", "--disable-dev-shm-usage", f"--user-agent={DEFAULT_UA}"):
            opts.add_argument(arg)
        self.driver = webdriver.Chrome(options=opts)
        self.retries = retries
        self.wait_css = wait_css
        self.timeout = timeout

    def get(self, url: str) -> str:
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support import expected_conditions as EC
        from selenium.webdriver.support.ui import WebDriverWait

        last_err: Exception | None = None
        for attempt in range(1, self.retries + 1):
            try:
                self.driver.get(url)
                if self.wait_css:
                    WebDriverWait(self.driver, self.timeout).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, self.wait_css)))
                return self.driver.page_source
            except Exception as err:  # noqa: BLE001 - retry on any driver error
                last_err = err
                log.warning("attempt %d/%d failed for %s: %s", attempt, self.retries, url, err)
                time.sleep(0.5 * 2 ** (attempt - 1))
        raise RuntimeError(f"failed to load {url}") from last_err

    def close(self) -> None:
        self.driver.quit()
