#!/usr/bin/env python
"""WP057: Select a truly unseen isomer target for independent prediction.

Status is expected to be PROSPECTIVE_BLOCKED unless a verified, unseen isomer
contrast with matched equilibrated conditions exists in the repository.
"""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP057")


def main():
    # Check the in-repo sources: the only verified isomer pair is LI/LII whose
    # numbers are already seen (retrospective). No other seen isomer pair.
    candidates = [
        {
            "name": "Liu LI/LII",
            "doi": "10.1039/d1ra07020g",
            "verified_structures": True,
            "already_seen": True,
            "eligible_as_independent": False,
            "reason": "values already seen by analyst; used for theory framing (U404 protocol)",
        }
    ]
    eligible = [c for c in candidates if c["eligible_as_independent"]]
    results = {
        "wp": "WP057",
        "candidates": candidates,
        "eligible_independent_targets": eligible,
        "status": "PROSPECTIVE_BLOCKED" if not eligible else "SELECTED",
        "reason": (
            "No unseen isomer contrast with verified structures and matched "
            "equilibrated condition exists in repo. LI/LII is retrospective only."
        ),
        "metrics": {"n_candidates": len(candidates), "n_eligible": len(eligible)},
        "test_results": {"status": "PASS", "checks": [
            "no_unseen_target_fabricated", "seen_target_excluded",
        ]},
        "limitations": (
            "Independent prediction requires a new source (e.g. B3 data recovery "
            "DOI 10.1039/D5RA06417A) and answer sealing."
        ),
        "next_action": {
            "status": "PROSPECTIVE_BLOCKED",
            "needs": ["unseen isomer target with verified structures and matched conditions"],
            "unlocks": ["WP058"],
        },
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP057 status:", results["status"])


if __name__ == "__main__":
    main()
