import httpx
from bs4 import BeautifulSoup
from abc import ABC, abstractmethod
import asyncio 
import random

class Scraper(ABC):
    source = ""

    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30, follow_redirects=True)

    @abstractmethod
    def build_url(self, query, page):
        "Build the URL" 

    @abstractmethod
    def parse(self, soup):
        "Parse listings from url"

    @abstractmethod
    def to_listing(self, item):
        "Convert to a Listing Object"
    
    async def fetch(self, url):
        response = await self.client.get(url)
        response.raise_for_status()
        return BeautifulSoup(response.text, "html.parser")

    
    async def with_retry(self, call, tries=5):
        for attempt in range(tries):
            wait = 2 ** attempt + random.uniform(0, 1)  # backoff + jitter
            try:
                return await call()
            except httpx.HTTPStatusError as e:
                code = e.response.status_code
                if code != 429 and code < 500:
                    raise  # retrying won't fix a bad request or a block
                error = e
                retry_after = e.response.headers.get("Retry-After", "")
                if retry_after.isdigit():
                    wait = max(wait, int(retry_after))
            except httpx.TransportError as e:  # timeouts, dropped connections
                error = e
            if attempt == tries - 1:
                raise error
            print(f"{self.source}: {error!r}, retrying in {wait:.1f}s")
            await asyncio.sleep(wait)
       

    async def get_items(self, query, max_pages=3):
        listings = []
        for page in range(1, max_pages + 1):
            url = self.build_url(query, page)
            soup = await self.with_retry(lambda: self.fetch(url))
            found = self.parse(soup)
            if not found:
                break
            listings += [self.to_listing(listing) for listing in found]
            await asyncio.sleep(random.uniform(1, 2))
        return listings
