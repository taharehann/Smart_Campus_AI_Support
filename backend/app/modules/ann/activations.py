"""
Activation functions and their analytical derivatives for Perceptron and MLP.
Implemented from scratch using NumPy with numerical stability safeguards (design.md §6.3.3).
"""

import numpy as np


def step(z: np.ndarray | float) -> np.ndarray | int:
    """
    Purpose : Step activation function for binary Perceptron baseline.
    Inputs  : z (ndarray | float): Linear combination input.
    Returns : ndarray | int: 1 if z >= 0 else 0.
    Raises  : None.
    """
    if isinstance(z, (int, float)):
        return 1 if z >= 0 else 0
    return np.where(z >= 0, 1, 0)


def tanh(z: np.ndarray) -> np.ndarray:
    """
    Purpose : Hyperbolic tangent activation for MLP hidden layers.
    Inputs  : z (ndarray): Weighted sum inputs.
    Returns : ndarray: Activated values in range (-1.0, 1.0).
    Raises  : None.
    """
    # Clip z to prevent extreme overflows
    z_clipped = np.clip(z, -30.0, 30.0)
    return np.tanh(z_clipped)


def tanh_derivative(activated: np.ndarray) -> np.ndarray:
    """
    Purpose : Derivative of tanh activation given already activated output a = tanh(z).
    Inputs  : activated (ndarray): Pre-computed tanh activations.
    Returns : ndarray: d/dz tanh(z) = 1.0 - a^2.
    Raises  : None.
    """
    return 1.0 - np.square(activated)


def softmax(z: np.ndarray) -> np.ndarray:
    """
    Purpose : Numerically stable Softmax activation for multiclass probability distribution.
    Inputs  : z (ndarray): Logit matrix of shape (n_samples, n_classes) or vector (n_classes,).
    Returns : ndarray: Normalized probability distribution summing to 1.0 along the class axis.
    Raises  : None.
    """
    if z.ndim == 1:
        shift_z = z - np.max(z)
        exp_z = np.exp(shift_z)
        return exp_z / np.sum(exp_z)
    
    # Subtract max per row for numerical stability (prevents overflow in np.exp)
    shift_z = z - np.max(z, axis=-1, keepdims=True)
    exp_z = np.exp(shift_z)
    sum_exp = np.sum(exp_z, axis=-1, keepdims=True)
    return exp_z / sum_exp

