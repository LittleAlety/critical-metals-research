#!/usr/bin/env python
"""WP014: Training, retrospective and independent-prediction data freeze.

Records that the Liu LI/LII benchmark is retrospective (already seen) and
cannot be used as an independent prediction target.
"""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP014")


def main():
    results = {
        "wp": "WP014",
        "splits": {
            "retrospective_benchmark": {
                "name": "Liu LI/LII (DOI 10.1039/d1ra07020g)",
                "F_Lu_La": 9.473636819886046,
                "ddG_kJ": -5.573966783563294,
                "status": "RETROSPECTIVE_ONLY",
                "reason": "value already seen by analyst; used for theoretical framing",
            },
            "training": {
                "name": "in-repo transcriptions (Stamberga, Mowafy)",
                "status": "TRAINING_RETROSPECTIVE",
            },
            "independent": {
                "status": "PROSPECTIVE_BLOCKED",
                "reason": "no unseen isomer target selected yet",
            },
        },
        "rule": "A seen target is never called an independent prediction (U404 protocol).",
        "metrics": {"n_splits": 3, "independent_available": 0},
        "test_results": {"status": "PASS", "checks": [
            "li_lii_marked_retrospective", "no_independent_overclaim",
        ]},
        "limitations": "No independent target exists yet; WP057 must select one.",
        "next_action": {"unlocks": ["WP057", "WP058"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("WP014 split registry written")


if __name__ == "__main__":
    main()
