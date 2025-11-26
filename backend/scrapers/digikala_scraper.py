# backend/scrapers/digikala_scraper.py
import asyncio
import os
from playwright.async_api import async_playwright
from app.crud import get_or_create_source, upsert_product
from app.db import database

USER_AGENT = "PriceCompareBot/1.0 (+your-email@example.com)"

async def scrape_digikala_search(query, max_pages=2, delay_between=2):
    src = await get_or_create_source("digikala", "Digikala")
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(user_agent=USER_AGENT)
        page = await context.new_page()
        for page_no in range(1, max_pages+1):
            url = f"https://www.digikala.com/search/{query}/?page={page_no}"
            await page.goto(url, timeout=60000)
            await page.wait_for_timeout(1500)
            # selector ممکن است تغییر کند؛ این نمونه عمومی است
            cards = await page.query_selector_all("div.c-product-card")  # مثال
            if not cards:
                break
            for c in cards:
                try:
                    title = (await c.query_selector_eval("a.c-product-box__title", "el => el.innerText")) or ""
                    href = (await c.query_selector_eval("a.c-product-box__title", "el => el.href")) or ""
                    img = None
                    try:
                        img = await c.query_selector_eval("img", "el => el.src")
                    except:
                        pass
                    price_text = ""
                    try:
                        price_text = await c.query_selector_eval(".c-price__value", "el => el.innerText")
                    except:
                        pass
                    price_num = 0.0
                    if price_text:
                        # پاکسازی عدد (مثال)
                        price_num = float("".join(ch for ch in price_text if ch.isdigit()))
                    external_id = href.split("/")[-2] if href else title[:50]
                    in_stock = True
                    extra = {}
                    await upsert_product(src.id, external_id, title, href, img, in_stock, extra, price_num, currency="IRR")
                except Exception as e:
                    print("card parse error:", e)
            await page.wait_for_timeout(delay_between*1000)
        await browser.close()

if __name__ == "__main__":
    import asyncio
    asyncio.run(scrape_digikala_search("گوشی"))
