from ct_sccs.recovery import validate_species_v2,SPECIES_FIELDS

def test_charge_rejects_neutral_complex_with_two_nitrates():
    r=dict.fromkeys(SPECIES_FIELDS)
    r.update(n_ligand=3,n_nitrate_total=2,formal_charge=0)
    assert any('charge inconsistent' in e for e in validate_species_v2(r))
    r['formal_charge']=1
    assert not validate_species_v2(r)
