import random
import time
from typing import Callable, TypeVar

T = TypeVar("T")


def retry(
    operation: Callable[[], T],
    retries: int = 3,
    backoff_seconds: float = 1.0,
    max_backoff_seconds: float = 8.0,
    retry_on: Callable[[Exception], bool] | None = None,
) -> T:
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            return operation()
        except Exception as exc:
            last_error = exc
            if retry_on and not retry_on(exc):
                raise
            if attempt >= retries:
                break
            sleep_for = min(max_backoff_seconds, backoff_seconds * (2 ** (attempt - 1)))
            jitter = sleep_for * 0.1 * random.random()
            time.sleep(sleep_for + jitter)
    if last_error:
        raise last_error
    raise RuntimeError("Retry failed without error context")
