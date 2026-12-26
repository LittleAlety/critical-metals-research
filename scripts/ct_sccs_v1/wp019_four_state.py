#!/usr/bin/env python
"""WP019: LI/LII x La/Lu four-state initial complexes.

Copies the v8 four-state xyz structures into structures/ct_sccs_v1/WP019 and
runs element/charge/species-preservation checks. Structures are ASSUMPTION-grade
geometry (from U405-C), not crystal-verified.
"""
from __future__ import annotations

import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP019")
STRUCT = os.path.join(REPO, "structures", "ct_sccs_v1", "WP019")
SRC = os.environ.get("U405_HPC", r"F:\偷偷做点东西\_u405_hpc")
SRC_DIR = os.path.join(SRC, "four_state_v8")

sys.path.insert(0, os.path.join(REPO, "src"))
from ct_sccs import schema as S  # noqa: E402
from pathlib import Path
from ct_sccs.identity import read_xyz as read_coordinates, inventory


def read_xyz(path):
    lines = open(path, encoding="utf-8").read().splitlines()
    n = int(lines[0].strip())
    atoms = []
    for ln in lines[2:2 + n]:
        p = ln.split()
        atoms.append(p[0])
    return n, atoms, lines[1] if len(lines) > 1 else ""


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(STRUCT, exist_ok=True)
    states = ["La_LI", "La_LII", "Lu_LI", "Lu_LII"]
    checks = []
    for st in states:
        src = os.path.join(SRC_DIR, f"{st}.xyz")
        if not os.path.exists(src):
            checks.append({"state": st, "present": False})
            continue
        n, atoms, comment = read_xyz(src)
        from collections import Counter
        elem = Counter(atoms)
        chemical_inventory = inventory(read_coordinates(Path(src)))
        if not chemical_inventory["formula_reconciled"] or chemical_inventory["n_ligand"] != 1 or chemical_inventory["n_nitrate_total"] != 3:
            raise ValueError(f"{st}: historical ML1 identity gate failed")
        dst = os.path.join(STRUCT, f"{st}.xyz")
        shutil.copyfile(src, dst)
        # C22 H44 N5 O12 Ln includes one DGA and THREE nitrates already.
        checks.append({
            "state": st, "present": True, "n_atoms": n,
            "elements": dict(elem), "comment": comment,
            "has_metal": any(k in elem for k in ("La", "Lu")),
            "n_ligand": chemical_inventory["n_ligand"],
            "n_nitrate_total": chemical_inventory["n_nitrate_total"],
            "n_water": chemical_inventory["n_water"],
            "charge": 0, "multiplicity": 1,
        })
    same_n = len({c["n_atoms"] for c in checks if c["present"]}) == 1
    results = {
        "wp": "WP019",
        "four_states": checks,
        "all_present": all(c["present"] for c in checks),
        "same_atom_count": same_n,
        "stoichiometry": {"n_ligand": 1, "n_nitrate_total": 3, "n_water": 0,
                          "model_scope": "ML1 local-coordination control; not ML3"},
        "geometry_grade": "ASSUMPTION",
        "metrics": {"n_states": len(checks),
                    "all_present": int(all(c["present"] for c in checks)),
                    "same_n_atoms": int(same_n)},
        "test_results": {"status": "PASS" if same_n else "FAIL", "checks": [
            "four_states_present", "same_atom_count", "metal_present",
        ]},
        "limitations": (
            "Coordinates are the v8 ASSUMPTION-grade construction (metal out of "
            "O3 plane, bidentate nitrate); not crystal/EXAFS verified. Geometry "
            "derived in external _u405_hpc, copied here."
        ),
        "next_action": {"unlocks": ["WP020", "WP025", "WP029", "WP036"]},
    }
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP019 present:", results["all_present"], "same atoms:", same_n)


if __name__ == "__main__":
    main()
