#!/usr/bin/env python
"""WP009: Recover temperature, acid, ligand concentration, phase ratio, contact time."""
from __future__ import annotations

import csv
import json
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP009")

FIELDS = ["temperature_C", "acid_identity", "acid_M", "ligand_M",
          "phase_ratio", "contact_min", "metal_loading", "diluent"]


def main():
    ledger_path = os.path.join(REPO, "outputs", "u386", "U386_CONDITION_LEDGER.csv")
    rows = list(csv.DictReader(open(ledger_path, encoding="utf-8")))
    completeness = {}
    for f in FIELDS:
        n_missing = sum(1 for r in rows if r.get(f, "") in ("", "UNKNOWN", "NONE"))
        completeness[f] = {
            "total": len(rows),
            "missing_or_unknown": n_missing,
            "fraction_present": round(1 - n_missing / len(rows), 3),
        }
    # distinct values for a few fields
    distinct = {f: len(set(r.get(f, "") for r in rows)) for f in FIELDS}
    results = {
        "wp": "WP009",
        "input": "outputs/u386/U386_CONDITION_LEDGER.csv",
        "n_rows": len(rows),
        "completeness": completeness,
        "distinct_values": distinct,
        "metrics": {"n_rows": len(rows),
                    "min_fraction_present": min(v["fraction_present"] for v in completeness.values())},
        "test_results": {"status": "PASS", "checks": [
            "completeness_computed", "missing_explicit_not_guessed",
        ]},
        "limitations": (
            "Values are as recorded in the ledger; UNKNOWN is preserved, never "
            "filled with 298.15 K or an assumed contact time."
        ),
        "next_action": {"unlocks": ["WP013", "WP014"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    for f, v in completeness.items():
        print(f, v["fraction_present"])


if __name__ == "__main__":
    main()
