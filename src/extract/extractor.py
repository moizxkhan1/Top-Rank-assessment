from typing import Any, Dict, List, Optional

from ..clients.rapidapi_client import search_products as rapid_search
from ..clients.serpapi_client import get_product as serp_get_product
from ..clients.serpapi_client import search_products as serp_search
from ..models import ExtractionResult, Product
from ..utils.domain import brand_from_domain, normalize_domain

# Number of products to verify via product details API
BRAND_VERIFY_COUNT = 3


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


def _clean_brand_string(raw_brand: str) -> str:
    """Clean up brand string from API response."""
    if not raw_brand:
        return ""
    # Remove common prefixes/suffixes
    cleaned = raw_brand.lower()
    cleaned = cleaned.replace("visit the", "").replace("store", "")
    cleaned = cleaned.replace("brand:", "").strip()
    return cleaned


def _brand_matches(brand: str, product_brand: str) -> bool:
    """Check if the product brand matches the search brand."""
    if not product_brand:
        return False

    brand_lower = brand.lower()
    product_brand_clean = _clean_brand_string(product_brand)
    brand_no_spaces = brand_lower.replace(" ", "")
    product_no_spaces = product_brand_clean.replace(" ", "")

    return (
        brand_lower in product_brand_clean
        or product_brand_clean in brand_lower
        or brand_no_spaces in product_no_spaces
        or product_no_spaces in brand_no_spaces
    )


def _get_verified_asins(products: List[Product], brand: str) -> set:
    """Verify brand ownership for top N products, return set of verified ASINs."""
    verified_asins = set()

    for product in products[:BRAND_VERIFY_COUNT]:
        if not product.asin:
            continue

        try:
            details = serp_get_product(product.asin)

            # Try product_results.brand first (SerpAPI structure)
            product_results = details.get("product_results", {})
            product_brand = product_results.get("brand", "")

            # Fallback to product_details.manufacturer
            if not product_brand:
                product_details = details.get("product_details", {})
                product_brand = product_details.get("manufacturer", "")

            if _brand_matches(brand, product_brand):
                verified_asins.add(product.asin)
        except Exception:
            # If product details fetch fails, fall back to title matching
            if product.title and brand.lower() in product.title.lower():
                verified_asins.add(product.asin)

    return verified_asins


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

    # Verify brand ownership via product details API (top 3 products)
    verified_asins = _get_verified_asins(products, brand)

    # Mark products as verified and keep all 5
    for product in products:
        product.verified = product.asin in verified_asins

    # Determine Amazon presence based on verified count
    verified_count = len(verified_asins)
    has_presence = verified_count > 0

    # Handle no Amazon presence
    if not has_presence:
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

    primary_category = data.get("search_information", {}).get("store")
    if not primary_category:
        primary_category = data.get("data", {}).get("category") or "unknown"

    return ExtractionResult(
        brand_domain=normalized_domain,
        brand_name=brand,
        amazon_presence=True,
        confidence=_confidence_from_count(verified_count),
        primary_category=primary_category,
        estimated_product_count=verified_count,
        top_products=products,  # Return all products, verified flag indicates ownership
        source=source,
    )
