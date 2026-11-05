"""
Comprehensive unit tests for Module 3 — ANN Priority Module.
Tests activations, Perceptron baseline, Multilayer Perceptron, numerical gradient checks,
evaluation metrics, model persistence, and advisory predictor safety invariants.
"""

from pathlib import Path
import numpy as np
import pytest

from app.core.exceptions import ANNPredictionError, ANNUnavailableError
from app.modules.ann.activations import step, tanh, tanh_derivative, softmax
from app.modules.ann.perceptron import Perceptron
from app.modules.ann.mlp import MLP
from app.modules.ann.dataset import (
    generate_synthetic_dataset,
    split_dataset,
    CLASS_NAMES,
    FEATURE_NAMES,
)
from app.modules.ann.evaluate import evaluate_model, compare_models
from app.modules.ann.model_store import save_models, load_models
from app.modules.ann.predictor import PriorityPredictor
from app.schemas.ann import ANNFeatureVector


def test_activations_step():
    """Verify step activation for scalar and array inputs."""
    assert step(0.5) == 1
    assert step(-0.5) == 0
    assert step(0.0) == 1

    arr = np.array([-2.0, 0.0, 1.5])
    expected = np.array([0, 1, 1])
    np.testing.assert_array_equal(step(arr), expected)


def test_activations_tanh_and_derivative():
    """Verify tanh bounds (-1, 1) and derivative d/dz tanh = 1 - tanh^2."""
    z = np.array([-10.0, 0.0, 10.0])
    a = tanh(z)
    assert np.all(a > -1.0) and np.all(a < 1.0)
    assert np.isclose(a[1], 0.0)

    d = tanh_derivative(a)
    expected_d = 1.0 - a ** 2
    np.testing.assert_allclose(d, expected_d)


def test_activations_softmax_numerical_stability():
    """Verify softmax sums to 1.0 along class dimension and handles extreme logits without overflow."""
    # Extreme logits that would overflow standard exp(z)
    extreme_z = np.array([[1000.0, 1001.0, 999.0], [-1000.0, -999.0, -998.0]])
    p = softmax(extreme_z)

    # Must sum to 1.0 per row
    row_sums = np.sum(p, axis=1)
    np.testing.assert_allclose(row_sums, [1.0, 1.0])
    assert not np.any(np.isnan(p))
    assert not np.any(np.isinf(p))


def test_perceptron_learns_linearly_separable_set():
    """Verify Perceptron baseline learns a linearly separable problem to 0 errors."""
    # Logical OR problem with dummy 7-feature padding
    X = np.zeros((4, 7))
    X[0, :2] = [0.0, 0.0]
    X[1, :2] = [1.0, 0.0]
    X[2, :2] = [0.0, 1.0]
    X[3, :2] = [1.0, 1.0]
    y = np.array([0, 1, 1, 1])

    perceptron = Perceptron(n_features=7, learning_rate=0.1, epochs=100, seed=42)
    history = perceptron.fit(X, y)

    # Must reach 0 misclassifications
    assert history["errors_per_epoch"][-1] == 0
    preds = perceptron.predict(X)
    np.testing.assert_array_equal(preds, y)


def test_mlp_forward_and_output_shape():
    """Verify MLP forward pass produces shape (N, 4) and row sums equal 1.0."""
    mlp = MLP(layer_sizes=(7, 4, 3, 4), seed=42)
    X = np.random.uniform(0.0, 1.0, size=(10, 7))
    A1, A2, P, Z3 = mlp.forward(X)

    assert A1.shape == (10, 4)
    assert A2.shape == (10, 3)
    assert P.shape == (10, 4)
    np.testing.assert_allclose(np.sum(P, axis=1), np.ones(10), atol=1e-6)


def test_mlp_numerical_gradient_check():
    """
    Verify analytical backprop gradients match finite-difference numerical gradients
    within strict tolerance <= 1e-5 (design.md §6.3.3, implementation.md §4.4, ANN-009).
    """
    mlp = MLP(layer_sizes=(7, 4, 3, 4), seed=42)
    # Tiny batch of 3 samples
    rng = np.random.RandomState(42)
    X_batch = rng.uniform(0.1, 0.9, size=(3, 7))
    y_batch = np.array([0, 2, 3], dtype=np.int64)

    # Compute analytical gradients via backprop
    dW_list, db_list = mlp.compute_gradients(X_batch, y_batch)

    epsilon = 1e-6
    # Check gradients for weights in Layer 2 (4x3)
    W2 = mlp.weights[1]
    dW2_analytic = dW_list[1]
    dW2_numeric = np.zeros_like(W2)

    for i in range(W2.shape[0]):
        for j in range(W2.shape[1]):
            # Perturb +epsilon
            W2[i, j] += epsilon
            _, _, P_plus, _ = mlp.forward(X_batch)
            loss_plus = mlp.compute_loss(P_plus, y_batch)

            # Perturb -epsilon
            W2[i, j] -= 2 * epsilon
            _, _, P_minus, _ = mlp.forward(X_batch)
            loss_minus = mlp.compute_loss(P_minus, y_batch)

            # Restore original weight
            W2[i, j] += epsilon

            # Central finite difference
            dW2_numeric[i, j] = (loss_plus - loss_minus) / (2 * epsilon)

    # Relative difference norm
    diff = np.linalg.norm(dW2_analytic - dW2_numeric) / (
        np.linalg.norm(dW2_analytic) + np.linalg.norm(dW2_numeric) + 1e-12
    )
    assert diff < 1e-5, f"Gradient check failed with relative diff: {diff}"


