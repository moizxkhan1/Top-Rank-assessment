import time
from typing import Any, Dict, Optional

DEFAULT_TTL = 120  # 2 minutes


class TTLCache:
    """Simple in-memory cache with TTL."""

    def __init__(self, ttl: int = DEFAULT_TTL):
        self._ttl = ttl
        self._store: Dict[tuple, tuple[float, Any]] = {}

    def get(self, key: tuple) -> Optional[Any]:
        if key not in self._store:
            return None
        timestamp, value = self._store[key]
        if time.time() - timestamp > self._ttl:
            del self._store[key]
            return None
        return value

    def set(self, key: tuple, value: Any) -> None:
        self._store[key] = (time.time(), value)

    def clear(self) -> None:
        self._store.clear()
