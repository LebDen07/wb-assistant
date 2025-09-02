from fastapi import FastAPI, Request, BackgroundTasks
import os
from .db import engine
from .models import Base, UserSession
from .bot_logic import extract_slots_from_text, build_search_query
from .tasks import do_search

Base.metadata.create_all(bind=engine)

app = FastAPI()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TELEGRAM_BOT_TOKEN:
    raise RuntimeError("TELEGRAM_BOT_TOKEN is required")
TELEGRAM_API = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"

@app.get("/")
async def root():
    return {"ok": True, "msg": "WB Assistant running"}

@app.post("/webhook")
async def telegram_webhook(request: Request, background_tasks: BackgroundTasks):
    update = await request.json()
    msg = update.get("message") or update.get("edited_message")
    if not msg:
        return {"ok": True}
    chat_id = msg["chat"]["id"]
    text = msg.get("text", "")
    slots = await extract_slots_from_text(text)
    query = await build_search_query(slots)
    task = do_search.delay(query, slots)
    await send_message(chat_id, "Ищу лучшие варианты — скоро пришлю первые результаты.")
    background_tasks.add_task(wait_and_send_results, chat_id, task.id)
    return {"ok": True}

async def wait_and_send_results(chat_id, task_id):
    import asyncio
    from celery.result import AsyncResult
    res = AsyncResult(task_id)
    for _ in range(30):
        if res.ready():
            data = res.result
            await send_search_results(chat_id, data)
            return
        await asyncio.sleep(1)
    await send_message(chat_id, "Долго обрабатывается. Попробуй ещё раз позже.")

async def send_search_results(chat_id, items):
    for it in items[:5]:
        text = f"{it['title']}\nЦена: {it['price']} ₽\n★ {it['rating']} ({it['reviews']} отзывов)\n{it['url']}"
        await send_message(chat_id, text)

async def send_message(chat_id, text):
    async with httpx.AsyncClient() as client:
        await client.post(f"{TELEGRAM_API}/sendMessage", json={"chat_id": chat_id, "text": text})