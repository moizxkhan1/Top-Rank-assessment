from urllib.parse import urlparse


def normalize_domain(value: str) -> str:
    if not value or not value.strip():
        raise ValueError("Domain is required")
    candidate = value.strip().lower()
    if "://" not in candidate:
        candidate = f"http://{candidate}"
    parsed = urlparse(candidate)
    host = parsed.netloc or parsed.path
    host = host.split("/")[0]
    host = host.lstrip("www.")
    if not host or "." not in host:
        raise ValueError("Invalid domain")
    return host


def brand_from_domain(value: str) -> str:
    host = normalize_domain(value)
    parts = host.split(".")
    if len(parts) >= 2:
        return parts[-2]
    return parts[0]
