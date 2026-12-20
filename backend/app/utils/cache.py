import copy
import time
from typing import Any

# Maps cache_key -> (expires_at, value)
_CACHE: dict[str, tuple[float, Any]] = {}

DEFAULT_TTL_SECONDS = 3600  # 1 hour


def get_cached(key: str) -> Any | None:
    """Return a copy of the cached value if it exists and hasn't expired."""
    entry = _CACHE.get(key)
    if entry is None:
        return None

    expires_at, value = entry
    if time.monotonic() >= expires_at:
        _CACHE.pop(key, None)
        return None

    return copy.deepcopy(value)


def set_cached(
    key: str,
    value: Any,
    ttl_seconds: int = DEFAULT_TTL_SECONDS,
) -> None:
    """Store a copy of value in memory for ttl_seconds."""
    expires_at = time.monotonic() + ttl_seconds
    _CACHE[key] = (expires_at, copy.deepcopy(value))


def clear_cache() -> None:
    """Clear all cached entries (useful in tests or manual refreshes)."""
    _CACHE.clear()
