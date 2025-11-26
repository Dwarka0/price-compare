# backend/app/main.py
import uvicorn
from fastapi import FastAPI, Query
from .db import database, engine, metadata
from . import crud
from .schemas import SearchResult
import os

app = FastAPI(title="PriceCompare Aggregator")

@app.on_event("startup")
async def startup():
    await database.connect()
    # create tables if not exist (development mode)
    metadata.create_all(bind=engine)

@app.on_event("shutdown")
async def shutdown():
    await database.disconnect()

@app.get("/search", response_model=SearchResult)
async def search(q: str = Query(..., min_length=1), page: int = 1, per_page: int = 20):
    res = await crud.search_products(q, page=page, per_page=per_page)
    return res

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=int(os.getenv("PORT", 8000)), reload=True)
