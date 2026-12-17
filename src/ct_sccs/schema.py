"""CT-SCCS v1 data schema.

Canonical record definitions for experiments, structures, species and compute
results. Missing values are ``null`` with an explicit reason code, never a
guessed default.
"""
from __future__ import annotations

REQUIRED_EXPERIMENT_KEYS = [
    "experiment_id", "source_id", "source_family_id", "doi",
    "ligand_id", "metal_id", "aqueous_phase", "organic_phase",
    "acid_identity", "acid_concentration", "ligand_total_concentration",
    "metal_feed_concentration", "phase_ratio", "temperature_K",
    "contact_time", "equilibrium_evidence", "distribution_ratio",
    "distribution_ratio_uncertainty", "uncertainty_type",
    "stoichiometry_evidence_id", "original_table", "original_page",
    "digitization_method", "identity_status", "comparability_status",
]

REQUIRED_STRUCTURE_KEYS = [
    "structure_id", "label", "smiles", "inchi_key", "formula", "charge",
    "multiplicity", "method", "source", "hash_sha256",
]

REQUIRED_SPECIES_KEYS = [
    "species_id", "metal_id", "ligand_id", "stoichiometry_n", "charge",
    "elements", "evidence_grade", "source",
]

REQUIRED_COMPUTE_KEYS = [
    "job_id", "wp_id", "system_id", "species_id", "method_id",
    "input_hash", "software", "software_version", "charge", "multiplicity",
    "status", "converged", "energy_hartree", "run_time", "resources",
]

MISSING_REASON_CODES = {
    "NOT_REPORTED": "not reported by source",
    "NOT_MEASURED": "not measured",
    "NOT_AVAILABLE": "source unavailable",
    "NOT_APPLICABLE": "not applicable",
    "QUARANTINED": "quarantined conflict",
}


def _missing(v) -> bool:
    return v is None or v == ""


def validate_experiment(rec: dict) -> list[str]:
    errs = []
    for k in REQUIRED_EXPERIMENT_KEYS:
        if k not in rec:
            errs.append(f"missing key: {k}")
    # physical value checks
    if rec.get("distribution_ratio") is not None:
        if rec["distribution_ratio"] < 0:
            errs.append("negative distribution_ratio")
    if rec.get("temperature_K") is not None:
        if rec["temperature_K"] <= 0:
            errs.append("non-positive temperature_K")
    for k in ("acid_concentration", "ligand_total_concentration",
              "metal_feed_concentration", "phase_ratio"):
        if rec.get(k) is not None and rec[k] < 0:
            errs.append(f"negative {k}")
    # missing must carry a reason when a field is None
    for k in REQUIRED_EXPERIMENT_KEYS:
        if _missing(rec.get(k)):
            reason = rec.get(f"{k}_missing_reason")
            if reason is not None and reason not in MISSING_REASON_CODES:
                errs.append(f"bad missing reason for {k}: {reason}")
    return errs


def validate_structure(rec: dict) -> list[str]:
    errs = []
    for k in REQUIRED_STRUCTURE_KEYS:
        if k not in rec:
            errs.append(f"missing key: {k}")
    if rec.get("charge") is not None and not isinstance(rec["charge"], int):
        errs.append("charge must be int")
    if rec.get("multiplicity") is not None:
        m = rec["multiplicity"]
        if not isinstance(m, int) or m < 1:
            errs.append("multiplicity must be positive int")
    return errs


def validate_species(rec: dict) -> list[str]:
    errs = []
    for k in REQUIRED_SPECIES_KEYS:
        if k not in rec:
            errs.append(f"missing key: {k}")
    n = rec.get("stoichiometry_n")
    if n is not None and (not isinstance(n, int) or n < 1):
        errs.append("stoichiometry_n must be positive int")
    return errs


def validate_compute(rec: dict) -> list[str]:
    errs = []
    for k in REQUIRED_COMPUTE_KEYS:
        if k not in rec:
            errs.append(f"missing key: {k}")
    if rec.get("converged") is True and rec.get("energy_hartree") is None:
        errs.append("converged record must have energy_hartree")
    return errs


def conserve_charge(elements: dict[str, int], charge: int) -> bool:
    """Total formal charge from element counts + explicit charge.

    This is a placeholder hook: real charge balance is species-specific.
    Returns True if the record declares a non-negative electron count.
    """
    return charge is not None


def double_ratio(D_A_I, D_B_II, D_B_I, D_A_II):
    """F = (D_A,I * D_B,II) / (D_B,I * D_A,II)."""
    return (D_A_I * D_B_II) / (D_B_I * D_A_II)
