import os

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

async def extract_slots_from_text(text: str) -> dict:
    slots = {"query": text}
    import re
    m = re.search(r"до\s*([0-9\s]+)\s*₽?", text)
    if m:
        slots["budget_to"] = int(m.group(1).replace(" ", ""))
    if "водонепр" in text.lower():
        slots.setdefault("features", []).append("waterproof")
    if "шум" in text.lower():
        slots.setdefault("features", []).append("noise_cancellation")
    return slots

async def build_search_query(slots: dict) -> str:
    parts = [slots.get("query","")]
    if "budget_to" in slots:
        parts.append(f"до {slots['budget_to']} руб")
    if "features" in slots:
        parts += slots["features"]
    return " ".join(parts).strip()