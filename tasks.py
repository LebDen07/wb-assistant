from celery import Celery
import os
from .wildberries_client import search_wb

REDIS_URL = os.getenv("REDIS_URL")
if not REDIS_URL:
    raise RuntimeError("REDIS_URL is required for Celery broker/backend")

celery = Celery("tasks", broker=REDIS_URL, backend=REDIS_URL)

@celery.task
def do_search(query, slots=None):
    import asyncio
    return asyncio.get_event_loop().run_until_complete(search_wb(query, limit=6, filters=slots))