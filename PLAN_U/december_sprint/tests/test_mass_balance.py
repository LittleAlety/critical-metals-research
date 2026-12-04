import numpy as np
from cpfe.mass_balance import metal_partition, solve_shared_free_ligand

def test_metal_conservation():
    feed = np.array([.01,.02])
    caq,corg,f = metal_partition(np.array([10.,2.]), feed, 1.)
    assert np.allclose(caq+corg, feed)

def test_ligand_balance_closes():
    out = solve_shared_free_ligand(.1, np.array([.01,.005]), 1.,
        np.array([2.,3.]), np.array([[10.,2.],[3.,1.]]))
    assert abs(out["balance_residual_M_org_basis"]) < 1e-10
    assert out["free_ligand_org_M"] > 0
