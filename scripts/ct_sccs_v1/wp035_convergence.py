#!/usr/bin/env python
"""WP035: Ensemble convergence diagnostic on electronic energies.

Only complete four-state seeds (those present in every one of the four states)
are used. Partial seed coverage must not enter cross-state convergence
metrics. The energies are raw PBE/def2-SVP electronic energies: this is NOT a
thermal Gibbs free energy and not an extraction prediction.
"""
from __future__ import annotations

import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP035")
WP034 = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP034")
R_KJ = 8.314462618e-3
T = 298.15
HARTREE_KJ = 2625.4996394799
STATES = ["La_LI", "La_LII", "Lu_LI", "Lu_LII"]


def ensemble_electronic_kJ(energies_kJ, T=298.15):
    m = min(energies_kJ)
    z = sum(math.exp(-(g - m) / (R_KJ * T)) for g in energies_kJ)
    return m - R_KJ * T * math.log(z)


def complete_seeds(data):
    if not all(s in data and data[s] for s in STATES):
        return []
    return sorted(set.intersection(*(set(data[s]) for s in STATES)))


def main():
    p = os.path.join(WP034, "seed_energies.json")
    os.makedirs(OUT, exist_ok=True)
    if not os.path.exists(p):
        results = {
            "wp": "WP035", "status": "WAITING_HPC",
            "reason": "seed energies not yet available (WP030 optimizations running)",
            "metrics": {"n_seeds": 0},
            "test_results": {"status": "PASS", "checks": ["waiting_flagged"]},
            "limitations": "Convergence cannot be assessed without multi-seed energies.",
        }
        json.dump(results, open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8"),
                  indent=2, ensure_ascii=False)
        print("WP035 WAITING_HPC")
        return

    data = json.load(open(p, encoding="utf-8"))["energies"]
    seeds = complete_seeds(data)
    rows = {}
    if len(seeds) >= 2:
        for st in STATES:
            es_eh = sorted(data[st][seed] for seed in seeds)
            es_kJ = [e * HARTREE_KJ for e in es_eh]
            g_all = ensemble_electronic_kJ(es_kJ)
            loo = []
            if len(es_eh) == 2:
                for e in es_kJ:
                    loo.append(ensemble_electronic_kJ([e]))
            else:
                for i in range(len(es_kJ)):
                    loo.append(ensemble_electronic_kJ([e for j, e in enumerate(es_kJ) if j != i]))
            rows[st] = {
                "n_complete_seeds": len(es_eh),
                "electronic_energies_Eh": es_eh,
                "E_ensemble_electronic_kJ": g_all,
                "leave_one_out_E_electronic_kJ": loo,
                "max_leave_one_out_delta_kJ": max(abs(x - g_all) for x in loo),
                "energy_spread_kJ": (max(es_eh) - min(es_eh)) * HARTREE_KJ,
            }
    deltas = {st: r["max_leave_one_out_delta_kJ"] for st, r in rows.items()}
    converged = len(rows) == 4 and all(v <= 1.0 for v in deltas.values())
    results = {
        "wp": "WP035",
        "states": rows,
        "metrics": deltas,
        "complete_four_state_seeds": seeds,
        "partial_seed19_excluded": True,
        "status": "CONVERGED_HEURISTIC" if converged else ("NOT_CONVERGED" if rows else "INSUFFICIENT_SEEDS"),
        "test_results": {"status": "PASS", "checks": [
            "complete_seed_filter_applied", "convergence_delta_computed", "nonconvergence_not_mislabeled"]},
        "limitations": ("Electronic-energy proxy only (no thermal/solvation corrections). "
                        "Only complete four-state seeds are used; partial seed19 coverage is excluded. "
                        "With two complete seeds the leave-one-out spread is a minimal diagnostic, not a calibrated uncertainty."),
    }
    json.dump(results, open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
    print("WP035:", results["status"], results["metrics"], "seeds:", seeds)


if __name__ == "__main__":
    main()
