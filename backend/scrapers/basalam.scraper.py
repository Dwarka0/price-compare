# backend/scrapers/basalam_scraper.py
import os
import httpx
import asyncio
from app.db import database
from app.crud import get_or_create_source, upsert_product

BASE_API = "https://api.basalam.com"  # مثال؛ در صورت تفاوت مستندات اصلی را ببین
API_KEY = os.getenv("BASALAM_API_KEY", "")

HEADERS = {
    "User-Agent": "PriceCompareBot/1.0 (+your-email@example.com)",
    "Authorization": f"Bearer {API_KEY}"
}

async def fetch_basalam_search(query, page=1):
    async with httpx.AsyncClient(timeout=30) as client:
        params = {"q": query, "page": page}
        resp = await client.get(f"{BASE_API}/v1/search", params=params, headers=HEADERS)
        resp.raise_for_status()
        return resp.json()

async def process_query(query):
    src = await get_or_create_source("basalam", "Basalam")
    page = 1
    while True:
        data = await fetch_basalam_search(query, page=page)
        items = data.get("items", [])
        if not items:
            break
        for it in items:
            external_id = str(it.get("id"))
            title = it.get("title") or it.get("name")
            url = it.get("url")
            image = it.get("image")
            price = float(it.get("price", 0))
            in_stock = not it.get("is_out_of_stock", False)
            extra = {"raw": it}
            await upsert_product(src.id, external_id, title, url, image, in_stock, extra, price, currency="IRR")
        page += 1
        if page > 5:  # محدودیت جهت تست/اجتناب از کاوش زیاد
            break

if __name__ == "__main__":
    import asyncio
    asyncio.run(process_query("گوشی موبایل"))
