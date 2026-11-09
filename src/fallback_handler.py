"""FallbackHandler: conservative fallback when no valid decision is possible (NFR2, decisions 16, 23).

60 km/h, but the limit is never raised automatically: if the current limit is already
lower, it stays.
"""
from src import config


def fallback_limit(current_limit):
    if current_limit is None:
        return config.FALLBACK_LIMIT
    return min(config.FALLBACK_LIMIT, current_limit)


def handle(reason, current_limit):
    """Return {"limit", "alert"} for the fallback situation."""
    limit = fallback_limit(current_limit)
    return {"limit": limit, "alert": f"FALLBACK {limit} km/h - {reason}. Operator, please check the system."}
