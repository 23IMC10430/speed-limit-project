"""Start the SpeedLimit application.

Usage:
    python run.py            train the model if needed, then open the operator dashboard
    python run.py --train    retrain the model, then open the dashboard
    python -m src.retraining_analyzer   compare year N and N+1 (exercise 15)
    python run.py --no-gui   only train/evaluate (no window)

The LLM runs locally via Ollama (free). See README, section 6.
"""
import argparse
import os

from src import config
from src.near_accident_model import NearAccidentModel
from src.training_controller import run_training


def _load_current_model():
    """Return the saved model, or None if there is none or it was trained on other data
    (e.g. the year-N model after decision L switched the training data to year N+1)."""
    if not config.MODEL_FILE.exists():
        return None
    model = NearAccidentModel.load()
    if model.evaluation.get("training_data") != config.TRAINING_READINGS_FILE.stem:
        print("The saved model was trained on other data - retraining.")
        return None
    return model


def main():
    parser = argparse.ArgumentParser(description="SpeedLimit – adaptive highway speed limit")
    parser.add_argument("--train", action="store_true", help="retrain the neural network")
    parser.add_argument("--no-gui", action="store_true", help="do not open the operator dashboard")
    args = parser.parse_args()

    model = None if args.train else _load_current_model()
    if model is None:
        print(f"Training the neural network on {config.TRAINING_READINGS_FILE.name} (decision L) ...")
        model, _, _ = run_training()
    else:
        print(f"Loaded model {model.version}")

    if config.LLM_PROVIDER == "ollama":
        print(f"LLM: local model {config.OLLAMA_MODEL} via Ollama (the Ollama app must be running).")
    elif not os.environ.get(config.LLM_API_KEY_ENV):
        print(f"Note: {config.LLM_API_KEY_ENV} is not set – the air-quality part will use the fallback.")

    if not args.no_gui:
        from src.operator_dashboard import start
        start(model)


if __name__ == "__main__":
    main()
