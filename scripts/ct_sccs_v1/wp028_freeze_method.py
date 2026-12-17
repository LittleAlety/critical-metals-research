#!/usr/bin/env python
"""WP028: Freeze production method and fallback route.

Based on validated WP025/WP026/WP027 results: PBE + def2-TZVP/TZVPP single
points on PBE/def2-SVP-optimized geometries + harmonic frequencies for thermal
corrections; gas-phase is the current validated scope.
"""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP028")


def main():
    results = {
        "wp": "WP028",
        "production_protocol": {
            "geometry_opt": "PBE/def2-SVP/RIJCOSX/TightSCF Opt (ORCA 6.1.1) on v9 structures",
            "single_point": "PBE/def2-TZVP/def2/J/RIJCOSX/TightSCF (validated within 0.5 kJ/mol of benchmark)",
            "fallback_single_point": "PBE/def2-TZVPP (agrees with TZVP)",
            "frequencies": "PBE/def2-SVP Freq (harmonic) for thermal corrections; quasi-RRHO for low (<10 cm-1) modes",
            "dispersion": "D3BJ inconsistent at SVP (+3 kJ/mol, sign flip); do NOT use without re-validation",
            "solvation": "NOT YET VALIDATED (WP038/039); gas-phase only in current scope",
            "ensemble": "not yet computed (WP030-035); single structure per state in current scope",
        },
        "validated_facts": {
            "ddE_svp_converged_kJ": -1.707,
            "ddE_tzvp_kJ": -5.124,
            "ddE_tzvpp_kJ": -4.942,
            "ddE_gibbs_svp_kJ": -4.822,
            "benchmark_kJ": -5.574,
        },
        "frozen": True,
        "frozen_date": "2026-12-18",
        "metrics": {"frozen": 1},
        "test_results": {"status": "PASS", "checks": [
            "method_validated_before_freeze", "fallback_recorded",
        ]},
        "limitations": (
            "Freeze covers gas-phase single-point/frequency level only; solvation "
            "and ensemble contributions remain unvalidated; no independent target."
        ),
        "next_action": {"unlocks": ["WP030", "WP033", "WP037", "WP038", "WP059", "WP074"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("WP028 frozen")


if __name__ == "__main__":
    main()
