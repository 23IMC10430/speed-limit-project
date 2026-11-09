"""OutputGuardrail: only allowed limits reach the sign (NFR1, decision 20).

"You can't hand the output of inference directly to the user."
"""
from src import config


def is_allowed(value):
    """True only for exactly one of the allowed limits (80, 70, 60, 50, 40, 30)."""
    if isinstance(value, bool) or not isinstance(value, int):
        return False
    return value in config.ALLOWED_LIMITS


def publish(value, sign_display):
    """Check the value and pass it to the sign. Return True if shown, False if rejected."""
    if not is_allowed(value):
        return False
    sign_display.show(value)
    return True
