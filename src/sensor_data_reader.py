"""SensorDataReader: reads the raw sensor readings and the sensor and type lists.

It only reads files; all corrections are the DataCleaner's job (SRP).
"""
import pandas as pd

READING_COLUMNS = ["Month", "Day", "Hour", "Minute", "Second", "Sensor", "Value"]


def read_sensor_types(path):
    """Return SensorTypes as a DataFrame (raw, not cleaned)."""
    return pd.read_csv(path, sep=";", encoding="utf-8-sig", dtype=str)


def read_sensors(path):
    """Return the list of sensors (SensorID, SensorTypeCode) as a DataFrame."""
    df = pd.read_csv(path, sep=";", encoding="utf-8-sig", dtype={"SensorTypeCode": str})
    df["SensorID"] = df["SensorID"].astype(int)
    return df


def read_sensor_readings(path):
    """Return the sensor readings as a DataFrame.

    Handles two formats found in the data:
    - with a header row (year N)
    - without a header row (year N+1)
    Decimal values use a comma ("70,00").
    """
    with open(path, encoding="utf-8-sig") as f:
        first_line = f.readline()
    has_header = first_line.strip().startswith("Month")
    df = pd.read_csv(
        path,
        sep=";",
        decimal=",",
        encoding="utf-8-sig",
        header=0 if has_header else None,
        names=None if has_header else READING_COLUMNS,
    )
    df["Value"] = pd.to_numeric(df["Value"], errors="coerce")  # invalid values become NaN
    return df
