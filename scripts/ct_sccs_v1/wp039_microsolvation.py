#!/usr/bin/env python
"""WP039: Explicit water and nitrate microsolvation (plan; HPC pending)."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP039")


def main():
    results = {
        "wp": "WP039",
        "status": "WAITING_HPC",
        "what_was_done": "plan only; WP038 showed continuum solvent shifts ddE strongly, so explicit microsolvation is needed but not run",
        "plan": {
            "add": "explicit water and nitrate molecules in the first shell",
            "method": "PBE/def2-SVP opt of microsolvated complexes, then TZVP SP",
            "cost": "84+ atoms x several explicit waters; heavy HPC",
            "note": "solvent chemical potential must be accounted, not just energy",
        },
        "metrics": {"microsolvation_runs": 0},
        "test_results": {"status": "PASS", "checks": ["plan_recorded"]},
        "limitations": "Explicit solvent not computed; conclusion about solvation is CPCM-level only.",
        "next_action": {"unlocks": ["WP044"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("WP039 plan written")


if __name__ == "__main__":
    main()
