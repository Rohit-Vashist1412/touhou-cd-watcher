from datetime import datetime
from pydantic import BaseModel

class Listing(BaseModel):
    source: str              # "mercari" or "booth"
    item_id: str
    title: str
    price_jpy: int | None = None   
    url: str
    image_url: str | None = None
    circle: str | None = None
    found_at: datetime
    condition: str | None = None
    is_auction: bool = False 

class Circle(BaseModel):
    name: str
    aliases: list[str] = []    # other spellings, Japanese names

class Watchlist(BaseModel):
    circles: list[Circle]
    exclude_words: list[str] = []
    max_price_jpy: int