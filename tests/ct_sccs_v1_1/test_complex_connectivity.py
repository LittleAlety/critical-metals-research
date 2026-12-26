from pathlib import Path
from ct_sccs.identity import inventory,read_xyz

def test_dga_is_one_covalent_component():
    p=Path(__file__).resolve().parents[2]/'structures/ct_sccs_v1/WP019/La_LII_opt.xyz'
    r=inventory(read_xyz(p))
    assert sorted(len(c['atoms']) for c in r['components'])==[4,4,4,71]
    assert len(next(c for c in r['components'] if c['kind']=='ligand')['oxygen_distances_A'])==3

def test_candidate_sdf_has_exact_independent_ligands():
    import json
    from rdkit import Chem
    from rdkit.Chem import rdMolDescriptors
    root=Path(__file__).resolve().parents[2]
    identities=json.loads((root/'outputs/ct_sccs_v1/WP015/RESULTS.json').read_text())['ligands']
    expected={r['ligand_id']:Chem.MolToSmiles(Chem.MolFromSmiles(r['smiles'])) for r in identities}
    for n in (2,3):
        with (root/f'structures/ct_sccs_v1_1/ML{n}_INITIAL_POOL.sdf').open('rb') as handle:
            rows=list(Chem.ForwardSDMolSupplier(handle,removeHs=False))
        assert len(rows)==8 and all(m is not None for m in rows)
        for mol in rows:
            ligid=mol.GetProp('_Name').split('_')[1]
            assert mol.GetNumAtoms()=={2:155,3:226}[n]
            assert Chem.GetFormalCharge(mol)==0
            fragments=Chem.GetMolFrags(mol,asMols=True)
            ligands=[f for f in fragments if rdMolDescriptors.CalcMolFormula(f)=='C22H44N2O3']
            assert len(ligands)==n
            assert all(Chem.MolToSmiles(Chem.RemoveHs(f))==expected[ligid] for f in ligands)
