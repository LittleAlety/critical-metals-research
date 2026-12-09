"""Thermodynamic primitives. State coefficients are conditional on declared reservoirs."""
from __future__ import annotations
import numpy as np
from scipy.special import logsumexp

R_J_MOL_K = 8.31446261815324


def log_partition(log_weights: np.ndarray) -> float:
    """Stable log(sum(exp(log_weights)))."""
    values = np.asarray(log_weights, dtype=float)
    if values.size == 0 or not np.all(np.isfinite(values)):
        raise ValueError("log_weights must be non-empty and finite")
    return float(logsumexp(values))


def state_summary(log_K: np.ndarray, stoich: np.ndarray, log_activity: float):
    """Return logD, mean ligand stoichiometry and variance for effective states."""
    lk, n = np.asarray(log_K, float), np.asarray(stoich, float)
    if lk.ndim != 1 or n.shape != lk.shape or lk.size == 0:
        raise ValueError("log_K and stoich must be non-empty 1D arrays of equal shape")
    if not np.all(np.isfinite(lk)) or not np.all(np.isfinite(n)):
        raise ValueError("inputs must be finite")
    lw = lk + n * float(log_activity)
    ld = log_partition(lw)
    w = np.exp(lw - ld)
    mean = float(np.sum(w * n))
    var = float(np.sum(w * (n - mean) ** 2))
    return ld, mean, var


def partition_from_states(K: np.ndarray, activity: float, stoich: np.ndarray) -> float:
    """D=sum K_n*a_L**n for positive conditional K and non-negative activity."""
    k, n = np.asarray(K, float), np.asarray(stoich, float)
    if k.ndim != 1 or n.shape != k.shape or k.size == 0:
        raise ValueError("K and stoich must be non-empty 1D arrays of equal shape")
    if np.any(k <= 0) or activity < 0 or not np.all(np.isfinite(k)):
        raise ValueError("K must be positive and activity non-negative")
    return float(np.sum(k * activity ** n))
