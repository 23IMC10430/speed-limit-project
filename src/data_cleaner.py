"""DataCleaner: repairs the raw data (exercise 5, errors 1-14; exercise 6).

Used in training AND production, so the model always gets the same kind of data
("re-use in inference").
"""
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

from src import config
from src.accident_data_reader import INDICATOR_COLUMNS

SPEED_LIMIT_TYPE = "speed limit"
REFERENCE_YEAR = 2001  # any non-leap year; the files contain no year


# --- Sensor types and sensors --------------------------------------------

def clean_sensor_types(raw_types):
    """Trim spaces in all text columns (errors 7, 8) and correct units (errors 9, 10)."""
    df = raw_types.copy()
    df.columns = [c.strip() for c in df.columns]
    for col in df.columns:
        df[col] = df[col].astype(str).str.strip()
    df["Unit"] = df["Unit"].replace(config.UNIT_CORRECTIONS)
    df["Min"] = pd.to_numeric(df["Min"])
    df["Max"] = pd.to_numeric(df["Max"])
    return df


def type_ranges(clean_types):
    """Return {type name: (min, max)} from the cleaned SensorTypes."""
    return {row.Type: (row.Min, row.Max) for row in clean_types.itertuples()}


def build_sensor_type_map(sensors, clean_types):
    """Return {sensor ID: type name}.

    - Codes are trimmed ("W " -> "W").
    - Code "T" is ambiguous (temperature and traffic): the T sensors are assigned
      by their values (decision A, config.SENSOR_TYPE_OVERRIDES).
    - Sensor 19 is missing in Sensors.csv; it is added via the overrides.
    """
    code_to_types = clean_types.groupby("SensorTypeCode")["Type"].apply(list).to_dict()
    type_map = {}
    for row in sensors.itertuples():
        code = str(row.SensorTypeCode).strip()
        candidates = code_to_types.get(code, [])
        if len(candidates) == 1:
            type_map[row.SensorID] = candidates[0]
    type_map.update(config.SENSOR_TYPE_OVERRIDES)
    return type_map


# --- Sensor readings -----------------------------------------------------

def clean_readings(readings, type_map, ranges):
    """Clean the sensor readings and return (cleaned DataFrame, report).

    Steps:
    1. attach the sensor type; sensor -1 is the current speed limit (error 4)
    2. drop readings of unknown sensors
    3. convert Fahrenheit to Celsius for configured sensors (change request 1)
    4. plausibility check: values outside min/max of the type become missing
    5. impute missing values (decision D): average of the other sensors of the same
       type in the same hour, otherwise the last valid value of the sensor (< 1 hour old)
    """
    df = readings.copy()
    report = {"rows_in": len(df)}

    df["Type"] = df["Sensor"].map(type_map)
    df.loc[df["Sensor"] == config.SPEED_LIMIT_SENSOR_ID, "Type"] = SPEED_LIMIT_TYPE
    unknown = df["Type"].isna()
    report["unknown_sensor_rows_dropped"] = int(unknown.sum())
    df = df[~unknown].copy()

    fahrenheit = df["Sensor"].isin(config.FAHRENHEIT_SENSOR_IDS)
    df.loc[fahrenheit, "Value"] = (df.loc[fahrenheit, "Value"] - 32) * 5 / 9

    implausible = pd.Series(False, index=df.index)
    for type_name, (low, high) in ranges.items():
        mask = (df["Type"] == type_name) & ((df["Value"] < low) | (df["Value"] > high))
        implausible |= mask
    report["implausible_values"] = int(implausible.sum())
    df.loc[implausible, "Value"] = np.nan

    report["missing_before_imputation"] = int(df["Value"].isna().sum())
    df = _impute(df)
    report["missing_after_imputation"] = int(df["Value"].isna().sum())
    report["rows_out"] = len(df)
    return df, report


def _impute(df):
    """Decision D: same-type average in the same hour, then last valid value (< 1 h)."""
    keys = ["Month", "Day", "Hour", "Type"]
    same_type_mean = df.groupby(keys)["Value"].transform("mean")
    df["Value"] = df["Value"].fillna(same_type_mean)

    df = df.sort_values(["Sensor", "Month", "Day", "Hour", "Minute", "Second"])
    previous_value = df.groupby("Sensor")["Value"].shift(1)
    previous_hour_ok = _hours_since_previous(df) <= 1
    fill = df["Value"].isna() & previous_hour_ok
    df.loc[fill, "Value"] = previous_value[fill]
    return df.sort_index()


def _hours_since_previous(df):
    """Hours between a reading and the previous reading of the same sensor."""
    hour_index = (df["Month"] * 31 + df["Day"]) * 24 + df["Hour"]
    return hour_index - hour_index.groupby(df["Sensor"]).shift(1)


def clean_current_values(values, feature_ranges):
    """Production: check the current sensor values of one hour.

    values: {feature name: value} (already averaged per type). Missing or implausible
    values (outside min/max) become None. If a whole type is missing, imputation is
    not possible -> the ProductionController uses the fallback (decision E).
    """
    cleaned = {}
    for feature, value in values.items():
        low, high = feature_ranges[feature]
        try:
            number = float(value)
        except (TypeError, ValueError):
            number = None
        cleaned[feature] = number if number is not None and low <= number <= high else None
    return cleaned


# --- Accidents -------------------------------------------------------------

def clean_accidents(accidents):
    """Clean the accident records and return (cleaned DataFrame, report).

    - delete rows without any information (error 3)
    - hour 24 = midnight -> hour 0 of the next day (error 13, decision B)
    """
    df = accidents.copy()
    report = {"rows_in": len(df)}
    empty = df[INDICATOR_COLUMNS].isna().all(axis=1)
    report["empty_rows_deleted"] = int(empty.sum())
    df = df[~empty].copy()

    hour_24 = df["Hour"] == 24
    report["hour_24_converted"] = int(hour_24.sum())
    for idx in df.index[hour_24]:
        next_day = datetime(REFERENCE_YEAR, int(df.at[idx, "Month"]), int(df.at[idx, "Day"])) + timedelta(days=1)
        df.at[idx, "Month"], df.at[idx, "Day"], df.at[idx, "Hour"] = next_day.month, next_day.day, 0
    report["rows_out"] = len(df)
    return df, report
