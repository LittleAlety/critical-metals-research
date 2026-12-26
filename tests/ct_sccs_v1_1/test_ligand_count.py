from pathlib import Path
from ct_sccs.identity import read_xyz,inventory

def test_legacy_four_states_are_ml1():
    root=Path(__file__).resolve().parents[2]
    for p in (root/'structures/ct_sccs_v1/WP019').glob('*.xyz'):
        r=inventory(read_xyz(p))
        assert r['n_ligand']==1 and r['n_nitrate_total']==3
        assert r['n_unresolved_components']==0
