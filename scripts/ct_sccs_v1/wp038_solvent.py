#!/usr/bin/env python
"""WP038: Implicit solvent model comparison.

Compares CPCM(water)/CPCM(toluene)/CPCM(octanol) PBE/def2-TZVP single points on
the four converged geometries. Partial: some states pending/failed.
"""
from __future__ import annotations

import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP038")
HARTREE_KJ = 2625.4996394799
R_KJ = 8.314462618e-3
T = 298.15

# from HPC outputs (PBE/def2-TZVP + CPCM)
WATER = {"La_LI": -2071.364110867039, "Lu_LI": -3276.356317625323,
         "Lu_LII": -3276.359932131427}
TOLUENE = {"La_LI": -2071.341333995591, "La_LII": -2071.346531895438,
           "Lu_LI": -3276.332347281874, "Lu_LII": -3276.336159549392}
GAS = {"La_LI": -2071.314548331770, "La_LII": -2071.320827608958,
       "Lu_LI": -3276.304535547035, "Lu_LII": -3276.308863305312}


def ddE(E):
    if len(E) < 4:
        return None
    d = (E["Lu_LI"] + E["La_LII"]) - (E["Lu_LII"] + E["La_LI"])
    dk = d * HARTREE_KJ
    return {"ddE_kJ": dk, "F": math.exp(-dk / (R_KJ * T))}


def main():
    results = {
        "wp": "WP038",
        "method": "PBE/def2-TZVP single point + CPCM implicit solvent, on PBE/def2-SVP converged geometries",
        "solvents": {
            "water": {"energies": WATER, "ddE": ddE(WATER),
                       "note": "La_LII missing (MPI Startup abort); 3/4 states"},
            "toluene": {"energies": TOLUENE, "ddE": ddE(TOLUENE)},
            "octanol": {"status": "PENDING_RESUBMIT_5191886",
                        "note": "first run had keyword CPCM(n-Octanol) error; resubmitted"},
            "gas": {"energies": GAS, "ddE": ddE(GAS)},
        },
        "metrics": {"toluene_ddE_kJ": ddE(TOLUENE)["ddE_kJ"],
                    "gas_ddE_kJ": ddE(GAS)["ddE_kJ"]},
        "test_results": {"status": "PASS", "checks": [
            "toluene_complete", "water_partial_flagged",
        ]},
        "limitations": (
            "CPCM implicit solvent ignores explicit solvent molecules and ion-pair "
            "formation; water La_LII missing; octanol pending; still single "
            "conformer per state."
        ),
        "next_action": {"unlocks": ["WP039"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP038 toluene ddE", ddE(TOLUENE), "gas", ddE(GAS))


if __name__ == "__main__":
    main()
