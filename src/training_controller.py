"""TrainingController: starts and coordinates a training run (training phase)."""
from src import config
from src.data_pipeline import build_labeled_table, load_schema
from src.feature_normalizer import normalize
from src.near_accident_model import NearAccidentModel


def run_training(readings_file=config.TRAINING_READINGS_FILE, accidents_file=config.TRAINING_ACCIDENTS_FILE,
                 model_file=config.MODEL_FILE, verbose=True):
    """Clean the data, build features and labels, train, evaluate and save the model."""
    table, cleaning_report = build_labeled_table(readings_file, accidents_file)

    config.PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    table.to_csv(config.PROCESSED_DIR / f"training_table_{readings_file.stem}.csv", index=False)

    _, _, ranges = load_schema()
    features = normalize(table, ranges)
    model = NearAccidentModel()
    evaluation = model.train(features, table["nearAccidents"], training_data=readings_file.stem)
    model.save(model_file)

    if verbose:
        print_report(cleaning_report, evaluation, model.version)
    return model, cleaning_report, evaluation


def print_report(cleaning_report, evaluation, version):
    print("=== Data cleaning ===")
    for part, values in cleaning_report.items():
        print(f"  {part}: {values}")
    print(f"=== Training (model {version}) ===")
    print(f"  training rows: {evaluation['training_rows']}, test rows: {evaluation['test_rows']}")
    print(f"  average near-accidents per hour: {evaluation['average_near_accidents']:.2f}")
    print(f"  training MSE: {evaluation['training_mse']:.3f}")
    print(f"  test MSE:     {evaluation['test_mse']:.3f}")
    print(f"  baseline MSE: {evaluation['baseline_test_mse']:.3f}  (always predicting the average)")
    if evaluation["test_mse"] >= evaluation["baseline_test_mse"]:
        print("  WARNING: the model is not better than the baseline - the data contain little learnable signal.")
