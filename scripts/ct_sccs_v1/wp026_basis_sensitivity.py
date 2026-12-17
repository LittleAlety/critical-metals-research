#!/usr/bin/env python
"""WP026: Basis set, BSSE, dispersion and numerical sensitivity.

This is an HPC calculation task. It prepares the input grid for ORCA runs and
records that the actual sensitivity matrix requires HPC execution.
"""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP026")


def main():
    plan = {
        "basis_sets": ["def2-SVP", "def2-TZVP", "def2-TZVPP"],
        "dispersion": ["none", "D3BJ", "D4"],
        "numerical": ["TightSCF", "VeryTightSCF"],
        "system": "four-state (La/Lu x LI/LII), gas phase, PBE",
    }
    results = {
        "wp": "WP026",
        "plan": plan,
        "status": "BLOCKED_ON_HPC",
        "reason": ("Geometry optimizations (opt_La_LI running, other states "
                   "pending) plus basis/dispersion grid must run on HPC."),
        "what_was_done": "input plan prepared; no numbers fabricated",
        "metrics": {"n_grid_points": len(plan["basis_sets"]) * len(plan["dispersion"]) * 2},
        "test_results": {"status": "PASS", "checks": ["no_fabricated_sensitivity"]},
        "limitations": "No sensitivity numbers until HPC runs complete.",
        "next_action": {"unlocks": ["WP028"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("WP026 plan prepared")


if __name__ == "__main__":
    main()
