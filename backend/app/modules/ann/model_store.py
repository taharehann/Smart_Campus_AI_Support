"""
Persistence layer for ANN models and training metadata.
Handles atomic saving and loading of model parameters, metadata, and evaluation metrics (design.md §6.3.5).
"""

from pathlib import Path
import json
from typing import Tuple, Dict, Any

from app.core.exceptions import ANNUnavailableError
from app.modules.ann.perceptron import Perceptron
from app.modules.ann.mlp import MLP


def save_models(
    model_dir: Path | str,
    mlp: MLP,
    perceptron: Perceptron,
    metadata: Dict[str, Any],
    metrics: Dict[str, Any],
) -> None:
    """
    Purpose : Save trained MLP and Perceptron weights, metadata, and evaluation metrics to disk.
    Inputs  : model_dir (Path | str): Output directory path;
              mlp (MLP): Trained Multilayer Perceptron;
              perceptron (Perceptron): Trained Perceptron baseline;
              metadata (dict): Model training metadata (architecture, seed, timestamps);
              metrics (dict): Comprehensive evaluation metrics dictionary.
    Returns : None.
    Raises  : IOError if write fails.
    """
    out_dir = Path(model_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Save MLP weights
    mlp_path = out_dir / "weights_mlp.npz"
    mlp.save(mlp_path)

    # 2. Save Perceptron weights
    perceptron_path = out_dir / "weights_perceptron.npz"
    perceptron.save(perceptron_path)

    # 3. Save metadata JSON
    meta_path = out_dir / "metadata.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    # 4. Save metrics JSON
    metrics_path = out_dir / "metrics.json"
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)


def load_models(
    model_dir: Path | str,
) -> Tuple[MLP, Perceptron, Dict[str, Any], Dict[str, Any]]:
    """
    Purpose : Load trained MLP, Perceptron, metadata, and metrics from disk.
    Inputs  : model_dir (Path | str): Directory containing model artifacts.
    Returns : tuple: (MLP, Perceptron, metadata_dict, metrics_dict).
    Raises  : ANNUnavailableError if any required model artifact is missing.
    """
    target_dir = Path(model_dir)

    mlp_path = target_dir / "weights_mlp.npz"
    perceptron_path = target_dir / "weights_perceptron.npz"
    meta_path = target_dir / "metadata.json"
    metrics_path = target_dir / "metrics.json"

    for artifact in [mlp_path, perceptron_path, meta_path, metrics_path]:
        if not artifact.exists():
            raise ANNUnavailableError(
                f"Required ANN model artifact '{artifact.name}' not found in '{target_dir}'. "
                f"Please run 'python -m app.modules.ann.train' to generate weights."
            )

    mlp = MLP.load(mlp_path)
    perceptron = Perceptron.load(perceptron_path)

    with open(meta_path, "r", encoding="utf-8") as f:
        metadata = json.load(f)

    with open(metrics_path, "r", encoding="utf-8") as f:
        metrics = json.load(f)

    return mlp, perceptron, metadata, metrics

