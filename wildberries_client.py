import os
import httpx

WB_API_KEY = os.getenv("WB_API_KEY")
WB_API_BASE = os.getenv("WB_API_BASE", "https://search.wb.ru")

async def search_wb(query: str, limit: int = 5, filters: dict = None):
    if WB_API_KEY:
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.get(f"{WB_API_BASE}/exactmatch/ru/common/v4/search", params={"query": query, "resultset": "catalog"}, headers={"Authorization": f"Bearer {WB_API_KEY}"})
            r.raise_for_status()
            return r.json()
    # mock-данные (если нет API)
    results = []
    for i in range(limit):
        results.append({
            "title": f"{query} — Пример товара #{i+1}",
            "price": 2499 + i*500,
            "rating": round(4.7 + (i*0.05), 2),
            "reviews": 100 + i*50,
            "url": f"https://www.wildberries.ru/catalog/sample/{i+1}",
            "image": "https://via.placeholder.com/200"
        })
    return results