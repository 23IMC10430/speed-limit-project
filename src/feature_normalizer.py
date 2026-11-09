"""FeatureNormalizer: scales the features into 0-1 (min-max scaling, exercise 6).

The ranges come from the data schema (SensorTypes.csv), the speed limit is divided by 80.
"""
from src import config


def feature_ranges(sensor_type_ranges):
    """Return {feature name: (min, max)} from the cleaned SensorTypes ranges."""
    ranges = {feature: sensor_type_ranges[type_name] for type_name, feature in config.SENSOR_FEATURES.items()}
    ranges["speedLimit"] = config.SPEED_LIMIT_RANGE
    return ranges


def normalize(rows, ranges):
    """Return a copy of rows with all range features scaled to 0-1.

    isDark and blackIceRisk are already 0/1 and stay unchanged.
    """
    df = rows.copy()
    for feature, (low, high) in ranges.items():
        df[feature] = (df[feature] - low) / (high - low)
    return df
