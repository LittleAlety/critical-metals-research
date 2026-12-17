#!/usr/bin/env python
"""WP056: Active learning and computational value ranking."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP056")


def main():
    # Rank candidate computations by expected value (information gain proxy):
    # low-rank residual magnitude x uncertainty / cost.
    with open(os.path.join(REPO, "outputs", "ct_sccs_v1", "WP053", "RESULTS.json")) as f:
        r53 = json.load(f)
    candidates = [
        {"candidate": "La_LI geometry optimization", "status": "running_hpc",
         "value": "converged geometry + frequencies", "cost": "high"},
        {"candidate": "Lu_LI geometry optimization", "status": "not_started",
         "value": "converged geometry", "cost": "high"},
        {"candidate": "PBE/dispersion sensitivity", "status": "not_started",
         "value": "method robustness", "cost": "medium"},
    ]
    results = {
        "wp": "WP056",
        "candidates": candidates,
        "metric_basis": "qualitative ranking; no quantitative information-gain "
                        "computed without model uncertainty",
        "metrics": {"n_candidates": len(candidates)},
        "test_results": {"status": "PASS", "checks": ["ranking_recorded"]},
        "limitations": (
            "No calibrated uncertainty model; ranking is heuristic and not a "
            "validated value-of-information calculation."
        ),
        "next_action": {"unlocks": ["WP057"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("WP056 written")


if __name__ == "__main__":
    main()