def test_mlp_overfits_tiny_dataset():
    """Verify MLP mini-batch training decreases loss to near-zero on small dataset."""
    mlp = MLP(layer_sizes=(7, 4, 3, 4), learning_rate=0.2, epochs=300, batch_size=4, seed=42)
    X = np.array([
        [0.0, 0.0, 0.1, 0.1, 0.1, 0.9, 0.0],
        [0.5, 0.0, 0.5, 0.5, 0.3, 0.5, 0.5],
        [1.0, 1.0, 0.8, 0.8, 0.7, 0.2, 1.0],
        [1.0, 0.0, 1.0, 1.0, 0.9, 0.1, 1.0],
    ])
    y = np.array([0, 1, 2, 3], dtype=np.int64)

    history = mlp.fit(X, y)
    initial_loss = history["train_loss"][0]
    final_loss = history["train_loss"][-1]

    assert final_loss < initial_loss
    assert final_loss < 0.2
    assert history["train_acc"][-1] == 1.0


def test_model_persistence_and_evaluation(tmp_path: Path):
    """Verify saving and re-loading models preserves exact predictions."""
    mlp = MLP(layer_sizes=(7, 4, 3, 4), seed=42)
    perceptron = Perceptron(n_features=7, seed=42)
    meta = {"model": "test", "seed": 42}
    metrics = {"accuracy": 0.85}

    save_models(tmp_path, mlp, perceptron, meta, metrics)
    loaded_mlp, loaded_perceptron, loaded_meta, loaded_metrics = load_models(tmp_path)

    test_x = np.random.uniform(0.0, 1.0, size=(5, 7))
    np.testing.assert_allclose(mlp.predict_proba(test_x), loaded_mlp.predict_proba(test_x))
    np.testing.assert_array_equal(perceptron.predict(test_x), loaded_perceptron.predict(test_x))
    assert loaded_meta["seed"] == 42


def test_priority_predictor_validation_and_safety_invariants(tmp_path: Path):
    """
    Verify PriorityPredictor enforces input validation and guarantees
    advisory_only=True with NO permission/approval fields (FR-ANN-3).
    """
    # Save dummy weights in tmp_path
    mlp = MLP(layer_sizes=(7, 4, 3, 4), seed=42)
    perceptron = Perceptron(n_features=7, seed=42)
    save_models(tmp_path, mlp, perceptron, {"seed": 42}, {"acc": 0.9})

    predictor = PriorityPredictor(tmp_path)

    # Valid feature vector
    valid_features = ANNFeatureVector(features=[0.0, 0.0, 0.8, 0.9, 0.7, 0.2, 1.0])
    prediction = predictor.predict_priority(valid_features)

    # Invariants
    assert prediction.advisory_only is True
    assert prediction.model == "mlp-7-4-3-4"
    assert prediction.priority.value in CLASS_NAMES
    assert len(prediction.probabilities) == 4
    assert np.isclose(sum(prediction.probabilities.values()), 1.0, atol=1e-3)
    assert prediction.perceptron_urgent_flag in (0, 1)

    # SAFETY INVARIANT CHECK: Predictor output MUST NOT contain permission fields
    assert not hasattr(prediction, "allowed"), "ANN output must never have 'allowed' field"
    assert not hasattr(prediction, "approved"), "ANN output must never have 'approved' field"
    assert not hasattr(prediction, "permit"), "ANN output must never have 'permit' field"

    # Reject vector with wrong length (6 features instead of 7)
    with pytest.raises(ANNPredictionError):
        predictor.predict_priority([0.1, 0.2, 0.3, 0.4, 0.5, 0.6])

    # Reject vector with values out of [0.0, 1.0]
    with pytest.raises(ANNPredictionError):
        predictor.predict_priority([1.5, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7])

    # Reject vector with NaN
    with pytest.raises(ANNPredictionError):
        predictor.predict_priority([float("nan"), 0.2, 0.3, 0.4, 0.5, 0.6, 0.7])


def test_priority_predictor_missing_artifacts():
    """Verify ANNUnavailableError is raised if model directory does not exist."""
    with pytest.raises(ANNUnavailableError):
        PriorityPredictor("non_existent_model_dir_xyz_999")

