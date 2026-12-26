from pathlib import Path
from ct_sccs.identity import read_xyz,inventory

def test_translation_changes_inner_count_not_nitrate_inventory():
    p=Path(__file__).resolve().parents[2]/'structures/ct_sccs_v1/WP019/La_LII.xyz'
    atoms=read_xyz(p); r=inventory(atoms)
    for c in r['components']:
        if c['kind']=='nitrate':
            for i in c['atoms']:
                e,p=atoms[i]; atoms[i]=(e,tuple(x+100 for x in p))
    moved=inventory(atoms)
    assert moved['n_nitrate_total']==3 and moved['n_nitrate_inner_geometric']==0
