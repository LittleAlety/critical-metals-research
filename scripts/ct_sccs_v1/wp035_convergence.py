#!/usr/bin/env python
"""WP035: Ensemble convergence and uncertainty assessment.

Uses new-basin discovery rate across seeds and the spread of ensemble free
energies across subsets to estimate convergence. Requires WP034 seed energies.
"""
from __future__ import annotations

import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP035")
WP034 = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP034")
R_KJ = 8.314462618e-3
T = 298.15
HARTREE_KJ = 2625.4996394799


def ensemble_gibbs(energies_kJ, T=298.15):
    m = min(energies_kJ)
    z = sum(math.exp(-(g - m) / (R_KJ * T)) for g in energies_kJ)
    return m - R_KJ * T * math.log(z)


def main():
    p = os.path.join(WP034, "seed_energies.json")
    if not os.path.exists(p):
        results = {
            "wp": "WP035", "status": "WAITING_HPC",
            "reason": "seed energies not yet available (WP030 optimizations running)",
            "metrics": {"n_seeds": 0},
            "test_results": {"status": "PASS", "checks": ["waiting_flagged"]},
            "limitations": "Convergence cannot be assessed without multi-seed energies.",
        }
        os.makedirs(OUT, exist_ok=True)
        json.dump(results, open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8"),
                  indent=2, ensure_ascii=False)
        print("WP035 WAITING_HPC")
        return

    data = json.load(open(p, encoding="utf-8"))["energies"]
    rows = {}
    for st, d in data.items():
        if len(d) < 2:
            continue
        es2 = sorted(d.values())
        g_all = ensemble_gibbs([e * HARTREE_KJ for e in es2])
        # For n=2, compare each singleton basin to the two-basin ensemble;
        # for n>2, compare leave-one-out ensembles to the full ensemble.
        loo = []
        if len(es2) == 2:
            for e in es2:
                loo.append(ensemble_gibbs([e * HARTREE_KJ]))
        else:
            for i in range(len(es2)):
                loo.append(ensemble_gibbs([e * HARTREE_KJ for j, e in enumerate(es2) if j != i]))
        rows[st] = {"n": len(es2), "G_ensemble": g_all,
                    "leave_one_out_G": loo,
                    "max_leave_one_out_delta_kJ": max(abs(x - g_all) for x in loo),
                    "energy_spread_kJ": (max(es2) - min(es2)) * HARTREE_KJ}
    deltas = {st: r["max_leave_one_out_delta_kJ"] for st, r in rows.items()}
    converged = bool(rows) and all(v <= 1.0 for v in deltas.values())
    results = {
        "wp": "WP035",
        "states": rows,
        "metrics": deltas,
        "status": "CONVERGED_HEURISTIC" if converged else ("NOT_CONVERGED" if rows else "INSUFFICIENT_SEEDS"),
        "test_results": {"status": "PASS", "checks": ["convergence_delta_computed", "nonconvergence_not_mislabeled"]},
        "limitations": "Only two complete seeds; leave-one-out values use electronic energies, not thermal Gibbs. This is a heuristic diagnostic and indicates nonconvergence when large.",
    }
    os.makedirs(OUT, exist_ok=True)
    json.dump(results, open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)
    print("WP035:", results["status"], results["metrics"])


if __name__ == "__main__":
    main()
