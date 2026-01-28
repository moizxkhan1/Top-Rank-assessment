from typing import Any, Dict, List, Optional

from ..clients.rapidapi_client import search_products as rapid_search
from ..clients.serpapi_client import search_products as serp_search
from ..models import ExtractionResult, Product
from ..utils.domain import brand_from_domain, normalize_domain


def _safe_int(value: Any) -> Optional[int]:
    try:
        if value is None:
            return None
        return int(str(value).replace(",", "").strip())
    except (ValueError, TypeError):
        return None


def _confidence_from_count(count: int) -> str:
    if count >= 5:
        return "high"
    if count >= 2:
        return "medium"
    return "low"


def _normalize_serp_products(data: Dict[str, Any]) -> List[Product]:
    products = []
    for item in data.get("organic_results", [])[:5]:
        products.append(
            Product(
                title=item.get("title"),
                asin=item.get("asin"),
                price=item.get("price"),
                rating=_safe_float(item.get("rating")),
                reviews=_safe_int(item.get("reviews")),
                link=item.get("link"),
                position=_safe_int(item.get("position")),
            )
        )
    return products


def _normalize_rapid_products(data: Dict[str, Any]) -> List[Product]:
    items = data.get("data", {}).get("products", [])
    products = []
    for item in items[:5]:
        products.append(
            Product(
                title=item.get("product_title"),
                asin=item.get("asin"),
                price=item.get("product_price"),
                rating=_safe_float(item.get("product_rating")),
                reviews=_safe_int(item.get("product_num_ratings")),
                link=item.get("product_url"),
                position=_safe_int(item.get("rank")),
            )
        )
    return products


def _safe_float(value: Any) -> Optional[float]:
    try:
        if value is None:
            return None
        return float(str(value).strip())
    except (ValueError, TypeError):
        return None


def extract_brand_data(domain: str) -> ExtractionResult:
    normalized_domain = normalize_domain(domain)
    brand = brand_from_domain(normalized_domain)
    query = brand

    source = "serpapi"
    data: Dict[str, Any] = {}
    products: List[Product] = []

    try:
        data = serp_search(query)
        if data.get("search_metadata", {}).get("status") == "Error":
            raise RuntimeError(data.get("error", "SerpAPI error"))
        products = _normalize_serp_products(data)
        if not products:
            raise ValueError("No SerpAPI results")
    except Exception:
        source = "rapidapi"
        data = rapid_search(query)
        status = data.get("status")
        if status and status != "OK":
            raise RuntimeError(f"RapidAPI error: {status}")
        products = _normalize_rapid_products(data)

    # Handle no Amazon presence gracefully instead of raising
    if not products:
        return ExtractionResult(
            brand_domain=normalized_domain,
            brand_name=brand,
            amazon_presence=False,
            confidence="none",
            primary_category=None,
            estimated_product_count=0,
            top_products=[],
            source=source,
        )

    total_results = _safe_int(data.get("search_information", {}).get("total_results"))
    if total_results is None:
        total_results = _safe_int(data.get("data", {}).get("total_products"))
    if total_results is None:
        total_results = len(products)

    primary_category = data.get("search_information", {}).get("store")
    if not primary_category:
        primary_category = data.get("data", {}).get("category") or "unknown"

    return ExtractionResult(
        brand_domain=normalized_domain,
        brand_name=brand,
        amazon_presence=len(products) > 0,
        confidence=_confidence_from_count(len(products)),
        primary_category=primary_category,
        estimated_product_count=total_results,
        top_products=products,
        source=source,
    )
