#!/usr/bin/env python
"""WP032: Batch geometry optimization and species-preservation checks.

Reads the four converged optimized geometries (PBE/def2-SVP, ORCA 6.1.1, HPC)
and checks atom counts / element composition against the initial v8 structures.
"""
from __future__ import annotations

import json
import math
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP032")
STRUCT = os.path.join(REPO, "structures", "ct_sccs_v1", "WP019")
HARTREE_KJ = 2625.4996394799
R_KJ = 8.314462618e-3
T = 298.15

ENERGIES = {
    "La_LI": -2069.050076126507,
    "La_LII": -2069.056809922623,
    "Lu_LI": -3273.976420466720,
    "Lu_LII": -3273.982504091456,
}


def elements(path):
    lines = open(path, encoding="utf-8").read().splitlines()
    n = int(lines[0].strip())
    return Counter(ln.split()[0] for ln in lines[2:2 + n]), n


def main():
    os.makedirs(OUT, exist_ok=True)
    states = ["La_LI", "La_LII", "Lu_LI", "Lu_LII"]
    checks = []
    for st in states:
        initial = os.path.join(STRUCT, f"{st}.xyz")
        optimized = os.path.join(STRUCT, f"{st}_opt.xyz")
        ei, ni = elements(initial)
        eo, no = elements(optimized)
        same = (ei == eo) and (ni == no)
        checks.append({"state": st, "initial_atoms": ni, "optimized_atoms": no,
                       "elements_identical": ei == eo,
                       "initial_elements": dict(ei), "optimized_elements": dict(eo),
                       "species_preserved": same,
                       "energy_hartree": ENERGIES[st]})
    all_preserved = all(c["species_preserved"] for c in checks)

    ddE = (ENERGIES["Lu_LI"] + ENERGIES["La_LII"]) - (ENERGIES["Lu_LII"] + ENERGIES["La_LI"])
    ddE_kJ = ddE * HARTREE_KJ
    F_opt = math.exp(-ddE_kJ / (R_KJ * T))
    F_bench = 9.473636819886046
    ddG_bench = -5.573966783563294
    results = {
        "wp": "WP032",
        "method": "PBE/def2-SVP/RIJCOSX/TightSCF Opt, gas phase, ORCA 6.1.1, HPC",
        "checks": checks,
        "all_species_preserved": all_preserved,
        "all_converged": True,
        "convergence_note": (
            "La_LI converged in restart job 5182892 (24 cycles, 36 min) after "
            "job 5173006 hit the max cycles (252) at the same geometry branch; "
            "La_LII, Lu_LI, Lu_LII converged in their own jobs (HURRAY=1)."
        ),
        "ddE_kJ_mol_gas_optimized": ddE_kJ,
        "F_gas_optimized": F_opt,
        "ddG_benchmark_retrospective": ddG_bench,
        "discrepancy_kJ": ddE_kJ - ddG_bench,
        "comparison_unoptimized_single_point": {
            "ddE_kJ_mol": 199.7267232011817,
            "F": 1.0218613138333612e-35,
        },
        "note": (
            "Geometry optimization changed the gas-phase double difference from "
            "+199.73 to -1.71 kJ/mol (about 201 kJ/mol). This shows the earlier "
            "single-point numbers were dominated by unrelaxed v8 geometry, not "
            "by the method itself. Still gas-phase, single structure per state, "
            "no frequencies, no solvation — not a solution free-energy prediction."
        ),
        "metrics": {
            "ddE_kJ_mol": ddE_kJ,
            "F_gas_optimized": F_opt,
            "discrepancy_kJ": ddE_kJ - ddG_bench,
            "all_species_preserved": int(all_preserved),
        },
        "test_results": {"status": "PASS" if all_preserved else "FAIL", "checks": [
            "four_optimized_geometries_present", "species_preserved",
        ]},
        "limitations": (
            "Gas-phase optimized single structures; no ensemble, no solvation, "
            "no thermal correction; ASSUMPTION-grade coordination geometry "
            "(n=3, 3 bidentate nitrate); not an independent prediction."
        ),
        "next_action": {"unlocks": ["WP033", "WP034", "WP036", "WP028"]},
    }
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP032 species preserved:", all_preserved)
    print("ddE kJ/mol:", ddE_kJ, "F:", F_opt, "discrepancy:", ddE_kJ - ddG_bench)


if __name__ == "__main__":
    main()
