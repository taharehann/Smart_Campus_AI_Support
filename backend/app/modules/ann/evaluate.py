"""
Evaluation and model comparison routines for ANN priority classifiers.
Computes accuracy, precision, recall, F1-scores, confusion matrices, and model comparisons (design.md §6.3.5).
"""

from typing import Dict, Any, List
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    confusion_matrix,
)

from app.modules.ann.dataset import CLASS_NAMES, CLASS_TO_IDX


def evaluate_model(
    model: Any,
    X: np.ndarray,
    y: np.ndarray,
    class_names: List[str] = CLASS_NAMES,
) -> Dict[str, Any]:
    """
    Purpose : Compute classification metrics for a trained multiclass model on a given dataset.
    Inputs  : model (MLP): Model instance exposing a predict(X) method;
              X (ndarray): Feature matrix of shape (n_samples, n_features);
              y (ndarray): Target class index array of shape (n_samples,);
              class_names (list[str]): Names of classes in index order.
    Returns : dict: Metrics dictionary containing accuracy, per-class P/R/F1/support, and confusion matrix.
    Raises  : ValueError if predictions and ground truth lengths mismatch.
    """
    y_pred = model.predict(X)

    acc = float(accuracy_score(y, y_pred))
    precision, recall, f1, support = precision_recall_fscore_support(
        y, y_pred, labels=list(range(len(class_names))), zero_division=0
    )

    per_class = {}
    for idx, name in enumerate(class_names):
        per_class[name] = {
            "precision": round(float(precision[idx]), 4),
            "recall": round(float(recall[idx]), 4),
            "f1_score": round(float(f1[idx]), 4),
            "support": int(support[idx]),
        }

    macro_p, macro_r, macro_f1, _ = precision_recall_fscore_support(
        y, y_pred, average="macro", zero_division=0
    )
    weighted_p, weighted_r, weighted_f1, _ = precision_recall_fscore_support(
        y, y_pred, average="weighted", zero_division=0
    )

    cm = confusion_matrix(y, y_pred, labels=list(range(len(class_names))))

    return {
        "accuracy": round(acc, 4),
        "macro_avg": {
            "precision": round(float(macro_p), 4),
            "recall": round(float(macro_r), 4),
            "f1_score": round(float(macro_f1), 4),
        },
        "weighted_avg": {
            "precision": round(float(weighted_p), 4),
            "recall": round(float(weighted_r), 4),
            "f1_score": round(float(weighted_f1), 4),
        },
        "per_class": per_class,
        "confusion_matrix": cm.tolist(),
        "class_labels": class_names,
    }


def compare_models(
    perceptron: Any,
    mlp: Any,
    X_test: np.ndarray,
    y_test_multi: np.ndarray,
    y_test_bin: np.ndarray,
) -> Dict[str, Any]:
    """
    Purpose : Compare binary Perceptron baseline against Multiclass MLP on test dataset.
    Inputs  : perceptron (Perceptron): Binary baseline model;
              mlp (MLP): Multiclass MLP model;
              X_test (ndarray): Test feature matrix;
              y_test_multi (ndarray): Multiclass ground truth indices;
              y_test_bin (ndarray): Binary urgent ground truth flags (1=Urgent, 0=Other).
    Returns : dict: Comparative performance metrics including Perceptron accuracy and MLP metrics.
    Raises  : None.
    """
    # 1. Evaluate Perceptron on binary classification
    perceptron_preds = perceptron.predict(X_test)
    if perceptron_preds.ndim > 1:
        perceptron_preds = perceptron_preds.flatten()
    p_acc = float(accuracy_score(y_test_bin, perceptron_preds))
    p_prec, p_rec, p_f1, _ = precision_recall_fscore_support(
        y_test_bin, perceptron_preds, average="binary", zero_division=0
    )

    # 2. Evaluate MLP on multiclass classification
    mlp_metrics = evaluate_model(mlp, X_test, y_test_multi, CLASS_NAMES)

    # 3. Evaluate MLP specifically on binary urgency (class index 3 vs others)
    mlp_preds = mlp.predict(X_test)
    mlp_bin_preds = (mlp_preds == CLASS_TO_IDX["Urgent"]).astype(int)
    mlp_bin_acc = float(accuracy_score(y_test_bin, mlp_bin_preds))
    mlp_bin_p, mlp_bin_r, mlp_bin_f1, _ = precision_recall_fscore_support(
        y_test_bin, mlp_bin_preds, average="binary", zero_division=0
    )

    return {
        "perceptron_baseline": {
            "task": "binary_urgency_classification",
            "accuracy": round(p_acc, 4),
            "precision": round(float(p_prec), 4),
            "recall": round(float(p_rec), 4),
            "f1_score": round(float(p_f1), 4),
        },
        "mlp_multiclass": {
            "task": "4_class_priority_prediction",
            "architecture": "7-4-3-4",
            "accuracy": mlp_metrics["accuracy"],
            "macro_f1": mlp_metrics["macro_avg"]["f1_score"],
            "weighted_f1": mlp_metrics["weighted_avg"]["f1_score"],
            "per_class": mlp_metrics["per_class"],
            "confusion_matrix": mlp_metrics["confusion_matrix"],
        },
        "urgent_detection_comparison": {
            "perceptron_f1": round(float(p_f1), 4),
            "mlp_f1": round(float(mlp_bin_f1), 4),
            "perceptron_accuracy": round(p_acc, 4),
            "mlp_binary_accuracy": round(mlp_bin_acc, 4),
        },
    }

