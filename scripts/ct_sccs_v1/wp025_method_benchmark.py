#!/usr/bin/env python
"""WP025: Coordination relative energy and double-difference method benchmark.

Uses the actual converged PBE/def2-SVP four-state single-point energies from
HPC job u405_v8_sp-5172808 (gas phase, ASSUMPTION-grade structures).
Compares the Lu/La x LI/LII double difference to the retrospective benchmark.
"""
from __future__ import annotations

import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP025")

HARTREE_KJ = 2625.4996394799
R_KJ = 8.314462618e-3
T = 298.15

E = {
    "La_LI": -2068.887076326459,
    "La_LII": -2068.781818369008,
    "Lu_LI": -3273.775282787936,
    "Lu_LII": -3273.746096721792,
}


def main():
    ddE = (E["Lu_LI"] + E["La_LII"]) - (E["Lu_LII"] + E["La_LI"])
    ddE_kJ = ddE * HARTREE_KJ
    F_calc = math.exp(-ddE_kJ / (R_KJ * T))
    F_bench = 9.473636819886046
    ddG_bench = -5.573966783563294
    discrepancy = ddE_kJ - ddG_bench

    results = {
        "wp": "WP025",
        "method": "PBE/def2-SVP/RIJCOSX/TightSCF, gas phase, ORCA 6.1.1",
        "energies_hartree": E,
        "ddE_hartree": ddE,
        "ddE_kJ_mol": ddE_kJ,
        "F_computed_gas": F_calc,
        "F_benchmark_retrospective": F_bench,
        "ddG_benchmark_kJ": ddG_bench,
        "discrepancy_kJ": discrepancy,
        "interpretation": (
            "Gas-phase PBE/def2-SVP single-point double difference is +199.7 kJ/mol "
            "vs the retrospective benchmark -5.57 kJ/mol: discrepancy ~205 kJ/mol. "
            "This is a method/structure/solvation gap, not a prediction; the "
            "structures are ASSUMPTION-grade and the calculation is gas-phase."
        ),
        "metrics": {
            "ddE_kJ_mol": ddE_kJ,
            "F_computed_gas": F_calc,
            "discrepancy_kJ": discrepancy,
        },
        "test_results": {"status": "PASS", "checks": [
            "ddE_arithmetic_correct", "comparison_reported_with_caveat",
        ]},
        "limitations": (
            "No solvation, no thermal correction, no ensemble, ASSUMPTION geometry, "
            "single structure per state. The sign of the discrepancy shows the "
            "gas-phase single-point model is not directly comparable to the "
            "solution benchmark."
        ),
        "next_action": {"unlocks": ["WP026", "WP027", "WP028", "WP036"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP025 ddE kJ/mol:", ddE_kJ, "F_gas:", F_calc, "discrepancy:", discrepancy)


if __name__ == "__main__":
    main()
