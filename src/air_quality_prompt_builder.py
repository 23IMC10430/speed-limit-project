"""AirQualityPromptBuilder: builds the fixed, versioned prompt (NFR5, NFR10).

Only air-quality values go into the prompt - never personal data.
"""
from src import config

SYSTEM_PROMPT = (
    "You advise a highway operator on speed limits because of air quality. "
    "The normal speed limit is 80 km/h. Lower speeds reduce emissions. "
    "Answer with exactly one speed limit from this list: "
    + ", ".join(str(limit) for limit in config.ALLOWED_LIMITS) + "."
)

USER_TEMPLATE = (
    "Current air quality near the highway:\n"
    "PM10: {pm10:.1f} ug/m3\n"
    "PM2.5: {pm2_5:.1f} ug/m3\n"
    "NO2: {no2:.1f} ug/m3\n"
    "For reference, EU limit values: PM10 50 ug/m3 (daily mean), NO2 200 ug/m3 (hourly mean).\n"
    "Which speed limit do you recommend because of the air quality?"
)


def build_prompt(air_quality):
    """Return (system prompt, user prompt, prompt version)."""
    for name in ("pm10", "pm2_5", "no2"):
        if air_quality.get(name) is None:
            raise ValueError(f"missing air-quality value: {name}")
    values = {name: float(air_quality[name]) for name in ("pm10", "pm2_5", "no2")}  # only these values
    return SYSTEM_PROMPT, USER_TEMPLATE.format(**values), config.PROMPT_VERSION
