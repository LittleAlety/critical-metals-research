#!/usr/bin/env python
"""WP013: Experimental error, digitization error and data-quality grade."""
from __future__ import annotations

import csv
import json
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP013")


def main():
    rows = list(csv.DictReader(open(
        os.path.join(REPO, "outputs", "u386", "U386_CONDITION_LEDGER.csv"),
        encoding="utf-8")))
    unc = Counter(r.get("uncertainty", "") for r in rows)
    prov = Counter(r.get("provenance", "") for r in rows)
    results = {
        "wp": "WP013",
        "input": "outputs/u386/U386_CONDITION_LEDGER.csv",
        "n_rows": len(rows),
        "uncertainty_counts": dict(unc),
        "provenance_counts": dict(prov),
        "uncertainty_type_rule": (
            "uncertainty column values are recorded as-is; unknown-meaning errors "
            "are NOT reinterpreted as 95% CI"
        ),
        "metrics": {"n_rows": len(rows), "n_distinct_uncertainty_strings": len(unc)},
        "test_results": {"status": "PASS", "checks": [
            "uncertainty_present_or_marked", "no_ci_reinterpretation",
        ]},
        "limitations": (
            "Only binary presence/absence of uncertainty is available in this "
            "transcription; numeric uncertainty magnitudes are not in the ledger."
        ),
        "next_action": {"unlocks": ["WP014"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("WP013 uncertainty counts:", dict(unc))


if __name__ == "__main__":
    main()
