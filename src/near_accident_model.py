"""NearAccidentModel: neural network that predicts the number of near-accidents per hour.

Model architecture: a small multi-layer perceptron (MLPRegressor) with two hidden layers.
"""
from datetime import datetime

import joblib
import numpy as np
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPRegressor

from src import config


class NearAccidentModel:
    def __init__(self, network=None, version=None, evaluation=None):
        self.network = network
        self.version = version
        self.evaluation = evaluation or {}

    def train(self, features, labels, training_data=None):
        """Train on 75 % of the hours, evaluate on the unseen 25 % (test data)."""
        x_train, x_test, y_train, y_test = train_test_split(
            features[config.MODEL_FEATURES], labels,
            test_size=config.TEST_SIZE, random_state=config.RANDOM_SEED)
        self.network = MLPRegressor(hidden_layer_sizes=config.HIDDEN_LAYERS, max_iter=3000,
                                    early_stopping=True, random_state=config.RANDOM_SEED)
        self.network.fit(x_train, y_train)
        self.version = datetime.now().strftime("v%Y%m%d-%H%M")

        baseline = np.full(len(y_test), y_train.mean())  # always predict the training average
        self.evaluation = {
            "training_rows": len(x_train),
            "test_rows": len(x_test),
            "training_mse": float(mean_squared_error(y_train, self.predict(x_train))),
            "test_mse": float(mean_squared_error(y_test, self.predict(x_test))),
            "baseline_test_mse": float(mean_squared_error(y_test, baseline)),
            "average_near_accidents": float(labels.mean()),
            "training_data": training_data,
        }
        return self.evaluation

    def predict(self, features):
        """Return the predicted near-accidents per hour (never negative)."""
        raw = self.network.predict(features[config.MODEL_FEATURES])
        return np.clip(raw, 0, None)

    def save(self, path=config.MODEL_FILE):
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({"network": self.network, "version": self.version, "evaluation": self.evaluation}, path)

    @classmethod
    def load(cls, path=config.MODEL_FILE):
        stored = joblib.load(path)
        return cls(stored["network"], stored["version"], stored["evaluation"])
