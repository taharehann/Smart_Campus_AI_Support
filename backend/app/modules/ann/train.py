"""
Training script and CLI for Perceptron baseline and Multilayer Perceptron priority classifier.
Produces dataset.csv, weights_mlp.npz, weights_perceptron.npz, metadata.json, and metrics.json (design.md §6.3.5).
"""

from pathlib import Path
from datetime import datetime, timezone
import argparse
import sys

# Ensure backend root is on sys.path if run directly as a script
_backend_dir = Path(__file__).resolve().parent.parent.parent.parent
if str(_backend_dir) not in sys.path:
    sys.path.insert(0, str(_backend_dir))

from app.modules.ann.dataset import (
    generate_synthetic_dataset,
    split_dataset,
    FEATURE_NAMES,
    CLASS_NAMES,
    CLASS_TO_IDX,
)
from app.modules.ann.perceptron import Perceptron
from app.modules.ann.mlp import MLP
from app.modules.ann.evaluate import evaluate_model, compare_models
from app.modules.ann.model_store import save_models


def train_models(
    output_dir: Path | str,
    n_samples: int = 2000,
    seed: int = 42,
    mlp_epochs: int = 500,
    mlp_lr: float = 0.05,
    mlp_batch_size: int = 32,
    perceptron_epochs: int = 50,
    perceptron_lr: float = 0.1,
) -> dict:
    """
    Purpose : Execute the end-to-end training pipeline, evaluating models and saving artifacts.
    Inputs  : output_dir (Path | str): Output directory for models and metrics;
              n_samples (int): Total synthetic dataset rows; seed (int): Random seed;
              mlp_epochs (int): MLP training iterations; mlp_lr (float): MLP learning rate;
              mlp_batch_size (int): Mini-batch size; perceptron_epochs (int): Perceptron iterations;
              perceptron_lr (float): Perceptron learning rate.
    Returns : dict: Comparison metrics dictionary.
    Raises  : IOError if artifact saving fails.
    """
    target_dir = Path(output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    print(f"=== Starting ANN Training Pipeline (Seed={seed}) ===")

    # 1. Generate synthetic dataset
    print(f"Generating {n_samples} synthetic records with documented scoring rule...")
    df = generate_synthetic_dataset(n_rows=n_samples, seed=seed)
    csv_path = target_dir / "dataset.csv"
    df.to_csv(csv_path, index=False)
    print(f"Saved dataset to {csv_path}")

    # 2. Extract arrays and perform stratified 70/15/15 split
    X = df[FEATURE_NAMES].values
    y_multi = df["class_index"].values
    y_bin = df["is_urgent"].values

    X_train, ym_train, yb_train, X_val, ym_val, yb_val, X_test, ym_test, yb_test = split_dataset(
        X, y_multi, y_bin, seed=seed
    )
    print(f"Split sizes: Train={len(X_train)}, Val={len(X_val)}, Test={len(X_test)}")

    # 3. Train Perceptron baseline
    print(f"\nTraining Perceptron baseline (epochs={perceptron_epochs}, lr={perceptron_lr})...")
    perceptron = Perceptron(
        n_features=7, learning_rate=perceptron_lr, epochs=perceptron_epochs, seed=seed
    )
    p_history = perceptron.fit(X_train, yb_train)
    p_final_errors = p_history["errors_per_epoch"][-1]
    print(f"Perceptron training finished. Final epoch misclassifications: {p_final_errors}")

    # 4. Train Multilayer Perceptron (7-4-3-4)
    print(f"\nTraining MLP 7-4-3-4 (epochs={mlp_epochs}, lr={mlp_lr}, batch_size={mlp_batch_size})...")
    mlp = MLP(
        layer_sizes=(7, 4, 3, 4),
        learning_rate=mlp_lr,
        epochs=mlp_epochs,
        batch_size=mlp_batch_size,
        seed=seed,
    )
    mlp_history = mlp.fit(X_train, ym_train, X_val=X_val, y_val=ym_val)
    print(
        f"MLP training finished. Train Loss: {mlp_history['train_loss'][-1]:.4f}, "
        f"Val Loss: {mlp_history['val_loss'][-1]:.4f}, Val Acc: {mlp_history['val_acc'][-1]:.4f}"
    )

    # 5. Evaluate and compare models on test set
    print("\nEvaluating models on unseen test partition...")
    comparison = compare_models(perceptron, mlp, X_test, ym_test, yb_test)

    # 6. Prepare metadata
    metadata = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "seed": seed,
        "n_samples": n_samples,
        "features": FEATURE_NAMES,
        "classes": CLASS_NAMES,
        "class_to_idx": CLASS_TO_IDX,
        "architecture": {
            "mlp": {
                "layer_sizes": [7, 4, 3, 4],
                "hidden_activations": "tanh",
                "output_activation": "softmax",
                "loss": "cross_entropy",
                "learning_rate": mlp_lr,
                "epochs": mlp_epochs,
                "batch_size": mlp_batch_size,
            },
            "perceptron": {
                "n_features": 7,
                "activation": "step",
                "learning_rate": perceptron_lr,
                "epochs": perceptron_epochs,
            },
        },
        "training_summary": {
            "mlp_final_train_loss": mlp_history["train_loss"][-1],
            "mlp_final_val_loss": mlp_history["val_loss"][-1],
            "mlp_final_val_acc": mlp_history["val_acc"][-1],
        },
    }

    metrics = {
        "test_comparison": comparison,
        "loss_curves": {
            "train_loss": mlp_history["train_loss"],
            "val_loss": mlp_history["val_loss"],
            "train_acc": mlp_history["train_acc"],
            "val_acc": mlp_history["val_acc"],
        },
    }

    # 7. Persist artifacts
    save_models(target_dir, mlp, perceptron, metadata, metrics)
    print(f"\nSaved all artifacts to: {target_dir}")
    print(f"MLP Test Accuracy: {comparison['mlp_multiclass']['accuracy'] * 100:.2f}%")
    print(f"MLP Macro F1:      {comparison['mlp_multiclass']['macro_f1']:.4f}")
    print(f"Perceptron F1:     {comparison['perceptron_baseline']['f1_score']:.4f}")

    return metrics


def main() -> None:
    """
    Purpose : CLI entry point for executing ANN model training from command line.
    Inputs  : None (reads sys.argv).
    Returns : None.
    Raises  : SystemExit on completion.
    """
    parser = argparse.ArgumentParser(description="Train CampusAI ANN models (Perceptron + MLP)")
    parser.add_argument(
        "--output-dir",
        type=str,
        default=str(Path(__file__).resolve().parent.parent.parent / "data" / "ann"),
        help="Directory to save weights, metadata, and metrics",
    )
    parser.add_argument("--samples", type=int, default=2000, help="Number of synthetic samples")
    parser.add_argument("--epochs", type=int, default=500, help="MLP training epochs")
    parser.add_argument("--lr", type=float, default=0.05, help="MLP learning rate")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")

    args = parser.parse_args()
    train_models(
        output_dir=args.output_dir,
        n_samples=args.samples,
        seed=args.seed,
        mlp_epochs=args.epochs,
        mlp_lr=args.lr,
    )


if __name__ == "__main__":
    main()

