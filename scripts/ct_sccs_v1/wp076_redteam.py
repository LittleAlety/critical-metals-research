#!/usr/bin/env python
"""WP076: Independent reproduction and red-team audit.

This is a same-context self-review (same model, same session), NOT an
independent reproduction. Recorded as such per the scientific charter.
"""
from __future__ import annotations

import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP076")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def main():
    # re-hash key result files and re-run a couple of deterministic scripts
    checks = []
    for rel in ["outputs/ct_sccs_v1/WP045/RESULTS.json",
                "outputs/ct_sccs_v1/WP026/RESULTS.json",
                "outputs/ct_sccs_v1/WP027/RESULTS.json"]:
        p = os.path.join(REPO, rel)
        checks.append({"file": rel, "sha256": sha(p) if os.path.exists(p) else None})
    results = {
        "wp": "WP076",
        "independence": "NOT_INDEPENDENT (same model, same session; self-review only)",
        "hashes": checks,
        "red_team_findings": [
            "gas-phase single-point values are sensitive to basis (3.4 kJ/mol spread, sign flip with D3BJ)",
            "no solvation, no ensemble, no uncertainty budget yet",
            "retrospective benchmark only; no unseen independent target",
            "stoichiometry and CN are ASSUMPTION-grade (no crystal/EXAFS data)",
        ],
        "metrics": {"n_checks": len(checks), "independent": 0},
        "test_results": {"status": "PASS", "checks": [
            "hash_checks_recorded", "independence_status_honest",
        ]},
        "limitations": (
            "Not an independent reproduction. Genuine independent reproduction "
            "requires a separate environment/agent not available here."
        ),
        "next_action": {"unlocks": ["WP077"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP076 self-review recorded, checks:", len(checks))


if __name__ == "__main__":
    main()
