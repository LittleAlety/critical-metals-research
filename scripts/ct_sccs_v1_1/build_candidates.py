"""ML2/ML3 proposals grafted onto independent published TEDGA core geometry.

No metal force field, energy ranking, predicted population, or production
qualification is implied. Lu uses a Yb template as a clearly labelled proposal.
"""
from pathlib import Path
import sys, re, json, hashlib, csv
from collections import Counter
import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem, rdDetermineBonds, rdMolDescriptors

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"src"))
from ct_sccs.identity import inventory
OUT = ROOT/"structures/ct_sccs_v1_1"
DATA = ROOT/"data/ct_sccs_v1_1/literature"
QUERY = Chem.MolFromSmarts("[N]-[C](=[O])-[C]-[O]-[C]-[C](=[O])-[N]")


def xyz(atoms, label):
    return f"{len(atoms)}\n{label}\n"+"\n".join(f"{e} {p[0]:.9f} {p[1]:.9f} {p[2]:.9f}" for e,p in atoms)+"\n"


def templates():
    text = (DATA/"oc8b00223_si_text.txt").read_text(encoding="utf-8")
    found = {}
    for metal in ("La", "Yb"):
        section = text.split(f"{metal}(TEDGA)3(NO3)3, E = ",1)[1]
        section = re.split(r"\n(?:Pr|Sm|Gd|Dy|Tm|Yb)\(TEDGA\)|References", section)[0]
        atoms = [(m.group(1), tuple(map(float,m.groups()[1:]))) for m in
                 re.finditer(r"^\s*(La|Yb|C|H|N|O)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*$", section,re.M)]
        assert len(atoms)==136, (metal,len(atoms))
        # Generalized component extraction uses the inventory graph, not the ML1 formula label.
        mapped = [("Lu" if e=="Yb" else e,p) for e,p in atoms]
        inv = inventory(mapped)
        ligands, nitrates = [], []
        for c in inv["components"]:
            comp = [(atoms[i][0],atoms[i][1]) for i in c["atoms"]]
            if c["composition"].get("C") == 12:
                mol = Chem.MolFromXYZBlock(xyz(comp,"published TEDGA"))
                rdDetermineBonds.DetermineBonds(mol,charge=0)
                assert rdMolDescriptors.CalcMolFormula(mol)=="C12H24N2O3"
                match=mol.GetSubstructMatch(QUERY)
                assert len(match)==9
                ligands.append((mol,match))
            elif c["kind"]=="nitrate":
                nitrates.extend(comp)
        assert len(ligands)==3 and len(nitrates)==12
        found[metal]=(atoms[0],ligands,nitrates)
        (OUT/f"published_{metal}_TEDGA3_NO3_3.xyz").write_text(xyz(atoms,"Baldwin 2018 SI; computed structure, not crystal"))
    return found


def proposal_pool(smiles, source, seed):
    base=Chem.AddHs(Chem.MolFromSmiles(smiles))
    match=base.GetSubstructMatch(QUERY)
    source_mol,source_match=source
    core=Chem.RWMol()
    for i in match:
        core.AddAtom(Chem.Atom(base.GetAtomWithIdx(i).GetAtomicNum()))
    for a,i in enumerate(match):
        for b,j in enumerate(match[:a]):
            bond=base.GetBondBetweenAtoms(i,j)
            if bond: core.AddBond(a,b,bond.GetBondType())
    core=core.GetMol(); Chem.SanitizeMol(core)
    conf=Chem.Conformer(9)
    for a,i in enumerate(source_match):
        conf.SetAtomPosition(a,source_mol.GetConformer().GetAtomPosition(i))
    core.AddConformer(conf)
    pool=[]
    for trial in range(12):
        try:
            mol=AllChem.ConstrainedEmbed(Chem.Mol(base),core,randomseed=seed+trial,useTethers=True)
            props=AllChem.MMFFGetMoleculeProperties(mol,mmffVariant="MMFF94s")
            ff=AllChem.MMFFGetMoleculeForceField(mol,props)
            for a,i in enumerate(match):
                mol.GetConformer().SetAtomPosition(i,conf.GetAtomPosition(a))
                ff.AddFixedPoint(i)
            ff.Initialize(); ff.Minimize(maxIts=300)
            pool.append(mol)
        except (ValueError,RuntimeError):
            continue
    if not pool: raise RuntimeError("no grafted conformers")
    return pool


def atoms_of(m):
    return [(a.GetSymbol(),tuple(m.GetConformer().GetAtomPosition(a.GetIdx()))) for a in m.GetAtoms()]


