"""FeatureBuilder: builds one row per hour (exercise 7).

Base features: hourly average per sensor type.
Derived features: isDark (SPEC1) and blackIceRisk (SPEC2), computed from the
unnormalized values.
"""
import pandas as pd

from src import config
from src.data_cleaner import SPEED_LIMIT_TYPE

TIME_COLUMNS = ["Month", "Day", "Hour"]


def is_dark(light_lux):
    """SPEC1: dark when the illuminance is below 500 millilux (= 0.5 lux)."""
    return int(light_lux < config.DARK_BELOW_LUX)


def black_ice_risk(water_um, temperature_c):
    """SPEC2: more than 1000 micrometers water AND temperature below 0 degrees Celsius."""
    return int(water_um > config.BLACK_ICE_WATER_ABOVE_UM and temperature_c < config.BLACK_ICE_TEMP_BELOW_C)


def build_hourly_rows(clean_readings):
    """Return one row per hour with the base and derived features."""
    df = clean_readings.copy()
    df["Feature"] = df["Type"].map(config.SENSOR_FEATURES)
    df.loc[df["Type"] == SPEED_LIMIT_TYPE, "Feature"] = "speedLimit"
    df = df[df["Feature"].notna()]  # unused types (noise, humidity, wind direction) are dropped

    rows = df.pivot_table(index=TIME_COLUMNS, columns="Feature", values="Value", aggfunc="mean").reset_index()
    rows.columns.name = None
    rows["isDark"] = rows["light"].apply(is_dark)
    rows["blackIceRisk"] = [black_ice_risk(w, t) for w, t in zip(rows["water"], rows["temperature"])]
    return rows


def build_row_from_values(light, water, temperature, traffic, wind_strength, speed_limit=config.DEFAULT_LIMIT):
    """Build a single feature row from current sensor values (production / GUI input)."""
    return pd.DataFrame([{
        "light": light, "water": water, "temperature": temperature,
        "traffic": traffic, "windStrength": wind_strength, "speedLimit": speed_limit,
        "isDark": is_dark(light), "blackIceRisk": black_ice_risk(water, temperature),
    }])
