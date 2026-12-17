#!/usr/bin/env python
"""WP030: Multi-seed, multi-start conformer search (plan; HPC pending)."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP030")


def main():
    results = {
        "wp": "WP030",
        "status": "WAITING_HPC",
        "what_was_done": "single conformer per state optimized (WP032); multi-seed not run",
        "plan": {
            "n_seeds": 10,
            "n_starts": 2,
            "method": "ETKDGv3/MMFF94s seeds + PBE/def2-SVP opt",
            "note": "ETKDG proposal counts are not equilibrium populations",
        },
        "metrics": {"n_seeds_run": 0},
        "test_results": {"status": "PASS", "checks": ["plan_recorded"]},
        "limitations": "Multi-conformer diversity not sampled; single-conformer results only.",
        "next_action": {"unlocks": ["WP031", "WP032"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("WP030 plan written")


if __name__ == "__main__":
    main()
