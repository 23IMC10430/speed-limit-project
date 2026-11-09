"""RetrainingAnalyzer: is it necessary to retrain the neural network? (exercise 15)

Compares the year after the training year (N+1) with the training year (N), using exactly
the same cleaning and feature pipeline as the training (re-use in inference):

1. Data quality:  cleaning report of both years (new kinds of errors?)
2. Data drift:    have the input features changed (mean, spread)?
3. Label drift:   has the number of near-accidents per hour changed?
4. Performance:   how well does the year-N model predict year N+1 (MSE vs. baseline)?
5. Experiment:    would a retrained model be better (N+1 only / N + N+1)?
6. Impact:        which speed limits would the year-N and the year-N+1 model choose
                  in the dark / black-ice hours of year N+1?
7. Monitoring triggers for the future (decision L).

The models trained here are only kept in memory; the production model is trained by
the TrainingController (python run.py --train).

Usage:  python -m src.retraining_analyzer
"""
import numpy as np
import pandas as pd
from sklearn.metrics import mean_squared_error

from src import config
from src.data_pipeline import build_labeled_table, load_schema
from src.feature_normalizer import normalize
from src.near_accident_model import NearAccidentModel
from src.weather_light_decider import decide

RAW_FEATURES = ["light", "water", "temperature", "traffic", "windStrength", "speedLimit"]
# Monitoring triggers (decision L): retrain when one of them is reached
DRIFT_THRESHOLD_STD = 0.5       # a feature mean shifts by more than 0.5 standard deviations of year N
LABEL_DRIFT_THRESHOLD = 0.10    # average near-accidents per hour changes by more than 10 %
PERFORMANCE_TOLERANCE = 0.10    # MSE on new data more than 10 % worse than the year-N test MSE


def drift_table(old, new, columns):
    rows = []
    for column in columns:
        old_std = old[column].std() or 1.0
        rows.append({"feature": column,
                     "mean_N": old[column].mean(), "mean_N+1": new[column].mean(),
                     "std_N": old[column].std(), "std_N+1": new[column].std(),
                     "shift_in_std": (new[column].mean() - old[column].mean()) / old_std})
    table = pd.DataFrame(rows)
    table["drift"] = table["shift_in_std"].abs() > DRIFT_THRESHOLD_STD
    return table


def train_in_memory(table, ranges):
    model = NearAccidentModel()
    model.train(normalize(table, ranges), table["nearAccidents"])
    return model


def limits_in_risk_hours(model, table, ranges):
    """Speed limit the WeatherLightDecider would choose in every dark / black-ice hour."""
    normalized = normalize(table, ranges)
    limits = []
    for index in table.index[(table["isDark"] == 1) | (table["blackIceRisk"] == 1)]:
        row = normalized.loc[[index], config.MODEL_FEATURES]
        limits.append(decide(row, 1, 0, model)["limit"])
    return pd.Series(limits).value_counts().reindex(config.ALLOWED_LIMITS, fill_value=0)


def analyze():
    _, _, ranges = load_schema()
    old, old_report = build_labeled_table(config.READINGS_FILE_YEAR_N, config.ACCIDENTS_FILE_YEAR_N)
    new, new_report = build_labeled_table(config.READINGS_FILE_YEAR_N1, config.ACCIDENTS_FILE_YEAR_N1)

    model_n = train_in_memory(old, ranges)
    labels = new["nearAccidents"]
    new_mse = float(mean_squared_error(labels, model_n.predict(normalize(new, ranges))))
    performance = {
        "year-N model: test MSE on year N": model_n.evaluation["test_mse"],
        "year-N model: MSE on year N+1": new_mse,
        "baseline on year N+1 (average of N)": float(mean_squared_error(labels, np.full(len(labels), old["nearAccidents"].mean()))),
        "year-N model: average prediction on N+1": float(model_n.predict(normalize(new, ranges)).mean()),
        "year N+1: average near-accidents": float(labels.mean()),
    }

    experiments = {}
    for name, table in [("N+1 only", new), ("N + N+1", pd.concat([old, new], ignore_index=True))]:
        evaluation = train_in_memory(table, ranges).evaluation
        experiments[name] = {"test_mse": evaluation["test_mse"], "baseline_mse": evaluation["baseline_test_mse"]}

    model_n1 = train_in_memory(new, ranges)
    impact = pd.DataFrame({"year-N model": limits_in_risk_hours(model_n, new, ranges),
                           "year-N+1 model": limits_in_risk_hours(model_n1, new, ranges)})

    drift = drift_table(old, new, RAW_FEATURES + ["isDark", "blackIceRisk"])
    label_change = (labels.mean() - old["nearAccidents"].mean()) / old["nearAccidents"].mean()
    triggers = {
        "input drift (> 0.5 std)": bool(drift["drift"].any()),
        "label drift (> 10 %)": bool(abs(label_change) > LABEL_DRIFT_THRESHOLD),
        "performance (> 10 % worse)": bool(new_mse > (1 + PERFORMANCE_TOLERANCE) * model_n.evaluation["test_mse"]),
    }

    identical_readings = (old[RAW_FEATURES].reset_index(drop=True)
                          .equals(new[RAW_FEATURES].reset_index(drop=True)))
    return {
        "reports": (old_report, new_report),
        "identical_readings": identical_readings,
        "drift": drift,
        "label_change": float(label_change),
        "label_correlation_per_hour": float(np.corrcoef(old["nearAccidents"], labels)[0, 1]),
        "feature_correlations": pd.DataFrame({
            "corr_N": old[RAW_FEATURES].corrwith(old["nearAccidents"]),
            "corr_N+1": new[RAW_FEATURES].corrwith(labels)}),
        "performance": performance,
        "experiments": experiments,
        "impact": impact,
        "triggers": triggers,
    }


def main():
    pd.set_option("display.width", 160)
    r = analyze()
    print("=== 1. Data quality (cleaning report) ===")
    for name, report in zip(("year N  ", "year N+1"), r["reports"]):
        print(f"  {name}: {report}")
    print(f"  sensor readings of N+1 identical to year N: {r['identical_readings']}")
    print("\n=== 2. Data drift (input features) ===")
    print(r["drift"].round(3).to_string(index=False))
    print("\n=== 3. Label drift (near-accidents per hour) ===")
    print(f"  change of the average: {r['label_change']:+.1%}")
    print(f"  correlation of the near-accidents per hour between N and N+1: {r['label_correlation_per_hour']:.3f}")
    print("  correlation of each feature with the near-accidents:")
    print(r["feature_correlations"].round(3).to_string())
    print("\n=== 4. Performance of the year-N model ===")
    for key, value in r["performance"].items():
        print(f"  {key}: {value:.3f}")
    print("\n=== 5. Experiment: retrained models (test MSE vs. baseline) ===")
    for name, values in r["experiments"].items():
        print(f"  {name}: {values['test_mse']:.3f} vs. {values['baseline_mse']:.3f}")
    print("\n=== 6. Impact: chosen limits in the dark / black-ice hours of N+1 ===")
    print(r["impact"].to_string())
    print("\n=== 7. Monitoring triggers reached? ===")
    for key, value in r["triggers"].items():
        print(f"  {key}: {'YES' if value else 'no'}")


if __name__ == "__main__":
    main()
