# backend/app/schemas.py
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class PriceHistoryOut(BaseModel):
    price: float
    currency: Optional[str]
    collected_at: datetime

class ProductOut(BaseModel):
    id: int
    source: str
    external_id: str
    title: str
    url: str
    image: Optional[str]
    in_stock: Optional[bool]
    extra: Optional[dict]
    last_seen: Optional[datetime]
    price_history: Optional[List[PriceHistoryOut]] = []

class SearchResult(BaseModel):
    results: List[ProductOut]
    total: int
    page: int
    per_page: int
