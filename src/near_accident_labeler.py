"""NearAccidentLabeler: counts the near-accidents per hour (the label, training only).

Oracle: the labels come from the accident recording system ("non-AI software
systems"), so no manual labeling is needed.
"""
from src.feature_builder import TIME_COLUMNS


def label_hours(hourly_rows, clean_accidents):
    """Add the column nearAccidents (count per hour, 0 if none) to the hourly rows."""
    counts = clean_accidents.groupby(TIME_COLUMNS).size().rename("nearAccidents").reset_index()
    labeled = hourly_rows.merge(counts, on=TIME_COLUMNS, how="left")
    labeled["nearAccidents"] = labeled["nearAccidents"].fillna(0).astype(int)
    return labeled
