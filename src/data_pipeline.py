"""Helper that chains the shared pipeline components in the order of the architecture:

SensorDataReader -> DataCleaner -> FeatureBuilder (-> FeatureNormalizer)

It is used by the TrainingController and for the retraining analysis, so that both
use exactly the same cleaning and feature engineering ("re-use in inference").
"""
from src import config
from src.accident_data_reader import read_accidents
from src.data_cleaner import (build_sensor_type_map, clean_accidents, clean_readings,
                              clean_sensor_types, type_ranges)
from src.feature_builder import build_hourly_rows
from src.feature_normalizer import feature_ranges
from src.near_accident_labeler import label_hours
from src.sensor_data_reader import read_sensor_readings, read_sensor_types, read_sensors


def load_schema():
    """Return (sensor type map, sensor type ranges, feature ranges)."""
    clean_types = clean_sensor_types(read_sensor_types(config.SENSOR_TYPES_FILE))
    sensors = read_sensors(config.SENSORS_FILE)
    ranges = type_ranges(clean_types)
    return build_sensor_type_map(sensors, clean_types), ranges, feature_ranges(ranges)


def build_labeled_table(readings_file, accidents_file):
    """Return (labeled hourly table, cleaning report) for one data set (year N or N+1)."""
    type_map, ranges, _ = load_schema()
    readings, readings_report = clean_readings(read_sensor_readings(readings_file), type_map, ranges)
    accidents, accidents_report = clean_accidents(read_accidents(accidents_file))
    table = label_hours(build_hourly_rows(readings), accidents)
    return table, {"readings": readings_report, "accidents": accidents_report}
