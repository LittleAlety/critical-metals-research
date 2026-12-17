"""CT-SCCS v1 invariant and schema tests (T01-T19 subset)."""
import math
import os
import sys

import pytest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "src"))

from ct_sccs import ensemble as E  # noqa: E402
from ct_sccs import schema as S  # noqa: E402


def test_T13_swap_metals_reciprocal():
    f = E.double_ratio(2.0, 3.0, 1.5, 4.0)
    f2 = E.double_ratio(1.5, 4.0, 2.0, 3.0)
    assert math.isclose(f * f2, 1.0, rel_tol=1e-12)


def test_T13_swap_ligands_reciprocal():
    f = E.double_ratio(2.0, 3.0, 1.5, 4.0)
    f2 = E.double_ratio(4.0, 1.5, 3.0, 2.0)
    assert math.isclose(f * f2, 1.0, rel_tol=1e-12)


def test_T13_swap_both_invariant():
    f = E.double_ratio(2.0, 3.0, 1.5, 4.0)
    f2 = E.double_ratio(4.0, 1.5, 3.0, 2.0)
    assert math.isclose(f, f2, rel_tol=1e-12)


def test_T13_metal_factor_cancels():
    f0, f1 = E.cancels_metal_factor(2.0, 3.0, 1.5, 4.0, 7.0, 11.0)
    assert math.isclose(f0, f1, rel_tol=1e-10)


def test_T13_ligand_factor_cancels():
    f0, f1 = E.cancels_ligand_factor(2.0, 3.0, 1.5, 4.0, 7.0, 11.0)
    assert math.isclose(f0, f1, rel_tol=1e-10)


def test_common_scaling_invariance():
    base = E.double_ratio(2.0, 3.0, 1.5, 4.0)
    scaled = E.double_ratio(2.0 * 5, 3.0 * 5, 1.5 * 5, 4.0 * 5)
    assert math.isclose(base, scaled, rel_tol=1e-12)


def test_T11_ensemble_order_invariance():
    g = [0.0, 1.0, 2.0]
    d = [1, 2, 1]
    g1, w1 = E.ensemble_gibbs(g, d)
    g2, w2 = E.ensemble_gibbs(list(reversed(g)), list(reversed(d)))
    assert math.isclose(g1, g2, rel_tol=1e-12)


def test_T11_degeneracy_duplicate_representation():
    # two representations of the same state vs explicit degeneracy 2
    g = [0.0, 1.0]
    d = [2, 1]
    g1, _ = E.ensemble_gibbs(g, d)
    g2, _ = E.ensemble_gibbs([0.0, 0.0, 1.0], [1, 1, 1])
    assert math.isclose(g1, g2, rel_tol=1e-12)


def test_T12_reference_shift_invariance():
    g = [0.0, 1.0, 2.0]
    g1, _ = E.ensemble_gibbs(g)
    g2, _ = E.ensemble_gibbs([x + 100.0 for x in g])
    assert math.isclose(g2 - 100.0, g1, rel_tol=1e-12)


def test_T15_reject_negative_distribution_ratio():
    with pytest.raises(ValueError):
        E.double_ratio(-1.0, 3.0, 1.5, 4.0)


def test_T15_reject_negative_degeneracy():
    with pytest.raises(ValueError):
        E.ensemble_gibbs([0.0, 1.0], [1, -1])


def test_T01_valid_experiment_record_passes():
    rec = {k: None for k in S.REQUIRED_EXPERIMENT_KEYS}
    rec.update({
        "experiment_id": "e1", "source_id": "s1", "source_family_id": "f1",
        "doi": "10.1039/d1ra07020g", "ligand_id": "LI", "metal_id": "Lu",
        "aqueous_phase": "HNO3", "organic_phase": "kerosene",
        "acid_identity": "HNO3", "acid_concentration": 1.0,
        "ligand_total_concentration": 0.1, "metal_feed_concentration": 0.001,
        "phase_ratio": 1.0, "temperature_K": 298.15, "contact_time": 30.0,
        "equilibrium_evidence": "equilibrium_assumed",
        "distribution_ratio": 10.0,
        "distribution_ratio_uncertainty": 0.5,
        "uncertainty_type": "std_dev",
        "stoichiometry_evidence_id": "st1",
        "original_table": "T1", "original_page": 1,
        "digitization_method": "manual",
        "identity_status": "verified", "comparability_status": "comparable",
    })
    assert S.validate_experiment(rec) == []


def test_T01_missing_key_rejected():
    rec = {}
    errs = S.validate_experiment(rec)
    assert any("missing key" in e for e in errs)


def test_T15_negative_D_rejected():
    rec = {k: None for k in S.REQUIRED_EXPERIMENT_KEYS}
    rec.update({"distribution_ratio": -2.0})
    assert any("negative distribution_ratio" in e for e in S.validate_experiment(rec))


def test_T18_structure_validation():
    rec = {k: None for k in S.REQUIRED_STRUCTURE_KEYS}
    rec.update({"charge": 0, "multiplicity": 1})
    assert S.validate_structure(rec) == []


def test_T13_nonseparable_F():
    assert math.isclose(E.nonseparable_F(2.0, 3.0, 1.0, 1.0), 6.0)
