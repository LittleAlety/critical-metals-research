from pathlib import Path
from ct_sccs.identity import read_xyz
from ct_sccs.orca_audit import parse_orca,read_output

def test_r3_output_atom_count_matches_coordinates():
    root=Path(__file__).resolve().parents[2]/'outputs/ct_sccs_v1_1/raw_hpc'
    for state in ['La_LII','Lu_LI','Lu_LII']:
        r=parse_orca(read_output(root/f'r3_{state}.out'))
        assert int(r['n_atoms_reported'])==len(read_xyz(root/f'r3_{state}.xyz'))==84
        assert r['charge_reported']=='0' and r['multiplicity_reported']=='1'
