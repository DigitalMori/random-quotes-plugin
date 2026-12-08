"""Settings of the Random Quotes plugin (parsing only, no I/O)."""

from typing import Any, Mapping

REFRESH_KEY = "quotes_auto_refresh_seconds"
DEFAULT_REFRESH_SECONDS = 30
MIN_REFRESH_SECONDS, MAX_REFRESH_SECONDS = 5, 86_400


def refresh_seconds(extra: Mapping[str, Any]) -> int:
    """Seconds between two quotes in the widget; 0 turns the rotation off."""
    value = (extra or {}).get(REFRESH_KEY)
    try:
        seconds = int(float(value))
    except (TypeError, ValueError, OverflowError):
        return DEFAULT_REFRESH_SECONDS
    if seconds <= 0:
        return 0
    return min(max(seconds, MIN_REFRESH_SECONDS), MAX_REFRESH_SECONDS)
