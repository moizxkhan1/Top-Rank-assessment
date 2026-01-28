from typing import Any, Dict

from ..config import SERPAPI_API_KEY
from ..utils.cache import TTLCache
from ..utils.http import get_json

BASE_URL = "https://serpapi.com/search"

_cache = TTLCache()


def search_products(query: str, amazon_domain: str = "amazon.com", page: int = 1) -> Dict[str, Any]:
    if not SERPAPI_API_KEY:
        raise RuntimeError("SERPAPI_API_KEY is not set")

    cache_key = ("search", query.lower(), amazon_domain, page)
    cached = _cache.get(cache_key)
    if cached is not None:
        return cached

    params = {
        "engine": "amazon",
        "api_key": SERPAPI_API_KEY,
        "k": query,
        "amazon_domain": amazon_domain,
        "page": page,
    }
    result = get_json(BASE_URL, params=params)
    _cache.set(cache_key, result)
    return result


def get_product(asin: str, amazon_domain: str = "amazon.com") -> Dict[str, Any]:
    if not SERPAPI_API_KEY:
        raise RuntimeError("SERPAPI_API_KEY is not set")

    cache_key = ("product", asin, amazon_domain)
    cached = _cache.get(cache_key)
    if cached is not None:
        return cached

    params = {
        "engine": "amazon_product",
        "api_key": SERPAPI_API_KEY,
        "asin": asin,
        "amazon_domain": amazon_domain,
    }
    result = get_json(BASE_URL, params=params)
    _cache.set(cache_key, result)
    return result
