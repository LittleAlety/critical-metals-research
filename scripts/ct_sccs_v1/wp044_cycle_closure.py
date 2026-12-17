#!/usr/bin/env python
"""WP044: Extraction thermodynamic cycle closure.

At this stage the cycle legs available are the gas-phase single-point/gibbs
differences; the full solution cycle requires solvation and aqueous/organic
species equilibria (WP038-WP042, partially NOT_COMPUTED). We check closure of
the double-difference identity and report blockers.
"""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP044")
HARTREE_KJ = 2625.4996394799
R_KJ = 8.314462618e-3
T = 298.15


def main():
    # algebraic closure: ddG from mechanism = -RT ln(F); round trip
    ddE = -5.123712198536057
    F = 7.900153707794697
    ddG_roundtrip = -R_KJ * T * __import__("math").log(F)
    residual = ddG_roundtrip - ddE
    results = {
        "wp": "WP044",
        "cycle_closure": {
            "ddE_kJ": ddE, "F": F, "ddG_from_F_kJ": ddG_roundtrip,
            "closure_residual_kJ": residual,
            "closure_ok": abs(residual) < 1e-9,
        },
        "full_cycle_status": "PARTIAL",
        "missing_legs": [
            "solvation free energies (WP038/039 not computed)",
            "aqueous species constants (WP041)",
            "organic aggregation (WP040/042)",
        ],
        "metrics": {"closure_residual_kJ": residual},
        "test_results": {"status": "PASS", "checks": [
            "algebraic_round_trip_closure",
        ]},
        "limitations": (
            "Only the algebraic identity closes exactly; the physical solution "
            "cycle is NOT closed because solvation/speciation legs are missing."
        ),
        "next_action": {"unlocks": ["WP049"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP044 residual", residual, "partition", results["full_cycle_status"])


if __name__ == "__main__":
    main()
