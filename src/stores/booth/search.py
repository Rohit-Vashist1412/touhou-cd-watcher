from datetime import datetime, timezone
from urllib.parse import quote

from src.models import Listing
from src.stores.scraper import Scraper


class Booth(Scraper):
    source = "booth"

    def build_url(self, query, page):
        q = quote(query, safe="")
        return f"https://booth.pm/en/search/{q}?in_stock=true&page={page}"

    def parse(self, soup):
        return soup.select("li.item-card")

    def to_listing(self, item):
        item_id = item["data-product-id"]
        image = item.select_one("[data-original]")
        return Listing(
            source=self.source,
            item_id=item_id,
            title=item.select_one(".item-card__title").get_text(strip=True),
            price_jpy=int(item["data-product-price"]),
            url=f"https://booth.pm/en/items/{item_id}",
            image_url=image["data-original"] if image else None,
            found_at=datetime.now(timezone.utc),
            condition=None,
            is_auction=False,
        )