def clash(a,b):
    if not a or not b: return 0.
    pa=np.array([p for _,p in a]); pb=np.array([p for _,p in b])
    ra=np.array([.6 if e=="H" else .95 for e,_ in a])
    rb=np.array([.6 if e=="H" else .95 for e,_ in b])
    ds=np.linalg.norm(pa[:,None,:]-pb[None,:,:],axis=2)
    return float(np.maximum(ra[:,None]+rb[None,:]-ds,0).sum())


def combined_mol(ligands,metal_atom,nitrates):
    m=Chem.Mol(ligands[0])
    for ligand in ligands[1:]: m=Chem.CombineMols(m,ligand)
    other=Chem.RWMol(); conf=Chem.Conformer(13)
    for i,(e,p) in enumerate([metal_atom]+nitrates):
        at=Chem.Atom(e)
        if i==0: at.SetFormalCharge(3)
        # Nitrate formal charge and bonds assigned below.
        other.AddAtom(at); conf.SetAtomPosition(i,p)
    other.AddConformer(conf)
    for j,(e,p) in enumerate(nitrates,1):
        if e=="N":
            other.GetAtomWithIdx(j).SetFormalCharge(1)
            oxy=[k for k,(ee,pp) in enumerate(nitrates,1) if ee=="O" and np.linalg.norm(np.array(p)-pp)<1.6]
            assert len(oxy)==3
            for t,k in enumerate(oxy):
                other.AddBond(j,k,Chem.BondType.DOUBLE if t==0 else Chem.BondType.SINGLE)
                if t>0: other.GetAtomWithIdx(k).SetFormalCharge(-1)
    m=Chem.CombineMols(m,other.GetMol())
    return m


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    tmpls=templates()
    identities=json.loads((ROOT/"outputs/ct_sccs_v1/WP015/RESULTS.json").read_text())["ligands"]
    rows=[]
    handles={n:(OUT/f"ML{n}_INITIAL_POOL.sdf").open("w",encoding="utf-8") for n in (2,3)}
    writers={n:Chem.SDWriter(handles[n]) for n in (2,3)}
    for metal,source_metal in (("La","La"),("Lu","Yb")):
        metal_atom,sources,nitrates=tmpls[source_metal]
        metal_atom=(metal,metal_atom[1])
        for identity in identities:
            pools=[proposal_pool(identity["smiles"],source,91000+100*k) for k,source in enumerate(sources)]
            # Beam search ranks steric clashes only, never force-field metal energies.
            beam=[([],[],0.)]
            for pool in pools:
                expanded=[]
                for selected,atoms,score in beam:
                    for m in pool:
                        added=atoms_of(m)
                        expanded.append((selected+[m],atoms+added,score+clash(atoms,added)+clash(added,nitrates)))
                beam=sorted(expanded,key=lambda b:b[2])[:8]
            for n in (2,3):
                for variant in range(2):
                    selected=beam[variant][0][:n]
                    m=combined_mol(selected,metal_atom,nitrates)
                    atoms=atoms_of(m)
                    inv=inventory(atoms)
                    label=f"{metal}_{identity['ligand_id']}_ML{n}_outer_v{variant}"
                    path=OUT/(label+".xyz")
                    path.write_text(xyz(atoms,label+" PROPOSAL_UNVALIDATED"))
                    m.SetProp("_Name",label)
                    m.SetProp("evidence_grade","PROPOSAL_UNVALIDATED")
                    m.SetProp("template_source","10.1021/acscentsci.8b00223 SI "+source_metal)
                    writers[n].write(m)
                    rows.append({"id":label,"path":path.relative_to(ROOT).as_posix(),"n_ligand_expected":n,
                                 "n_atoms":len(atoms),"n_ligand_detected":inv["n_ligand"],
                                 "n_nitrate_total":inv["n_nitrate_total"],"formula_reconciled":inv["formula_reconciled"],
                                 "CN_geometric_3A":inv["coordination_number_geometric"],
                                 "n_nitrate_inner_geometric":inv["n_nitrate_inner_geometric"],
                                 "template_metal":source_metal,"charge":0,"multiplicity_proposed":1,
                                 "steric_overlap_score":clash(atoms_of(selected[0]),atoms_of(selected[1])),
                                 "status":"PROPOSAL_UNVALIDATED","production_ready":False,
                                 "sha256":hashlib.sha256(path.read_bytes()).hexdigest()})
    for writer in writers.values(): writer.close()
    for handle in handles.values(): handle.close()
    with (OUT/"CANDIDATE_MANIFEST.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(json.dumps(rows,indent=2))


if __name__=="__main__": main()
