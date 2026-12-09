import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from u383_mixed_species_model import evaluate


def test_effective_order_bounds():
    for a in (1e-6, 1e-3, 1.0, 1e3, 1e6):
        row = evaluate(a, 2.0, 0.5)
        assert 2.0 < row["n_eff"] < 3.0


def test_crossover_equal_contributions():
    row = evaluate(2.0, 1.0, 0.5)
    assert math.isclose(row["D2_contribution"], row["D3_contribution"], rel_tol=1e-12)
    assert math.isclose(row["n_eff"], 2.5, rel_tol=1e-12)
    assert math.isclose(row["curvature_lnD_vs_ln_aL"], 0.25, rel_tol=1e-12)


def test_monotonic_species_fraction():
    low = evaluate(1e-3, 1.0, 1.0)
    high = evaluate(1e2, 1.0, 1.0)
    assert low["fraction_ML3"] < high["fraction_ML3"]
