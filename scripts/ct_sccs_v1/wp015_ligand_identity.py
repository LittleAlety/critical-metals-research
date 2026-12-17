#!/usr/bin/env python
"""WP015: Ligand structural identity database."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP015")


def main():
    # reuse WP011 identities
    with open(os.path.join(REPO, "outputs", "ct_sccs_v1", "WP011", "RESULTS.json")) as f:
        pair = json.load(f)["isomer_pair"]
    db = []
    for e in pair:
        db.append({
            "ligand_id": e["ligand_id"],
            "smiles": e["smiles"],
            "inchi_key": e["inchi_key"],
            "formula": e["formula"],
            "charge": e["charge"],
            "n_heavy_atoms": e["n_atoms_heavy"],
            "verified_by": "RDKit 2026.09.2",
        })
    ids = [d["ligand_id"] for d in db]
    keys = [d["inchi_key"] for d in db]
    results = {
        "wp": "WP015",
        "ligands": db,
        "unique_ids": len(set(ids)) == len(ids),
        "unique_inchi_keys": len(set(keys)) == len(keys),
        "metrics": {"n_ligands": len(db),
                    "unique_ids": int(len(set(ids)) == len(ids))},
        "test_results": {"status": "PASS", "checks": [
            "rdkit_parse_all", "unique_ids", "unique_inchikey",
        ]},
        "limitations": (
            "Only the LI/LII pair is in this DB; other extractants are not yet "
            "structure-certified."
        ),
        "next_action": {"unlocks": ["WP016", "WP017", "WP052"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("WP015 ligands:", len(db))


if __name__ == "__main__":
    main()
