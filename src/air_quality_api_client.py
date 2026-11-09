"""AirQualityApiClient: fetches the current air quality from an external API.

Uses the free Open-Meteo air-quality API (no key needed).
Timeout 30 s, at most 2 retries (NFR6).
"""
import json
import time
import urllib.parse
import urllib.request

from src import config


class AirQualityApiError(Exception):
    pass


def fetch_air_quality(location=config.AIR_QUALITY_LOCATION, timeout=config.API_TIMEOUT_SECONDS,
                      max_retries=config.API_MAX_RETRIES):
    """Return {"pm10": .., "pm2_5": .., "no2": ..} in micrograms per cubic metre."""
    params = urllib.parse.urlencode({
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "current": "pm10,pm2_5,nitrogen_dioxide",
    })
    url = f"{config.AIR_QUALITY_API_URL}?{params}"
    last_error = None
    for attempt in range(1 + max_retries):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
            return parse_response(data)
        except (OSError, ValueError, KeyError) as error:  # network error, invalid JSON, missing field
            last_error = error
            if attempt < max_retries:
                time.sleep(1)
    raise AirQualityApiError(f"Air-quality API failed after {1 + max_retries} attempts: {last_error}")


def parse_response(data):
    """Extract and check the values from the API response."""
    current = data["current"]
    values = {"pm10": current["pm10"], "pm2_5": current["pm2_5"], "no2": current["nitrogen_dioxide"]}
    for name, value in values.items():
        if value is None or value < 0:
            raise ValueError(f"implausible air-quality value {name}={value}")
    return values
