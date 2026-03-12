import httpx
import time

FALLBACK_RATE = 4.5  # 1 CNY = 4.5 TRY
_cache: dict = {"rate": None, "ts": 0}
CACHE_TTL = 3600  # 1 saat


async def get_cny_to_try() -> float:
    """CNY→TRY kurunu döner. Önce cache, yoksa API, olmaz fallback."""
    now = time.time()
    if _cache["rate"] and now - _cache["ts"] < CACHE_TTL:
        return _cache["rate"]

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            res = await client.get("https://api.exchangerate-api.com/v4/latest/CNY")
            data = res.json()
            rate = data["rates"]["TRY"]
            _cache["rate"] = rate
            _cache["ts"] = now
            return rate
    except Exception:
        return FALLBACK_RATE


def cny_to_try_sync() -> float:
    """Cached değer varsa döner, yoksa fallback."""
    if _cache["rate"]:
        return _cache["rate"]
    return FALLBACK_RATE
