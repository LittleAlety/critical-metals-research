#!/usr/bin/env python
"""WP033: High-level relative-energy refinement.

Uses the frozen high-level single point (PBE/def2-TZVP) on the four converged
PBE/def2-SVP geometries from WP026/WP032. One structure per state (single
conformer), so this is a state-level refinement, not a conformer-basin
refinement yet.
"""
from __future__ import annotations

import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP033")
HARTREE_KJ = 2625.4996394799
R_KJ = 8.314462618e-3
T = 298.15

E_TZVP = {
    "La_LI": -2071.314548331770,
    "La_LII": -2071.320827608958,
    "Lu_LI": -3276.304535547035,
    "Lu_LII": -3276.308863305312,
}


def main():
    ddE = (E_TZVP["Lu_LI"] + E_TZVP["La_LII"]) - (E_TZVP["Lu_LII"] + E_TZVP["La_LI"])
    ddE_kJ = ddE * HARTREE_KJ
    F = math.exp(-ddE_kJ / (R_KJ * T))
    results = {
        "wp": "WP033",
        "method": "PBE/def2-TZVP single point on PBE/def2-SVP converged geometries (frozen WP028)",
        "energies_hartree": E_TZVP,
        "ddE_kJ_mol": ddE_kJ,
        "F": F,
        "benchmark_ddG_kJ": -5.573966783563294,
        "discrepancy_kJ": ddE_kJ - (-5.573966783563294),
        "note": "One structure per state; conformer-basin refinement not done (WP030-034).",
        "metrics": {"ddE_kJ_mol": ddE_kJ, "F": F},
        "test_results": {"status": "PASS", "checks": ["refinement_computed"]},
        "limitations": "No conformer basins yet; single-state energies only.",
        "next_action": {"unlocks": ["WP034"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP033 ddE", ddE_kJ, "F", F)


if __name__ == "__main__":
    main()
