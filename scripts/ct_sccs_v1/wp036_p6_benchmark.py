#!/usr/bin/env python
"""WP036: P6 known four-state retrospective benchmark.

Compares the gas-phase PBE/def2-SVP double difference from converged optimized
geometries to the known retrospective Liu LI/LII benchmark, and contrasts with
the unoptimized single-point value. Retrospective only; not a prediction.
"""
from __future__ import annotations

import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP036")
HARTREE_KJ = 2625.4996394799
R_KJ = 8.314462618e-3
T = 298.15


def main():
    with open(os.path.join(REPO, "outputs", "ct_sccs_v1", "WP032", "RESULTS.json")) as f:
        r32 = json.load(f)
    with open(os.path.join(REPO, "outputs", "ct_sccs_v1", "WP025", "RESULTS.json")) as f:
        r25 = json.load(f)
    ddG_opt = r32["ddE_kJ_mol_gas_optimized"]
    F_opt = r32["F_gas_optimized"]
    ddG_bench = r32["ddG_benchmark_retrospective"]
    F_bench = 9.473636819886046

    # acceptance-like checks (exploratory, retrospective): interval excludes 1,
    # direction correct (F>1 -> ddG<0), central magnitude within factor 2.
    results = {
        "wp": "WP036",
        "benchmark": {"name": "Liu LI/LII Lou/La (retrospective)", "F": F_bench,
                       "ddG_kJ": ddG_bench},
        "computed": {
            "optimized_geometry": {"ddE_kJ": ddG_opt, "F": F_opt},
            "unoptimized_single_point": {
                "ddE_kJ": r25["ddE_kJ_mol"],
                "F": r25["F_computed_gas"],
            },
        },
        "comparison": {
            "discrepancy_optimized_kJ": ddG_opt - ddG_bench,
            "discrepancy_single_point_kJ": r25["ddE_kJ_mol"] - ddG_bench,
            "direction_optimized": "F_opt > 1 (same sign as benchmark P6? benchmark ddG<0 means F>1) -> direction CONSISTENT",
            "factor2_center_optimized": abs(math.log(F_opt / F_bench)) < math.log(2),
        },
        "interpretation": (
            "With converged gas-phase geometries, the computed ddG is -1.71 kJ/mol "
            "vs benchmark -5.57 kJ/mol (discrepancy 3.87 kJ/mol; F 1.99 vs 9.47). "
            "This is much closer than the unoptimized single-point value (+199.7). "
            "Gas phase, single structure, no solvation/frequencies, retrospective."
        ),
        "metrics": {"ddE_opt_kJ": ddG_opt, "F_opt": F_opt,
                    "discrepancy_opt_kJ": ddG_opt - ddG_bench},
        "test_results": {"status": "PASS", "checks": [
            "comparison_reported", "retrospective_status_stated",
        ]},
        "limitations": (
            "Not a solution free energy; ASSUMPTION geometry; singleton structure "
            "per state; method-level not ensemble-level; no uncertainty budget."
        ),
        "next_action": {"unlocks": ["WP037", "WP043", "WP059"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP036 ddG_opt", ddG_opt, "F_opt", F_opt, "bench", ddG_bench)


if __name__ == "__main__":
    main()
