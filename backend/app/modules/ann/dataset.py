"""
Synthetic educational dataset generation, loading, and stratified splitting.
Implements the transparent priority scoring rule and dataset preparation (design.md §6.3.4).
"""

from pathlib import Path
from typing import Tuple, Dict, List
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

CLASS_NAMES: List[str] = ["Low", "Normal", "High", "Urgent"]
CLASS_TO_IDX: Dict[str, int] = {"Low": 0, "Normal": 1, "High": 2, "Urgent": 3}
IDX_TO_CLASS: Dict[int, str] = {0: "Low", 1: "Normal", 2: "High", 3: "Urgent"}

FEATURE_NAMES: List[str] = [
    "role",
    "request_type",
    "severity",
    "time_sensitivity",
    "crowd_level",
    "distance",
    "eligibility",
]


def generate_synthetic_dataset(n_rows: int = 2000, seed: int = 42) -> pd.DataFrame:
    """
    Purpose : Generate a transparent, synthetic educational dataset with documented scoring rules.
    Inputs  : n_rows (int): Number of sample records (default 2000); seed (int): Random seed for reproducibility.
    Returns : pd.DataFrame: Synthetic dataset with 7 input features, priority label, and binary urgency label.
    Raises  : None.
    """
    rng = np.random.RandomState(seed)

    # 1. Role (student 0.0, instructor 0.5, staff 1.0)
    role_choices = np.array([0.0, 0.5, 1.0])
    roles = rng.choice(role_choices, size=n_rows, p=[0.60, 0.25, 0.15])

    # 2. RequestType (Urgent 0.0, Full 1.0)
    req_type_choices = np.array([0.0, 1.0])
    req_types = rng.choice(req_type_choices, size=n_rows, p=[0.50, 0.50])

    # 3. Severity (integer 1-5 scaled to 0-1)
    sev_raw = rng.randint(1, 6, size=n_rows)
    severities = (sev_raw - 1.0) / 4.0

    # 4. TimeSensitivity (integer 1-5 scaled to 0-1)
    time_raw = rng.randint(1, 6, size=n_rows)
    time_sensitivities = (time_raw - 1.0) / 4.0

    # 5. CrowdLevel (integer 1-5 scaled to 0-1)
    crowd_raw = rng.randint(1, 6, size=n_rows)
    crowd_levels = (crowd_raw - 1.0) / 4.0

    # 6. Distance (continuous normalized [0, 1])
    distances = rng.uniform(0.0, 1.0, size=n_rows)

    # 7. Eligibility hint (not_eligible 0.0, unknown 0.5, eligible 1.0)
    elig_choices = np.array([0.0, 0.5, 1.0])
    eligibilities = rng.choice(elig_choices, size=n_rows, p=[0.15, 0.35, 0.50])

    # Gaussian noise
    noise = rng.normal(0.0, 0.03, size=n_rows)

    # Documented transparent scoring formula (design.md §6.3.4, implementation.md §4.2)
    scores = (
        0.35 * severities
        + 0.30 * time_sensitivities
        + 0.10 * crowd_levels
        + 0.10 * (1.0 - distances)
        + 0.05 * roles
        + 0.05 * eligibilities
        + 0.05 * req_types
        + noise
    )

    # Discretize into 4 balanced priority classes
    # Thresholds: Urgent >= 0.70; High >= 0.50; Normal >= 0.30; else Low
    labels = []
    binary_labels = []
    class_indices = []

    for score in scores:
        if score >= 0.70:
            cls_name = "Urgent"
            cls_idx = 3
            bin_flag = 1
        elif score >= 0.50:
            cls_name = "High"
            cls_idx = 2
            bin_flag = 0
        elif score >= 0.30:
            cls_name = "Normal"
            cls_idx = 1
            bin_flag = 0
        else:
            cls_name = "Low"
            cls_idx = 0
            bin_flag = 0

        labels.append(cls_name)
        binary_labels.append(bin_flag)
        class_indices.append(cls_idx)

    df = pd.DataFrame({
        "role": np.round(roles, 4),
        "request_type": np.round(req_types, 4),
        "severity": np.round(severities, 4),
        "time_sensitivity": np.round(time_sensitivities, 4),
        "crowd_level": np.round(crowd_levels, 4),
        "distance": np.round(distances, 4),
        "eligibility": np.round(eligibilities, 4),
        "score": np.round(scores, 4),
        "priority": labels,
        "class_index": class_indices,
        "is_urgent": binary_labels,
    })

    return df


def load_dataset(csv_path: str) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Purpose : Read dataset CSV and extract feature matrix and target vectors.
    Inputs  : csv_path (str): Path to dataset.csv file.
    Returns : tuple: (X ndarray of shape (n, 7), y_multiclass ndarray (n,), y_binary ndarray (n,)).
    Raises  : FileNotFoundError if file is missing.
    """
    df = pd.read_csv(csv_path)
    X = df[FEATURE_NAMES].values.astype(np.float64)
    y_multi = df["class_index"].values.astype(np.int64)
    y_bin = df["is_urgent"].values.astype(np.int64)
    return X, y_multi, y_bin


def split_dataset(
    X: np.ndarray,
    y_multi: np.ndarray,
    y_bin: np.ndarray,
    seed: int = 42
) -> Tuple[
    np.ndarray, np.ndarray, np.ndarray,  # X_train, y_train_m, y_train_b
    np.ndarray, np.ndarray, np.ndarray,  # X_val, y_val_m, y_val_b
    np.ndarray, np.ndarray, np.ndarray   # X_test, y_test_m, y_test_b
]:
    """
    Purpose : Perform stratified 70/15/15 train/val/test split preserving multiclass class proportions.
    Inputs  : X (ndarray): Features; y_multi (ndarray): Multiclass labels; y_bin (ndarray): Binary labels; seed (int): Seed.
    Returns : Tuple containing train, val, and test splits for features, multiclass targets, and binary targets.
    Raises  : None.
    """
    # First split: 70% train, 30% temp (val + test)
    X_train, X_temp, ym_train, ym_temp, yb_train, yb_temp = train_test_split(
        X, y_multi, y_bin,
        test_size=0.30,
        random_state=seed,
        stratify=y_multi
    )

    # Second split: split temp equally (15% val, 15% test of original total)
    X_val, X_test, ym_val, ym_test, yb_val, yb_test = train_test_split(
        X_temp, ym_temp, yb_temp,
        test_size=0.50,
        random_state=seed,
        stratify=ym_temp
    )

    return (
        X_train, ym_train, yb_train,
        X_val, ym_val, yb_val,
        X_test, ym_test, yb_test
    )

