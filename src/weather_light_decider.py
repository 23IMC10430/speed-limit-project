"""WeatherLightDecider: decides the weather/light speed limit (REQ1, REQ3, decision K).

- not dark and no black-ice risk -> 80 km/h, the model is not asked (REQ3)
- otherwise: ask the model for each allowed limit from 80 down and choose the highest
  limit with a prediction <= 1 near-accident per hour (REQ1)
- no safe limit at all -> 30 km/h + operator warning (decision K)
"""
from src import config


def decide(normalized_row, is_dark, black_ice_risk, model, speed_limit_range=config.SPEED_LIMIT_RANGE):
    """Return a dict with the proposed limit, the predictions and a reason.

    normalized_row: one-row DataFrame with the normalized model features.
    model: any object with predict(features) -> list of numbers (real model or stub).
    """
    if not is_dark and not black_ice_risk:
        return {"limit": config.DEFAULT_LIMIT, "predictions": {}, "warning": None,
                "reason": "not dark and no black-ice risk (REQ3)"}

    low, high = speed_limit_range
    predictions = {}
    for limit in config.ALLOWED_LIMITS:  # from 80 down
        row = normalized_row.copy()
        row["speedLimit"] = (limit - low) / (high - low)
        predictions[limit] = float(model.predict(row)[0])
        if predictions[limit] <= config.MAX_NEAR_ACCIDENTS_PER_HOUR:
            return {"limit": limit, "predictions": predictions, "warning": None,
                    "reason": f"highest limit with <= {config.MAX_NEAR_ACCIDENTS_PER_HOUR:g} near-accident/h (REQ1)"}

    lowest = config.ALLOWED_LIMITS[-1]
    return {"limit": lowest, "predictions": predictions,
            "warning": "No safe limit: even at the lowest limit more than 1 near-accident/h is predicted.",
            "reason": "no safe limit -> lowest allowed limit (decision K)"}
