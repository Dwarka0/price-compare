# backend/app/crud.py
from .db import database
from .models import products, sources, price_history
from sqlalchemy import select, and_, desc
from typing import List, Dict, Any

async def get_or_create_source(slug: str, name: str, meta: Dict = None):
    query = select([sources]).where(sources.c.slug == slug)
    row = await database.fetch_one(query)
    if row:
        return row
    ins = sources.insert().values(slug=slug, name=name, meta=meta)
    last = await database.execute(ins)
    query = select([sources]).where(sources.c.id == last)
    return await database.fetch_one(query)

async def upsert_product(source_id: int, external_id: str, title: str, url: str, image: str, in_stock: bool, extra: Dict, price: float, currency: str = "IRR"):
    # check existing product
    q = select([products]).where(
        and_(products.c.source_id == source_id, products.c.external_id == external_id)
    )
    row = await database.fetch_one(q)
    if row:
        # update basic fields
        await database.execute(products.update().where(products.c.id==row.id).values(
            title=title, url=url, image=image, in_stock=in_stock, extra=extra
        ))
        product_id = row.id
    else:
        product_id = await database.execute(products.insert().values(
            source_id=source_id, external_id=external_id, title=title, url=url, image=image,
            in_stock=in_stock, extra=extra
        ))
    # insert price history
    await database.execute(price_history.insert().values(
        product_id=product_id, price=price, currency=currency
    ))
    return product_id

async def search_products(q: str, page: int = 1, per_page: int = 20):
    # simple case-insensitive partial match on title
    offset = (page-1)*per_page
    query = select([products]).where(products.c.title.ilike(f"%{q}%")).limit(per_page).offset(offset)
    rows = await database.fetch_all(query)
    total_q = select([products.c.id]).where(products.c.title.ilike(f"%{q}%"))
    total = len(await database.fetch_all(total_q))
    results = []
    for r in rows:
        # get latest price
        phq = select([price_history]).where(price_history.c.product_id==r.id).order_by(desc(price_history.c.collected_at)).limit(5)
        ph = await database.fetch_all(phq)
        ph_out = [{"price": p.price, "currency": p.currency, "collected_at": p.collected_at} for p in ph]
        # get source slug
        s = await database.fetch_one(select([sources]).where(sources.c.id==r.source_id))
        results.append({
            "id": r.id,
            "source": s.slug if s else None,
            "external_id": r.external_id,
            "title": r.title,
            "url": r.url,
            "image": r.image,
            "in_stock": r.in_stock,
            "extra": r.extra,
            "last_seen": r.last_seen,
            "price_history": ph_out
        })
    return {"results": results, "total": total, "page": page, "per_page": per_page}
