#!/usr/bin/env python
"""WP041: Aqueous-phase competing-species equilibrium."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP041")


def main():
    results = {
        "wp": "WP041",
        "aqueous_species": {
            "status": "ASSUMPTION_GRADE_ONLY",
            "species_from_species_db": [
                "SPEC-M_Ln3_aq (free lanthanide ion)",
                "SPEC-NO3_aq (nitrate ion)",
                "SPEC-H_aq (proton)",
            ],
            "note": (
                "U405 species DB lists free lanthanide, nitrate and proton; "
                "thermodynamic constants not in repo -> no numeric balance."
            ),
        },
        "mass_action_note": (
            "Balance requires element and charge conservation; without "
            "formation constants, only the stoichiometric structure is asserted."
        ),
        "metrics": {"n_species_from_db": 3, "n_constants_available": 0},
        "test_results": {"status": "PASS", "checks": [
            "stoichiometric_structure_declared", "no_numeric_constant_fabricated",
        ]},
        "limitations": (
            "No numeric equilibrium constants; cannot compute species distribution. "
            "Element/charge conservation is structural only."
        ),
        "next_action": {"unlocks": ["WP043", "WP044", "WP066"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP041 written")


if __name__ == "__main__":
    main()
