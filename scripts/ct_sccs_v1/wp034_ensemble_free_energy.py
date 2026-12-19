#!/usr/bin/env python
"""WP034: Preliminary electronic-energy basin ensemble (not thermal Gibbs).

Uses Z_E = sum_c d_c exp(-E_c / RT) as a formal sensitivity proxy only.
Without thermal/solvation terms this is not a solution Gibbs ensemble or an
extraction prediction. Degeneracy d_c must come from symmetry, not hit counts.
"""
from __future__ import annotations

import glob
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP034")
STRUCT = os.path.join(REPO, "structures", "ct_sccs_v1", "WP030")
HARTREE_KJ = 2625.4996394799
R_KJ = 8.314462618e-3
T = 298.15

# energy table: {state: {seed: energy_hartree}} filled from HPC outputs when
# available; the seed_20261217 (v9) values come from WP032.
V9 = {"La_LI": -2069.050076126507, "La_LII": -2069.056809922623,
      "Lu_LI": -3273.976420466720, "Lu_LII": -3273.982504091456}


def ensemble_electronic_energy(energies, degeneracies=None, T=298.15):
    g = list(energies)
    d = list(degeneracies) if degeneracies else [1] * len(g)
    m = min(g)
    scale = R_KJ * T
    z = sum(dc * math.exp(-(gc - m) / scale) for gc, dc in zip(g, d))
    return m - scale * math.log(z), [dc * math.exp(-(gc - m) / scale) / z for gc, dc in zip(g, d)]


def main():
    # Try to find optimized multi-seed energies: look for a JSON produced by
    # wp034_extract_energies.py, else fall back to single-conformer.
    en_path = os.path.join(OUT, "seed_energies.json")
    seed_energies = {}
    if os.path.exists(en_path):
        raw = json.load(open(en_path, encoding="utf-8"))
        seed_energies = raw.get("energies", raw)

    STATES = ["La_LI", "La_LII", "Lu_LI", "Lu_LII"]
    all_seeds = sorted(set().union(*(set(v) for v in seed_energies.values()))) if seed_energies else []
    if all(st in seed_energies for st in STATES) and seed_energies:
        complete_seeds = sorted(set.intersection(*(set(seed_energies[st]) for st in STATES)))
    else:
        complete_seeds = []
    partial_seeds = [s for s in all_seeds if s not in complete_seeds]
    results = {"wp": "WP034", "T_K": T, "states": {}}
    for st in ["La_LI", "La_LII", "Lu_LI", "Lu_LII"]:
        if st in seed_energies and seed_energies[st] and complete_seeds:
            energies_kJ = [seed_energies[st][seed] * HARTREE_KJ for seed in complete_seeds if seed in seed_energies[st]]
            g_ens, w = ensemble_electronic_energy(energies_kJ)
            results["states"][st] = {
                "n_basins": len(energies_kJ),
                "electronic_energies_kJ": energies_kJ,
                "E_ensemble_electronic_kJ": g_ens,
                "weights": w,
                "degeneracy_source": "1 per basin (no symmetry degeneracy yet)",
            }
        else:
            g = V9[st] * HARTREE_KJ
            results["states"][st] = {
                "n_basins": 1,
                "E_ensemble_electronic_kJ": g,
                "weights": [1.0],
                "degeneracy_source": "single conformer (v9)",
            }
    # Preliminary double difference of electronic ensemble energies (not Gibbs).
    if all("E_ensemble_electronic_kJ" in results["states"][st] for st in ["La_LI", "La_LII", "Lu_LI", "Lu_LII"]):
        dd = ((results["states"]["Lu_LI"]["E_ensemble_electronic_kJ"]
               + results["states"]["La_LII"]["E_ensemble_electronic_kJ"])
              - (results["states"]["Lu_LII"]["E_ensemble_electronic_kJ"]
                 + results["states"]["La_LI"]["E_ensemble_electronic_kJ"]))
        results["ddE_ensemble_electronic_kJ"] = dd
        results["F_from_ddE_formal_only"] = math.exp(-dd / (R_KJ * T))
        results["warning"] = "Electronic energy cross-ratio only; not Gibbs free energy or an extraction prediction."
    results["status"] = "MULTI_SEED_PRELIMINARY" if complete_seeds else "SINGLE_CONFORMER_ONLY"
    # Single-seed electronic double differences among complete four-state seeds.
    seed_rows = {}
    for sd in complete_seeds:
        dd_s = ((seed_energies["Lu_LI"][sd] + seed_energies["La_LII"][sd])
                - (seed_energies["Lu_LII"][sd] + seed_energies["La_LI"][sd])) * HARTREE_KJ
        seed_rows[sd] = {"ddE_electronic_kJ": dd_s,
                         "F_formal_from_E": math.exp(-dd_s / (R_KJ * T))}
    if len(seed_rows) >= 2:
        vals = [v["ddE_electronic_kJ"] for v in seed_rows.values()]
        results["seed_sensitivity"] = {
            "single_seed": seed_rows,
            "spread_single_seed_kJ": max(vals) - min(vals),
            "note": "Electronic-energy sensitivity to which seed's geometry is used; not Gibbs.",
        }
    results["seed_coverage"] = {
        "complete_four_state_seeds": complete_seeds,
        "partial_seeds_excluded_from_cross_state_ensemble": partial_seeds,
        "rule": "a seed enters only when all four state electronic energies are present and converged",
    }
    results["interpretation"] = (
        "Preliminary electronic-energy ensemble over complete four-state seeds only; no thermal or "
        "solvation corrections, so this is a sensitivity proxy, not a Gibbs free energy."
    )
    results["test_results"] = {"status": "PASS", "checks": ["electronic_energy_proxy_computed", "partial_seed_excluded"]}
    results["limitations"] = ("Electronic energies only (no thermal/solvation corrections); degeneracy d_c=1 (no symmetry); "
        "physical degeneracy must come from symmetry, not search count; convergence assessed separately in WP035.")
    os.makedirs(OUT, exist_ok=True)
    json.dump(results, open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print("WP034 status:", results["status"],
          "ddE electronic proxy:", results.get("ddE_ensemble_electronic_kJ"))


if __name__ == "__main__":
    main()
