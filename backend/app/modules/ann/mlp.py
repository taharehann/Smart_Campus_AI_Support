"""
Multilayer Perceptron (MLP) multiclass priority classifier implemented from scratch in pure NumPy.
Architecture: 7 -> 4 -> 3 -> 4 with tanh hidden activations and softmax output (design.md §6.3.3).
"""

from pathlib import Path
from typing import Tuple, Dict, Any, Optional
import numpy as np

from app.modules.ann.activations import tanh, tanh_derivative, softmax


class MLP:
    """
    Pure NumPy Multilayer Perceptron with architecture 7 -> 4 -> 3 -> 4.
    Predicts priority class distribution over [Low, Normal, High, Urgent].
    """

    def __init__(
        self,
        layer_sizes: Tuple[int, ...] = (7, 4, 3, 4),
        learning_rate: float = 0.05,
        epochs: int = 500,
        batch_size: int = 32,
        seed: int = 42,
    ) -> None:
        """
        Purpose : Initialize MLP network architecture and Xavier/Glorot weights.
        Inputs  : layer_sizes (tuple): Neurons per layer (default 7, 4, 3, 4);
                  learning_rate (float): Step size for SGD updates;
                  epochs (int): Training iterations; batch_size (int): Mini-batch sample size;
                  seed (int): Random seed for reproducible initialization.
        Returns : None.
        Raises  : ValueError if layer_sizes has fewer than 2 layers.
        """
        if len(layer_sizes) < 2:
            raise ValueError("layer_sizes must define at least input and output layers")

        self.layer_sizes = layer_sizes
        self.learning_rate = learning_rate
        self.epochs = epochs
        self.batch_size = batch_size
        self.seed = seed

        rng = np.random.RandomState(seed)
        self.weights: list[np.ndarray] = []
        self.biases: list[np.ndarray] = []

        # Xavier / Glorot normal initialization for each layer transition
        for in_dim, out_dim in zip(layer_sizes[:-1], layer_sizes[1:]):
            std = np.sqrt(2.0 / (in_dim + out_dim))
            W = rng.normal(loc=0.0, scale=std, size=(in_dim, out_dim))
            b = np.zeros(out_dim, dtype=np.float64)
            self.weights.append(W)
            self.biases.append(b)

    def forward(
        self, X: np.ndarray
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Purpose : Execute forward propagation through the 3-layer network.
        Inputs  : X (ndarray): Input feature matrix of shape (n_samples, 7).
        Returns : tuple: (A1, A2, P, Z3) where A1/A2 are hidden activations, P is softmax probability.
        Raises  : ValueError if input features do not match expected input layer size.
        """
        if X.ndim == 1:
            X = X.reshape(1, -1)
        if X.shape[1] != self.layer_sizes[0]:
            raise ValueError(f"Expected {self.layer_sizes[0]} features, got {X.shape[1]}")

        # Layer 1: 7 -> 4 (tanh)
        Z1 = np.dot(X, self.weights[0]) + self.biases[0]
        A1 = tanh(Z1)

        # Layer 2: 4 -> 3 (tanh)
        Z2 = np.dot(A1, self.weights[1]) + self.biases[1]
        A2 = tanh(Z2)

        # Layer 3: 3 -> 4 (softmax)
        Z3 = np.dot(A2, self.weights[2]) + self.biases[2]
        P = softmax(Z3)

        return A1, A2, P, Z3

    def compute_loss(self, P: np.ndarray, y: np.ndarray) -> float:
        """
        Purpose : Compute multiclass cross-entropy loss with epsilon clipping.
        Inputs  : P (ndarray): Predicted probabilities of shape (n_samples, n_classes);
                  y (ndarray): Integer class indices of shape (n_samples,).
        Returns : float: Average cross-entropy loss across samples.
        Raises  : None.
        """
        n_samples = len(y)
        if n_samples == 0:
            return 0.0
        eps = 1e-15
        clipped_p = np.clip(P[np.arange(n_samples), y], eps, 1.0 - eps)
        return float(-np.mean(np.log(clipped_p)))

    def compute_gradients(
        self, X: np.ndarray, y: np.ndarray
    ) -> Tuple[list[np.ndarray], list[np.ndarray]]:
        """
        Purpose : Compute analytical gradients via backpropagation for numerical gradient checks.
        Inputs  : X (ndarray): Mini-batch features; y (ndarray): Target integer class indices.
        Returns : tuple: (dW_list, db_list) containing weight and bias gradient arrays for all layers.
        Raises  : None.
        """
        if X.ndim == 1:
            X = X.reshape(1, -1)
        n = len(X)
        A1, A2, P, _ = self.forward(X)

        # Output layer gradient dZ3 = (P - Y) / n
        dZ3 = P.copy()
        dZ3[np.arange(n), y] -= 1.0
        dZ3 /= n

        dW3 = np.dot(A2.T, dZ3)
        db3 = np.sum(dZ3, axis=0)

        # Hidden layer 2 gradient
        dA2 = np.dot(dZ3, self.weights[2].T)
        dZ2 = dA2 * tanh_derivative(A2)
        dW2 = np.dot(A1.T, dZ2)
        db2 = np.sum(dZ2, axis=0)

        # Hidden layer 1 gradient
        dA1 = np.dot(dZ2, self.weights[1].T)
        dZ1 = dA1 * tanh_derivative(A1)
        dW1 = np.dot(X.T, dZ1)
        db1 = np.sum(dZ1, axis=0)

        return [dW1, dW2, dW3], [db1, db2, db3]

    def fit(
        self,
        X: np.ndarray,
        y: np.ndarray,
        X_val: Optional[np.ndarray] = None,
        y_val: Optional[np.ndarray] = None,
    ) -> Dict[str, list[float]]:
        """
        Purpose : Train the MLP using mini-batch gradient descent and track loss and accuracy curves.
        Inputs  : X (ndarray): Training features; y (ndarray): Training class labels;
                  X_val (ndarray | None): Validation features; y_val (ndarray | None): Validation labels.
        Returns : dict: Training history with keys train_loss, val_loss, train_acc, val_acc.
        Raises  : ValueError if input data dimensions mismatch.
        """
        n_samples = len(X)
        rng = np.random.RandomState(self.seed)

        history: Dict[str, list[float]] = {
            "train_loss": [],
            "val_loss": [],
            "train_acc": [],
            "val_acc": [],
        }

        for epoch in range(self.epochs):
            indices = np.arange(n_samples)
            rng.shuffle(indices)

            # Mini-batch gradient descent
            for start_idx in range(0, n_samples, self.batch_size):
                batch_idx = indices[start_idx : start_idx + self.batch_size]
                X_batch = X[batch_idx]
                y_batch = y[batch_idx]

                dW_list, db_list = self.compute_gradients(X_batch, y_batch)

                # Update parameters
                for l in range(len(self.weights)):
                    self.weights[l] -= self.learning_rate * dW_list[l]
                    self.biases[l] -= self.learning_rate * db_list[l]

            # Compute epoch metrics
            _, _, P_train, _ = self.forward(X)
            t_loss = self.compute_loss(P_train, y)
            t_acc = float(np.mean(np.argmax(P_train, axis=1) == y))

            history["train_loss"].append(round(t_loss, 5))
            history["train_acc"].append(round(t_acc, 4))

            if X_val is not None and y_val is not None:
                _, _, P_val, _ = self.forward(X_val)
                v_loss = self.compute_loss(P_val, y_val)
                v_acc = float(np.mean(np.argmax(P_val, axis=1) == y_val))
                history["val_loss"].append(round(v_loss, 5))
                history["val_acc"].append(round(v_acc, 4))

        return history

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """
        Purpose : Compute class probability distribution for input feature vectors.
        Inputs  : X (ndarray): Input features matrix (n_samples, 7) or vector (7,).
        Returns : ndarray: Softmax probabilities of shape (n_samples, 4) or (4,).
        Raises  : ValueError if feature dimensions mismatch.
        """
        arr = np.asarray(X, dtype=np.float64)
        is_single = arr.ndim == 1
        _, _, P, _ = self.forward(arr)
        return P[0] if is_single else P

    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Purpose : Predict most likely class index (0..3) using argmax over predicted probabilities.
        Inputs  : X (ndarray): Input feature matrix or vector.
        Returns : ndarray: Predicted integer class index/indices.
        Raises  : ValueError if feature dimensions mismatch.
        """
        proba = self.predict_proba(X)
        if proba.ndim == 1:
            return np.array(np.argmax(proba), dtype=np.int64)
        return np.argmax(proba, axis=1).astype(np.int64)

    def save(self, path: Path | str) -> None:
        """
        Purpose : Save all MLP layer weight and bias matrices to an .npz file.
        Inputs  : path (Path | str): Output filepath.
        Returns : None.
        Raises  : IOError if write fails.
        """
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        param_dict = {}
        for idx, (W, b) in enumerate(zip(self.weights, self.biases)):
            param_dict[f"W_{idx}"] = W
            param_dict[f"b_{idx}"] = b
        np.savez(target, **param_dict)

    @classmethod
    def load(cls, path: Path | str, layer_sizes: Tuple[int, ...] = (7, 4, 3, 4)) -> "MLP":
        """
        Purpose : Instantiate an MLP and load stored weights and biases from an .npz file.
        Inputs  : path (Path | str): Input filepath; layer_sizes (tuple): Network architecture.
        Returns : MLP: Initialized model loaded with stored parameters.
        Raises  : FileNotFoundError if file does not exist.
        """
        data = np.load(str(path))
        model = cls(layer_sizes=layer_sizes)
        model.weights = []
        model.biases = []
        for idx in range(len(layer_sizes) - 1):
            model.weights.append(data[f"W_{idx}"])
            model.biases.append(data[f"b_{idx}"])
        return model

