"""Shared free-ligand mass balance on an organic-phase concentration basis."""
from __future__ import annotations
import numpy as np
from scipy.optimize import brentq


def metal_partition(D: np.ndarray, feed_aq: np.ndarray, theta: float):
    """Return Caq, Corg and extracted fraction; theta=Vorg/Vaq."""
    D, feed = np.asarray(D, float), np.asarray(feed_aq, float)
    if D.shape != feed.shape or D.ndim != 1:
        raise ValueError("D and feed_aq must be equal-length 1D arrays")
    if theta <= 0 or np.any(D < 0) or np.any(feed < 0):
        raise ValueError("theta must be positive; D and feed non-negative")
    caq = feed / (1.0 + theta * D)
    corg = D * caq
    frac = theta * D / (1.0 + theta * D)
    return caq, corg, frac


def solve_shared_free_ligand(
    ligand_total_org: float, feed_aq: np.ndarray, theta: float,
    stoich: np.ndarray, K_by_metal: np.ndarray,
    acid_inventory=None, other_inventory=None, upper=None
):
    """Solve L_T=l+L_acid+L_other+sum(feed*f*nbar)/theta.

    ligand_total_org and l are mol/L organic phase; feed_aq is mol/L aqueous phase.
    K_by_metal has shape (n_metals,n_states), and is conditional on fixed reservoirs.
    """
    feed, n, K = np.asarray(feed_aq, float), np.asarray(stoich, float), np.asarray(K_by_metal, float)
    if ligand_total_org <= 0 or theta <= 0:
        raise ValueError("ligand_total_org and theta must be positive")
    if K.shape != (feed.size, n.size) or np.any(K <= 0):
        raise ValueError("K_by_metal must be positive with shape (n_metals,n_states)")
    if np.any(feed < 0) or np.any(n < 0):
        raise ValueError("feed and stoichiometries must be non-negative")
    acid_inventory = acid_inventory or (lambda l: 0.0)
    other_inventory = other_inventory or (lambda l: 0.0)

    def state(l):
        a = max(float(l), 0.0)
        if a == 0.0 and np.all(n > 0):
            zeros = np.zeros(feed.size, dtype=float)
            return zeros, zeros, zeros
        a = max(a, 1e-300)
        weights = K * (a ** n)[None, :]
        D = np.sum(weights, axis=1)
        nbar = np.divide(
            np.sum(weights * n[None, :], axis=1), D,
            out=np.zeros_like(D), where=D > 0
        )
        frac = theta * D / (1.0 + theta * D)
        return D, nbar, frac

    def balance(l):
        D, nbar, frac = state(l)
        return (l + float(acid_inventory(l)) + float(other_inventory(l))
                + float(np.sum(feed * frac * nbar) / theta) - ligand_total_org)

    lo, hi = 0.0, float(upper) if upper is not None else ligand_total_org
    if hi <= 0:
        raise ValueError("upper bracket must be positive")
    while balance(hi) < 0:
        hi *= 2.0
        if hi > ligand_total_org * 1e12:
            raise RuntimeError("failed to bracket free ligand root")
    root = brentq(balance, lo, hi, xtol=1e-13, rtol=1e-12)
    D, nbar, frac = state(root)
    return {
        "free_ligand_org_M": root, "D": D, "mean_ligand_stoich": nbar,
        "extracted_fraction": frac, "balance_residual_M_org_basis": balance(root)
    }
