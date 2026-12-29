import asyncio
import random
from datetime import datetime, timezone

import httpx
from mercapi import Mercapi
from mercapi.requests import SearchRequestData
from src.models import Listing

CONDITIONS = {
    1: "New", 2: "Like new", 3: "Good",
    4: "Some wear", 5: "Worn", 6: "Poor",
}
NEWEST = SearchRequestData.SortBy.SORT_CREATED_TIME


async def check_status(response):
    response.raise_for_status()


api = Mercapi(httpx_client=httpx.AsyncClient(timeout=20, event_hooks={"response": [check_status]}))


async def with_retry(call, tries=5):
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
        print(f"Mercari: {error!r}, retrying in {wait:.1f}s")
        await asyncio.sleep(wait)


def to_listing(item):
    return Listing(
        source="mercari",
        item_id=item.id_,
        title=item.name,
        price_jpy=item.price,
        url=f"https://buyee.jp/mercari/item/{item.id_}",
        image_url=item.thumbnails[0] if item.thumbnails else None,
        found_at=datetime.now(timezone.utc),
        condition=CONDITIONS.get(item.item_condition_id),
        is_auction=item.auction is not None,
    )


async def get_items(query, exclude=None, max_pages=3):
    results = await with_retry(
        lambda: api.search(query, exclude=exclude, sort_by=NEWEST)
    )
    listings = []
    for page in range(1, max_pages + 1):
        listings += [to_listing(i) for i in results.items if not i.is_no_price]
        if page == max_pages or not results.meta.next_page_token:
            break
        await asyncio.sleep(random.uniform(1, 2))  
        results = await with_retry(results.next_page)
    return listings


if __name__ == "__main__":
    listing = asyncio.run(get_items("東方 CD", exclude="ポスター"))
    print(listing[0])
        