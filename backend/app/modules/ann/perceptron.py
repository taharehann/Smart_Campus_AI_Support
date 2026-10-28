"""
Perceptron binary baseline classifier implemented in pure NumPy.
Learns binary urgency classification (Urgent=1, Non-Urgent=0) using the classic perceptron learning rule (design.md §6.3.3).
"""

from pathlib import Path
from typing import Dict, Any
import numpy as np

from app.modules.ann.activations import step


class Perceptron:
    """
    Pure NumPy single-layer binary Perceptron baseline.
    Predicts urgent priority flag (is_urgent: 0 or 1) based on a 7-element feature vector.
    """

    def __init__(
        self,
        n_features: int = 7,
        learning_rate: float = 0.1,
        epochs: int = 50,
        seed: int = 42,
    ) -> None:
        """
        Purpose : Initialize the binary Perceptron baseline with specified hyperparameters.
        Inputs  : n_features (int): Number of input features; learning_rate (float): Learning rate;
                  epochs (int): Maximum training iterations; seed (int): Random seed for reproducibility.
        Returns : None.
        Raises  : None.
        """
        self.n_features = n_features
        self.learning_rate = learning_rate
        self.epochs = epochs
        self.seed = seed

        rng = np.random.RandomState(seed)
        # Small random initialization for weights, zero for bias
        self.weights = rng.normal(loc=0.0, scale=0.01, size=n_features)
        self.bias = 0.0

    def fit(self, X: np.ndarray, y: np.ndarray) -> Dict[str, Any]:
        """
        Purpose : Train the Perceptron on binary labels using the classic error-correction learning rule.
        Inputs  : X (ndarray): Feature matrix of shape (n_samples, n_features);
                  y (ndarray): Binary target vector of shape (n_samples,) with values in {0, 1}.
        Returns : dict: Training history containing per-epoch misclassification counts.
        Raises  : ValueError if input dimensions do not match n_features or labels are not binary.
        """
        if X.ndim != 2 or X.shape[1] != self.n_features:
            raise ValueError(f"Expected X with shape (N, {self.n_features}), got {X.shape}")
        if y.ndim != 1 or len(y) != len(X):
            raise ValueError(f"Target y length {len(y)} must match samples {len(X)}")

        history = {"errors_per_epoch": []}
        rng = np.random.RandomState(self.seed)
        n_samples = len(X)

        for _ in range(self.epochs):
            errors = 0
            indices = np.arange(n_samples)
            rng.shuffle(indices)

            for i in indices:
                x_i = X[i]
                y_i = y[i]
                # Linear combination + step activation
                z = np.dot(x_i, self.weights) + self.bias
                y_hat = int(step(z))

                update = self.learning_rate * (y_i - y_hat)
                if update != 0.0:
                    self.weights += update * x_i
                    self.bias += update
                    errors += 1

            history["errors_per_epoch"].append(errors)
            # Early stopping if linearly separable dataset converged completely
            if errors == 0:
                break

        return history

    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Purpose : Predict binary classification (0 or 1) for the given input features.
        Inputs  : X (ndarray): Feature matrix of shape (n_samples, n_features) or vector (n_features,).
        Returns : ndarray: Binary predictions array with elements in {0, 1}.
        Raises  : ValueError if input feature dimension does not match n_features.
        """
        arr = np.asarray(X, dtype=np.float64)
        if arr.ndim == 1:
            if len(arr) != self.n_features:
                raise ValueError(f"Expected {self.n_features} features, got {len(arr)}")
            z = np.dot(arr, self.weights) + self.bias
            return np.array([int(step(z))], dtype=np.int64)

        if arr.ndim == 2:
            if arr.shape[1] != self.n_features:
                raise ValueError(f"Expected {self.n_features} features per row, got {arr.shape[1]}")
            z = np.dot(arr, self.weights) + self.bias
            return step(z).astype(np.int64)

        raise ValueError(f"Invalid input dimension {arr.ndim}")

    def save(self, path: Path | str) -> None:
        """
        Purpose : Save learned Perceptron weights and bias to a .npz file.
        Inputs  : path (Path | str): Output filepath.
        Returns : None.
        Raises  : IOError if write fails.
        """
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        np.savez(target, weights=self.weights, bias=np.array([self.bias]))

    @classmethod
    def load(cls, path: Path | str) -> "Perceptron":
        """
        Purpose : Load a trained Perceptron from saved weights and bias.
        Inputs  : path (Path | str): Input filepath.
        Returns : Perceptron: Loaded Perceptron instance.
        Raises  : FileNotFoundError if path does not exist.
        """
        data = np.load(str(path))
        weights = data["weights"]
        bias = float(data["bias"][0])
        model = cls(n_features=len(weights))
        model.weights = weights
        model.bias = bias
        return model

