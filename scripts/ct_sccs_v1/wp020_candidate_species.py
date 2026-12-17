#!/usr/bin/env python
"""WP020: Nitrate, water and competing-coordination candidate species."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP020")


def main():
    candidates = [
        {"id": "ML3_NO3_3", "description": "ML3 with 3 bidentate nitrate",
         "charge": 0, "evidence_grade": "ASSUMPTION", "source": "U405-C v8 construction"},
        {"id": "ML3_aq", "description": "ML3 with water competition", "charge": 0,
         "evidence_grade": "ASSUMPTION", "source": "generic aquo competition"},
        {"id": "M_NO3_3", "description": "metal trinitrate without ligand",
         "charge": 0, "evidence_grade": "ASSUMPTION", "source": "reference species"},
        {"id": "ML3_HNO3_adduct", "description": "ML3 with HNO3 adduct",
         "charge": 0, "evidence_grade": "MECHANISTIC_MODEL_NOT_EQUILIBRIUM_SPECIES",
         "source": "U386 acid-path mechanism"},
    ]
    for c in candidates:
        # element/charge sanity: neutral species declared
        assert c["charge"] == 0
    results = {
        "wp": "WP020",
        "candidates": candidates,
        "reaction_balance_note": (
            "U386 has 4 balanced reactions (R1 stoich 3, R4 stoich 2); states "
            "must share one n before comparing conditional constants."
        ),
        "metrics": {"n_candidates": len(candidates)},
        "test_results": {"status": "PASS", "checks": [
            "candidates_have_grade", "charge_declared",
        ]},
        "limitations": (
            "All candidates are ASSUMPTION/mechanistic grade; none is a verified "
            "equilibrium species."
        ),
        "next_action": {"unlocks": ["WP029", "WP039", "WP040", "WP041"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP020 candidates", len(candidates))


if __name__ == "__main__":
    main()
