"""LLMResponseValidator: accepts only exactly one allowed number (decision 25, strict).

Leading/trailing spaces and line breaks are removed first; anything else is rejected,
because extra text means that something has changed (prompt, model or API).
"""
from src import config


def validate(raw_answer):
    """Return the allowed limit as int, or None if the answer is rejected."""
    if raw_answer is None:
        return None
    text = str(raw_answer).strip()
    if not text.isdigit():
        return None
    value = int(text)
    return value if value in config.ALLOWED_LIMITS else None
