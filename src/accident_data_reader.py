"""AccidentDataReader: reads the raw accident records (training only)."""
import pandas as pd

INDICATOR_COLUMNS = ["Damage", "Injured", "CloseCarCm", "CloseGuardrailCm", "SkidAngle"]


def read_accidents(path):
    """Return the raw accident records as a DataFrame (empty fields stay NaN)."""
    return pd.read_csv(path, sep=";", encoding="utf-8-sig")
