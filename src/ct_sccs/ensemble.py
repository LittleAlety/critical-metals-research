"""CT-SCCS v1 ensemble and thermodynamic invariant math."""
from __future__ import annotations

import math

R_KJ = 8.314462618e-3  # kJ/(mol K)
HARTREE_TO_KJ = 2625.4996394799


def double_ratio(d_a_i, d_b_ii, d_b_i, d_a_ii):
    """F = (D_A,I * D_B,II) / (D_B,I * D_A,II)."""
    if min(d_a_i, d_b_ii, d_b_i, d_a_ii) < 0:
        raise ValueError("negative distribution ratio")
    return (d_a_i * d_b_ii) / (d_b_i * d_a_ii)


def ddg_from_F(F: float, T: float = 298.15) -> float:
    """delta-delta-G = -RT ln F in kJ/mol."""
    if F <= 0:
        raise ValueError("F must be positive")
    return -R_KJ * T * math.log(F)


def ensemble_gibbs(energies, degeneracies=None, T: float = 298.15):
    """Ensemble free energy G_ens = -RT ln sum d_c exp(-G_c/RT).

    Numerically stable: shifts by minimum energy.
    energies are in kJ/mol. Returns (G_ens, weights).
    """
    if not energies:
        raise ValueError("empty ensemble")
    g = list(energies)
    d = list(degeneracies) if degeneracies is not None else [1] * len(g)
    if len(g) != len(d):
        raise ValueError("energy/degeneracy length mismatch")
    if any(x < 0 for x in d):
        raise ValueError("negative degeneracy")
    m = min(g)
    scale = R_KJ * T
    z = 0.0
    terms = []
    for gc, dc in zip(g, d):
        t = dc * math.exp(-(gc - m) / scale)
        terms.append(t)
        z += t
    g_min = m - scale * math.log(z)
    weights = [t / z for t in terms]
    return g_min, weights


def cancels_metal_factor(D_A_I, D_B_II, D_B_I, D_A_II, a_A, a_B):
    """Check that multiplying by pure metal factors leaves F unchanged."""
    f0 = double_ratio(D_A_I, D_B_II, D_B_I, D_A_II)
    f1 = double_ratio(D_A_I * a_A, D_B_II * a_B, D_B_I * a_B, D_A_II * a_A)
    return f0, f1


def cancels_ligand_factor(D_A_I, D_B_II, D_B_I, D_A_II, b_I, b_II):
    f0 = double_ratio(D_A_I, D_B_II, D_B_I, D_A_II)
    f1 = double_ratio(D_A_I * b_I, D_B_II * b_II, D_B_I * b_I, D_A_II * b_II)
    return f0, f1


def swap_metals(D_A_I, D_B_II, D_B_I, D_A_II):
    """Swap metals A<->B: F -> 1/F."""
    f0 = double_ratio(D_A_I, D_B_II, D_B_I, D_A_II)
    f1 = double_ratio(D_B_I, D_A_II, D_A_I, D_B_II)
    return f0, f1


def swap_ligands(D_A_I, D_B_II, D_B_I, D_A_II):
    """Swap ligands I<->II: F -> 1/F."""
    f0 = double_ratio(D_A_I, D_B_II, D_B_I, D_A_II)
    f1 = double_ratio(D_A_II, D_B_I, D_B_II, D_A_I)
    return f0, f1


def nonseparable_F(h_AI, h_BII, h_BI, h_AII):
    """F = h_AI h_BII / (h_BI h_AII)."""
    return (h_AI * h_BII) / (h_BI * h_AII)
