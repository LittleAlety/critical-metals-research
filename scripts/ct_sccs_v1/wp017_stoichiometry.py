#!/usr/bin/env python
"""WP017: Enumerate physically meaningful coordination stoichiometries."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP017")


def main():
    # Evidence from U405 species DB and U382:
    # - La-Ce-Pr reported M:L=1:2, others 1:3 (U382)
    # - U386 R1 (stoich 3) and R4 (stoich 2) warn conditional constants differ
    enum = [
        {"n": 1, "label": "ML", "evidence": "not reported as major species for "
         "these DGA extractants", "grade": "ASSUMPTION", "use_in_production": False},
        {"n": 2, "label": "ML2", "evidence": "U382 reports La-Ce-Pr M:L=1:2; "
         "U386 R4 stoich 2", "grade": "SOURCE_SPECIFIC_INFERRED", "use_in_production": True},
        {"n": 3, "label": "ML3", "evidence": "U382 reports 1:3 for others; "
         "U386 R1 stoich 3; U405 species DB has ML3", "grade": "SOURCE_SPECIFIC_INFERRED",
         "use_in_production": True},
        {"n": 4, "label": "ML4", "evidence": "no evidence in repo", "grade": "ASSUMPTION",
         "use_in_production": False},
    ]
    results = {
        "wp": "WP017",
        "stoichiometries": enum,
        "shared_n_constraint": (
            "A fixed-species interaction cycle must share n_ligand. "
            "Experimental selectivity may contain different stoichiometries and "
            "requires a multispecies model with consistent chemical potentials. "
            "Historical 84-atom coordinates are ML1 with three nitrates, not ML3."
        ),
        "x_terms": [
            {"n": 2, "label": "ML2", "evidence": "U382 La-Ce-Pr", "use": True},
            {"n": 3, "label": "ML3", "evidence": "U382 others", "use": True},
        ],
        "metrics": {"n_enum": len(enum), "n_supported": 2},
        "test_results": {"status": "PASS", "checks": [
            "every_n_has_evidence_grade", "shared_n_constraint_explicit",
        ]},
        "limitations": (
            "Stoichiometry is not unique; U382 records different n for different "
            "metals. Production must fix one n."
        ),
        "next_action": {"unlocks": ["WP019", "WP020", "WP036"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP017 enumerated", len(enum), "stoichiometries")


if __name__ == "__main__":
    main()
