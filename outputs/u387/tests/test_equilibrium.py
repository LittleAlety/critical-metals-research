from outputs.u387.equilibrium import solve_single_species, solve_multispecies

def test_single_species_conservation():
    r = solve_single_species(0.1, 0.01, 1.0, 1e3, 2)
    assert r.free_ligand >= 0
    assert r.aqueous_metal >= 0
    assert r.organic_metal >= 0
    assert abs(r.normalized_ligand_residual) < 1e-10

def test_multispecies_reduces_to_single_species():
    one = solve_single_species(0.1, 0.01, 1.0, 1e3, 2)
    multi = solve_multispecies(0.1, 0.01, 1.0, [0.0, 1e3])
    assert abs(one.free_ligand - multi["free_ligand"]) < 1e-12
    assert abs(one.distribution_ratio - multi["distribution_ratio"]) < 1e-10

def test_high_load_consumes_more_ligand():
    low = solve_single_species(0.1, 1e-5, 1.0, 1e4, 2)
    high = solve_single_species(0.1, 1e-2, 1.0, 1e4, 2)
    assert high.ligand_bound > low.ligand_bound
