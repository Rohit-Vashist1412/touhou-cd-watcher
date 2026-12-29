import asyncio
from mercapi import Mercapi

async def main():
    results = await Mercapi().search("東方 CD")
    for item in results.items:
        print(item)

asyncio.run(main())