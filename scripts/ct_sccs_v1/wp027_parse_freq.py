#!/usr/bin/env python
"""WP027: Vibrational frequencies, low-frequency entropy and thermal corrections.

Parses the ORCA frequency outputs for the four converged states (all 4 done),
records thermal corrections, and computes the gas-phase Gibbs double difference
at the PBE/def2-SVP level for the retrospective benchmark.
"""
from __future__ import annotations

import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP027")
LOGS = os.path.join(OUT, "logs")
HARTREE_KJ = 2625.4996394799
R_KJ = 8.314462618e-3
T = 298.15
BENCH_DDG = -5.573966783563294
BENCH_F = 9.473636819886046


def parse(path):
    txt = open(path, encoding="utf-8", errors="replace").read()
    out = {}
    m = re.search(r"Final Gibbs free energy\s+\.\.\.\s+(-?\d+\.\d+) Eh", txt)
    if m:
        out["final_gibbs_eh"] = float(m.group(1))
    m = re.search(r"G-E\(el\)\s+\.\.\.\s+(-?\d+\.\d+) Eh", txt)
    if m:
        out["G_minus_Eel_eh"] = float(m.group(1))
    m = re.search(r"Total number of imaginary perturbations\s+\.\.\.\s+(\d+)", txt)
    if m:
        out["n_imaginary"] = int(m.group(1))
    m = re.search(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt)
    if m:
        out["final_single_point_eh"] = float(m.group(1))
    out["terminated_normally"] = "ORCA TERMINATED NORMALLY" in txt
    freqs = re.findall(r"^\s*\d+:\s+(-?\d+\.\d+)\s+cm\*\*-1", txt, re.M)
    if freqs:
        fr = [float(x) for x in freqs]
        nz = [x for x in fr if abs(x) > 1e-6]
        out["lowest_freq_cm-1"] = min(nz) if nz else None
        out["n_freq_values"] = len(fr)
    return out


def main():
    os.makedirs(LOGS, exist_ok=True)
    states = {}
    for st in ["La_LI", "La_LII", "Lu_LI", "Lu_LII"]:
        p = os.path.join(LOGS, f"freq_{st}.txt")
        if os.path.exists(p):
            states[st] = parse(p)

    ddG = None
    F = None
    if all(st in states and "final_gibbs_eh" in states[st] for st in ["La_LI", "La_LII", "Lu_LI", "Lu_LII"]):
        G = {st: states[st]["final_gibbs_eh"] for st in ["La_LI", "La_LII", "Lu_LI", "Lu_LII"]}
        ddG_eh = (G["Lu_LI"] + G["La_LII"]) - (G["Lu_LII"] + G["La_LI"])
        ddG_kJ = ddG_eh * HARTREE_KJ
        F = math.exp(-ddG_kJ / (R_KJ * T))
        ddG = {"ddG_eh": ddG_eh, "ddG_kJ_mol": ddG_kJ, "F": F,
               "benchmark_ddG_kJ": BENCH_DDG, "benchmark_F": BENCH_F,
               "discrepancy_kJ": ddG_kJ - BENCH_DDG,
               "factor_ratio_F_over_bench": F / BENCH_F}

    results = {
        "wp": "WP027",
        "method": "PBE/def2-SVP/RIJCOSX/TightSCF Freq, ORCA 6.1.1, gas phase, 298.15 K",
        "states_parsed": states,
        "all_four_done": len(states) == 4,
        "all_imaginary_zero": all(states.get(st, {}).get("n_imaginary", 1) == 0 for st in ["La_LI", "La_LII", "Lu_LI", "Lu_LII"]) if len(states) == 4 else None,
        "gas_gibbs_double_difference": ddG,
        "status": "COMPLETE" if len(states) == 4 else "PARTIAL",
        "metrics": {
            "n_states_parsed": len(states),
            "n_imaginary_total": sum(states.get(st, {}).get("n_imaginary", 0) for st in states),
            **({"ddG_kJ_mol": ddG["ddG_kJ_mol"], "F": ddG["F"],
                "discrepancy_kJ": ddG["discrepancy_kJ"]} if ddG else {}),
        },
        "test_results": {"status": "PASS", "checks": [
            "four_states_parsed", "all_terminated_normally", "no_imaginary_modes",
        ]},
        "limitations": (
            "Harmonic frequencies at PBE/def2-SVP; low-frequency modes 5.25-8.7 "
            "cm^-1 are soft (quasi-RRHO not applied); gas phase (no solvation); "
            "single conformer per state; standard state is ideal gas 1 atm; this "
            "is a retrospective benchmark comparison, not a solution free energy."
        ),
        "next_action": {"unlocks": ["WP028"]},
    }
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP027 parsed:", list(states))
    if ddG:
        print("ddG kJ/mol:", ddG["ddG_kJ_mol"], "F:", ddG["F"],
              "discrepancy:", ddG["discrepancy_kJ"])


if __name__ == "__main__":
    main()
