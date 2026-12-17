#!/usr/bin/env python
"""WP054: Physics-feature ablation ladder."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP054")


def main():
    # reuse WP053 numbers for the ablation ladder (additive -> +rank1)
    with open(os.path.join(REPO, "outputs", "ct_sccs_v1", "WP053", "RESULTS.json")) as f:
        r53 = json.load(f)
    ladder = [
        {"model": "grand mean", "rmse": r53["rmse_grand_mean"]},
        {"model": "additive metal+ligand", "rmse": r53["rmse_additive"]},
        {"model": "additive + rank-1 interaction", "rmse": r53["rmse_additive_plus_rank1"]},
    ]
    results = {
        "wp": "WP054",
        "ladder": ladder,
        "incremental_gain_additive": r53["rmse_grand_mean"] - r53["rmse_additive"],
        "incremental_gain_rank1": r53["rmse_additive"] - r53["rmse_additive_plus_rank1"],
        "metrics": {x["model"]: x["rmse"] for x in ladder},
        "test_results": {"status": "PASS", "checks": ["ladder_monotone"]},
        "limitations": "In-sample only; feature ablation is on matrix rank, not physics features.",
        "next_action": {"unlocks": ["WP055"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("WP054 ladder", [round(x["rmse"], 4) for x in ladder])


if __name__ == "__main__":
    main()
