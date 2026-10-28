"""
Operational priority predictor wrapping MLP and Perceptron baseline.
Implements the ANNPort protocol, input validation, and advisory-only priority predictions (design.md §6.3.5).
"""

from pathlib import Path
from typing import Dict, Any, Union
import numpy as np

from app.core.ports import ANNPort
from app.core.exceptions import ANNPredictionError, ANNUnavailableError
from app.schemas.ann import ANNFeatureVector, ANNPrediction
from app.schemas.enums import Priority
from app.modules.ann.dataset import CLASS_NAMES, IDX_TO_CLASS
from app.modules.ann.model_store import load_models
from app.modules.ann.mlp import MLP
from app.modules.ann.perceptron import Perceptron


class PriorityPredictor(ANNPort):
    """
    Advisory ANN Priority Predictor implementing the ANNPort interface.
    Predicts priority level using the 7-4-3-4 MLP and baseline urgent flag using the Perceptron.
    """

    def __init__(self, model_dir: Path | str) -> None:
        """
        Purpose : Initialize PriorityPredictor by loading stored MLP and Perceptron model artifacts.
        Inputs  : model_dir (Path | str): Directory containing model weights and metadata.
        Returns : None.
        Raises  : ANNUnavailableError if model weights, metadata, or metrics are not found.
        """
        self.model_dir = Path(model_dir)
        try:
            self.mlp, self.perceptron, self.metadata, self.metrics = load_models(self.model_dir)
        except ANNUnavailableError as e:
            raise ANNUnavailableError(str(e)) from e
        except Exception as e:
            raise ANNUnavailableError(f"Failed to load ANN models from '{self.model_dir}': {e}") from e

    def predict_priority(
        self, features: Union[ANNFeatureVector, list[float], np.ndarray]
    ) -> ANNPrediction:
        """
        Purpose : Validate input features and predict priority distribution and binary urgent flag.
        Inputs  : features (ANNFeatureVector | list[float] | ndarray): 7-element normalized feature vector.
        Returns : ANNPrediction: Advisory prediction containing priority enum, probabilities, and baseline flag.
        Raises  : ANNPredictionError if feature vector is invalid (wrong length, non-finite, out of [0, 1]).
        """
        if features is None:
            raise ANNPredictionError("Feature vector cannot be None")

        # Extract numerical array from Pydantic schema or raw sequence
        if isinstance(features, ANNFeatureVector):
            raw_vals = features.features
        elif isinstance(features, (list, tuple, np.ndarray)):
            raw_vals = list(features)
        else:
            raise ANNPredictionError(f"Unsupported feature type: {type(features)}")

        # 1. Check length
        if len(raw_vals) != 7:
            raise ANNPredictionError(f"Expected exactly 7 features, got {len(raw_vals)}")

        # 2. Check for finite numerical values
        try:
            arr = np.asarray(raw_vals, dtype=np.float64)
        except (ValueError, TypeError) as e:
            raise ANNPredictionError(f"Features must be numeric floats: {e}") from e

        if not np.all(np.isfinite(arr)):
            raise ANNPredictionError("Feature vector contains non-finite values (NaN or Inf)")

        # 3. Check value interval [0.0, 1.0] with small tolerance for floating point precision
        eps = 1e-4
        if np.any(arr < (0.0 - eps)) or np.any(arr > (1.0 + eps)):
            raise ANNPredictionError(
                f"Features must be normalized within range [0.0, 1.0]. Got values: {arr.tolist()}"
            )

        # Clip slightly to strictly enforce [0.0, 1.0]
        arr = np.clip(arr, 0.0, 1.0)

        # Forward pass through MLP
        proba = self.mlp.predict_proba(arr)
        class_idx = int(np.argmax(proba))
        class_name = IDX_TO_CLASS[class_idx]

        probabilities: Dict[str, float] = {
            name: round(float(proba[i]), 4) for i, name in enumerate(CLASS_NAMES)
        }

        # Forward pass through Perceptron baseline
        p_urgent_flag = int(self.perceptron.predict(arr)[0])

        # Return immutable advisory prediction
        # GUARANTEE: In accordance with FR-ANN-3, no permission or approval fields exist.
        return ANNPrediction(
            priority=Priority(class_name),
            probabilities=probabilities,
            perceptron_urgent_flag=p_urgent_flag,
            model="mlp-7-4-3-4",
            advisory_only=True,
        )
