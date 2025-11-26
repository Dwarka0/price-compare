# backend/app/models.py
from sqlalchemy import Table, Column, Integer, String, Float, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from .db import metadata

sources = Table(
    "sources",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("slug", String, unique=True, nullable=False),  # e.g., digikala, torob, basalam
    Column("name", String, nullable=False),
    Column("meta", JSON, nullable=True),
)

products = Table(
    "products",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("source_id", Integer, ForeignKey("sources.id"), nullable=False),
    Column("external_id", String, nullable=False),  # id in source
    Column("title", String, nullable=False),
    Column("url", String, nullable=False),
    Column("image", String, nullable=True),
    Column("in_stock", Boolean, nullable=True),
    Column("extra", JSON, nullable=True),  # any source-specific data (seller, attrs)
    Column("last_seen", DateTime, server_default=func.now(), onupdate=func.now()),
    Column("created_at", DateTime, server_default=func.now()),
)

price_history = Table(
    "price_history",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("product_id", Integer, ForeignKey("products.id"), nullable=False),
    Column("price", Float, nullable=False),
    Column("currency", String, default="IRR"),
    Column("collected_at", DateTime, server_default=func.now()),
)
