"""Diagnostics for local cross-metal response matrices."""
from __future__ import annotations
import numpy as np


def svd_diagnostics(J: np.ndarray, rtol: float = 1e-8):
    J = np.asarray(J, float)
    if J.ndim != 2 or not np.all(np.isfinite(J)):
        raise ValueError("J must be a finite 2D matrix")
    s = np.linalg.svd(J, compute_uv=False)
    rank = int(np.sum(s > s[0] * rtol)) if s.size and s[0] > 0 else 0
    ratio = float(s[1] / s[0]) if s.size > 1 and s[0] > 0 else 0.0
    return {"singular_values": s, "numerical_rank": rank, "sigma2_over_sigma1": ratio}


def second_order_minors(J: np.ndarray):
    """All 2x2 minors; exact rank <=1 implies all are zero."""
    J = np.asarray(J, float)
    if J.ndim != 2:
        raise ValueError("J must be a 2D matrix")
    out = []
    for i in range(J.shape[0]):
        for k in range(i + 1, J.shape[0]):
            for j in range(J.shape[1]):
                for l in range(j + 1, J.shape[1]):
                    out.append((i, k, j, l, J[i,j]*J[k,l] - J[i,l]*J[k,j]))
    return out
