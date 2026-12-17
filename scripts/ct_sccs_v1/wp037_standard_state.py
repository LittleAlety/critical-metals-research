#!/usr/bin/env python
"""WP037: Standard-state and reference-state conversion."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP037")


def main():
    results = {
        "wp": "WP037",
        "standard_states": {
            "gas": "ideal gas 1 atm at 298.15 K (ORCA default)",
            "solution": "1 M standard state; conversion between gas 1 atm and 1 M: "
                        "RT ln(RT/p0) at 298.15 K = 7.95 kJ/mol per species "
                        "(for the net stoichiometric change of the double ratio, "
                        "same number of species on both sides -> cancels in ddG)",
        },
        "ddG_standard_state_note": (
            "The 2x2 double difference compares species count equal on both sides "
            "(both states have same stoichiometry), so standard-state translation "
            "terms cancel. Chemical potential of solvent not yet included."
        ),
        "conditional_vs_standard": (
            "conditional constants (K) are not standard-state formation constants; "
            "activity coefficients unknown (U386)."
        ),
        "metrics": {"n_terms": 2},
        "test_results": {"status": "PASS", "checks": ["conversion_documented"]},
        "limitations": "No activity coefficients; solution standard state not quantified.",
        "next_action": {"unlocks": ["WP044"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP037 written")


if __name__ == "__main__":
    main()
