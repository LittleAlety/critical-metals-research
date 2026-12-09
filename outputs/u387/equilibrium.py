#!/usr/bin/env python3
"""U387-A mass-conserving equilibrium solver.

CALIBER_CARD
question: Can finite ligand loading change the observed extraction response?
data: Synthetic parameters only; no experimental fit.
denominator: Initial aqueous metal concentration C0 and total ligand concentration LT.
unit: Concentrations in mol/L; phi=Vorg/Vaq dimensionless; K' has units M^(-n).
method: Solve ligand mass balance by bounded scalar root finding, then compute D and phase concentrations.
exclusions: No activity coefficients, acid/water adducts, aggregation, kinetics or volume change.
decision: Numerical demonstration and conservation tests only.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Sequence
import math

try:
    from scipy.optimize import brentq
except Exception as exc:  # pragma: no cover
    brentq = None
    _SCIPY_IMPORT_ERROR = exc

@dataclass(frozen=True)
class EquilibriumResult:
    free_ligand: float
    distribution_ratio: float
    aqueous_metal: float
    organic_metal: float
    ligand_bound: float
    normalized_ligand_residual: float

def _validate_positive(name: str, value: float) -> None:
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be finite and > 0")

def solve_single_species(
    ligand_total: float,
    metal_total_aq: float,
    phase_ratio: float,
    k_conditional: float,
    stoich_n: int,
) -> EquilibriumResult:
    """Solve one species: D = K' * L_free**n with ligand conservation."""
    if brentq is None:
        raise RuntimeError("scipy is required") from _SCIPY_IMPORT_ERROR
    _validate_positive("ligand_total", ligand_total)
    _validate_positive("metal_total_aq", metal_total_aq)
    _validate_positive("phase_ratio", phase_ratio)
    _validate_positive("k_conditional", k_conditional)
    if stoich_n < 1:
        raise ValueError("stoich_n must be an integer >= 1")

    def residual(ligand_free: float) -> float:
        d = k_conditional * ligand_free**stoich_n
        organic_metal = metal_total_aq * d / (1.0 + phase_ratio * d)
        return ligand_free + stoich_n * organic_metal - ligand_total

    ligand_free = brentq(residual, 0.0, ligand_total, xtol=1e-14, rtol=1e-14)
    distribution_ratio = k_conditional * ligand_free**stoich_n
    aqueous_metal = metal_total_aq / (1.0 + phase_ratio * distribution_ratio)
    organic_metal = distribution_ratio * aqueous_metal
    ligand_bound = stoich_n * organic_metal
    normalized_residual = (ligand_free + ligand_bound - ligand_total) / ligand_total
    return EquilibriumResult(
        free_ligand=ligand_free,
        distribution_ratio=distribution_ratio,
        aqueous_metal=aqueous_metal,
        organic_metal=organic_metal,
        ligand_bound=ligand_bound,
        normalized_ligand_residual=normalized_residual,
    )

def solve_multispecies(
    ligand_total: float,
    metal_total_aq: float,
    phase_ratio: float,
    conditional_constants: Sequence[float],
) -> dict[str, object]:
    """Solve D=sum_n K'_n L_free**n for n=1..N."""
    if brentq is None:
        raise RuntimeError("scipy is required") from _SCIPY_IMPORT_ERROR
    _validate_positive("ligand_total", ligand_total)
    _validate_positive("metal_total_aq", metal_total_aq)
    _validate_positive("phase_ratio", phase_ratio)
    if not conditional_constants or any((not math.isfinite(k) or k <= 0) for k in conditional_constants):
        raise ValueError("conditional_constants must be finite and positive")

    def species_terms(ligand_free: float) -> tuple[float, list[float]]:
        terms = [k * ligand_free ** (i + 1) for i, k in enumerate(conditional_constants)]
        return sum(terms), terms

    def residual(ligand_free: float) -> float:
        d, terms = species_terms(ligand_free)
        aqueous_metal = metal_total_aq / (1.0 + phase_ratio * d)
        organic_metal = d * aqueous_metal
        ligand_bound = sum((i + 1) * terms[i] * aqueous_metal for i in range(len(terms)))
        return ligand_free + ligand_bound - ligand_total

    ligand_free = brentq(residual, 0.0, ligand_total, xtol=1e-14, rtol=1e-14)
    d, terms = species_terms(ligand_free)
    aqueous_metal = metal_total_aq / (1.0 + phase_ratio * d)
    organic_metal = d * aqueous_metal
    bound_by_species = [(i + 1) * terms[i] * aqueous_metal for i in range(len(terms))]
    ligand_bound = sum(bound_by_species)
    fractions = [t / d for t in terms] if d > 0 else [0.0 for _ in terms]
    return {
        "free_ligand": ligand_free,
        "distribution_ratio": d,
        "aqueous_metal": aqueous_metal,
        "organic_metal": organic_metal,
        "ligand_bound": ligand_bound,
        "species_terms": terms,
        "species_fractions": fractions,
        "mean_stoichiometry": sum((i + 1) * fractions[i] for i in range(len(fractions))),
        "normalized_ligand_residual": (ligand_free + ligand_bound - ligand_total) / ligand_total,
    }
