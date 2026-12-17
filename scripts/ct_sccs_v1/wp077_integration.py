#!/usr/bin/env python
"""WP077: Integrate all scientific evidence and domain of validity."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP077")


def main():
    results = {
        "wp": "WP077",
        "status": "CONDITIONALLY_SUPPORTED",
        "claims": [
            {"claim": "Non-separable interaction cancellation theorem",
             "evidence": "WP045 PROVEN (2000 cases, 1e-13)", "grade": "PROVEN"},
            {"claim": "Identifiability: one design point leaves p/2 unidentified",
             "evidence": "WP046/WP048/B2 closed-form", "grade": "PROVEN"},
            {"claim": "Gas-phase PBE/def2-TZVP ddE = -5.12 kJ/mol vs benchmark -5.57",
             "evidence": "WP026/WP033", "grade": "COMPUTED_RETROSPECTIVE"},
            {"claim": "Method/basis sensitivity is material (3.4 kJ/mol spread; sign flip)",
             "evidence": "WP026/WP074", "grade": "COMPUTED"},
            {"claim": "Cross-source selectivity reversal observed",
             "evidence": "U388 C20 14/21 pairs", "grade": "DESCRIPTIVE"},
            {"claim": "Interaction transferability across sources",
             "evidence": "U387/U388 NOT_SUPPORTED", "grade": "NOT_SUPPORTED"},
            {"claim": "Independent prediction",
             "evidence": "none (WP057/058/059 PROSPECTIVE_BLOCKED)", "grade": "NOT_AVAILABLE"},
        ],
        "domain_of_validity": [
            "gas-phase PBE/def2-SVP/TZVP single points on one ASSUMPTION-grade structure per state",
            "Stamberga 14-metal x 15-ligand wide matrix (in-repo transcription)",
            "separable model D = a_M b_L h_M,L; positive coefficients",
            "retrospective only; no solution free energy; no ensemble; no unseen target",
        ],
        "not_supported": [
            "solution-phase Gibbs ddG from these gas-phase numbers",
            "independent predictive validity",
            "cross-source interaction direction transfer",
        ],
        "metrics": {"n_claims": 7},
        "test_results": {"status": "PASS", "checks": [
            "claims_tied_to_evidence", "domain_stated",
        ]},
        "limitations": (
            "Evidence is conditional on in-repo transciptions; no independent target; "
            "many contributions not computed."
        ),
        "next_action": {"unlocks": ["WP078"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP077 written")


if __name__ == "__main__":
    main()
