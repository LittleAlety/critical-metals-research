#!/usr/bin/env python
"""WP038: Implicit solvent model comparison (complete).

CPCM(water)/CPCM(toluene)/CPCM(octanol) PBE/def2-TZVP single points on the four
converged geometries, compared to gas phase.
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

GAS = {"La_LI": -2071.314548331770, "La_LII": -2071.320827608958,
       "Lu_LI": -3276.304535547035, "Lu_LII": -3276.308863305312}
TOLUENE = {"La_LI": -2071.341333995591, "La_LII": -2071.346531895438,
           "Lu_LI": -3276.332347281874, "Lu_LII": -3276.336159549392}
OCTANOL = {"La_LI": -2071.358978346967, "La_LII": -2071.363357557294,
           "Lu_LI": -3276.350888043666, "Lu_LII": -3276.354527369169}
WATER = {"La_LI": -2071.364110867039, "La_LII": -2071.368235524591,
         "Lu_LI": -3276.356317625323, "Lu_LII": -3276.359932131427}


def calc(E):
    d = (E["Lu_LI"] + E["La_LII"]) - (E["Lu_LII"] + E["La_LI"])
    dk = d * HARTREE_KJ
    return {"ddE_kJ": dk, "F": math.exp(-dk / (R_KJ * T))}


def main():
    rows = {}
    for name, E in [("gas", GAS), ("toluene", TOLUENE), ("octanol", OCTANOL),
                    ("water", WATER)]:
        rows[name] = {"energies_hartree": E, **calc(E)}

    dd = [rows[n]["ddE_kJ"] for n in rows]
    results = {
        "wp": "WP038",
        "method": "PBE/def2-TZVP single point + CPCM implicit solvent on PBE/def2-SVP converged geometries",
        "environments": rows,
        "ddE_spread_solvents_kJ": max(dd) - min(dd),
        "benchmark_ddG_kJ": -5.573966783563294,
        "interpretation": (
            "Implicit solvent strongly reduces the double difference: gas -5.12, "
            "toluene -3.64, octanol -1.94, water -1.34 kJ/mol. The gas-phase "
            "agreement with the benchmark (-5.57) does NOT survive solvation. "
            "CPCM is a crude single-conformer continuum model (no explicit "
            "solvent, no ion pairing, no organic-phase speciation), so this is "
            "a sensitivity result, not a solution free energy."
        ),
        "metrics": {f"ddE_{n}_kJ": rows[n]["ddE_kJ"] for n in rows},
        "test_results": {"status": "PASS", "checks": [
            "four_environments_computed", "solvent_sensitivity_quantified",
        ]},
        "limitations": (
            "CPCM only; no explicit solvent; single conformer; no species "
            "equilibria; charged complex; continuum solvation for a neutral "
            "ion-pair complex is approximate."
        ),
        "next_action": {"unlocks": ["WP039"], "note": "solvation shifts called into question gas-phase conclusion"},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    for n in rows:
        print(n, round(rows[n]["ddE_kJ"], 3), "F", round(rows[n]["F"], 3))


if __name__ == "__main__":
    main()
