from typing import Any, Dict

from ..config import RAPIDAPI_HOST, RAPIDAPI_KEY
from ..utils.cache import TTLCache
from ..utils.http import get_json

BASE_URL = "https://real-time-amazon-data.p.rapidapi.com"

_cache = TTLCache()


def search_products(query: str, country: str = "US", page: int = 1) -> Dict[str, Any]:
    if not RAPIDAPI_KEY:
        raise RuntimeError("RAPIDAPI_KEY is not set")

    cache_key = (query.lower(), country, page)
    cached = _cache.get(cache_key)
    if cached is not None:
        return cached

    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": RAPIDAPI_HOST,
    }
    params = {"query": query, "country": country, "page": page}
    result = get_json(f"{BASE_URL}/search", params=params, headers=headers)
    _cache.set(cache_key, result)
    return result
