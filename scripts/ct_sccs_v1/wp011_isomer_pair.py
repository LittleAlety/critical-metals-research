#!/usr/bin/env python
"""WP011: Isomer ligand-pair database (LI/LII), RDKit-verified."""
from __future__ import annotations

import json
import os

from rdkit import Chem
from rdkit.Chem import rdMolDescriptors

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP011")

SMILES = {
    "LI": "CCCCCCCCN(C)C(=O)COCC(=O)N(C)CCCCCCCC",
    "LII": "CN(C)C(=O)COCC(=O)N(CCCCCCCC)CCCCCCCC",
}


def main():
    entries = []
    for name, smi in SMILES.items():
        m = Chem.MolFromSmiles(smi)
        if m is None:
            raise ValueError(f"unparseable SMILES for {name}")
        entries.append({
            "ligand_id": name,
            "smiles": smi,
            "inchi_key": Chem.MolToInchiKey(m),
            "formula": rdMolDescriptors.CalcMolFormula(m),
            "charge": Chem.GetFormalCharge(m),
            "n_atoms_heavy": m.GetNumHeavyAtoms(),
            "aromatic_rings": 0,
            "source": "Liu DOI 10.1039/d1ra07020g LI/LII (from _u405_hpc/build_ligands.py SMILES)",
        })
    # they must be distinct isomers (same formula, different connectivity)
    distinct = entries[0]["inchi_key"] != entries[1]["inchi_key"]
    same_formula = entries[0]["formula"] == entries[1]["formula"]
    results = {
        "wp": "WP011",
        "isomer_pair": entries,
        "distinct_structures": distinct,
        "same_formula": same_formula,
        "note": "LI and LII differ in the placement of the two N-methyl / N-octyl groups on the two amide N atoms (constitutional isomers).",
        "metrics": {"n_pair": 2, "distinct": int(distinct),
                    "same_formula": int(same_formula)},
        "test_results": {"status": "PASS" if distinct and same_formula else "FAIL",
                         "checks": ["rdkit_parse_both", "distinct_inchikey", "same_formula"]},
        "limitations": (
            "Identity verified from SMILES in the repository; original paper "
            "structure drawing not re-checked in this run."
        ),
        "next_action": {"unlocks": ["WP015", "WP057"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("WP011 distinct:", distinct, "formula:", entries[0]["formula"], entries[1]["formula"])


if __name__ == "__main__":
    main()
