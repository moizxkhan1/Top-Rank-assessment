from typing import Any, Dict, Optional

import requests

from .retry import retry

RETRY_STATUSES = {429, 500, 502, 503, 504}


class RetryableHTTPError(RuntimeError):
    pass


def _should_retry(exc: Exception) -> bool:
    if isinstance(exc, RetryableHTTPError):
        return True
    if isinstance(exc, requests.RequestException):
        status = getattr(exc.response, "status_code", None)
        if status in RETRY_STATUSES:
            return True
        if status is None:
            return True
    return False


def get_json(
    url: str,
    params: Optional[Dict[str, Any]] = None,
    headers: Optional[Dict[str, str]] = None,
    retries: int = 3,
) -> Dict[str, Any]:
    def _request() -> Dict[str, Any]:
        response = requests.get(url, params=params, headers=headers, timeout=20)
        if response.status_code in RETRY_STATUSES:
            raise RetryableHTTPError(f"Retryable status: {response.status_code}")
        response.raise_for_status()
        return response.json()

    try:
        return retry(_request, retries=retries, backoff_seconds=0.5, retry_on=_should_retry)
    except requests.RequestException as exc:
        raise RuntimeError(f"HTTP request failed: {exc}") from exc
