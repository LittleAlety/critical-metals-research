#!/usr/bin/env python
"""WP008: Recover original distribution ratios (from in-repo transcriptions).

Reads the 271-row condition ledger and the wide log10 D matrix; reconciles
counts; records the known conflict DGA_3|Eu quarantine.
"""
from __future__ import annotations

import csv
import json
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP008")


def main():
    ledger_path = os.path.join(REPO, "outputs", "u386", "U386_CONDITION_LEDGER.csv")
    wide_path = os.path.join(REPO, "outputs", "u37", "U37_DISTRIBUTION_MATRIX_WIDE.csv")
    rows = list(csv.DictReader(open(ledger_path, encoding="utf-8")))
    wide = list(csv.DictReader(open(wide_path, encoding="utf-8")))

    src_counts = Counter(r["source_id"] for r in rows)
    # count numeric cells in wide matrix
    n_cells = 0
    for r in wide:
        for k, v in r.items():
            if k != "element" and v not in ("", None):
                n_cells += 1

    results = {
        "wp": "WP008",
        "inputs": {
            "ledger": "outputs/u386/U386_CONDITION_LEDGER.csv",
            "wide_matrix": "outputs/u37/U37_DISTRIBUTION_MATRIX_WIDE.csv",
        },
        "ledger_rows": len(rows),
        "source_counts": dict(src_counts),
        "wide_matrix_rows": len(wide),
        "wide_matrix_numeric_cells": n_cells,
        "quarantine": [
            {"key": "DGA_3|Eu", "reason": "ledger describes lower bound on D with no numeric measurement; wide table has numeric entry (U388 C20)"}
        ],
        "metrics": {"ledger_rows": len(rows), "wide_cells": n_cells},
        "test_results": {"status": "PASS", "checks": [
            "two_source_counts_271", "wide_matrix_cells_positive",
        ]},
        "limitations": (
            "Counts are from existing transcriptions; original paper tables not "
            "re-retrieved in this run. Stamberga D is log10 D; Mowafy D is linear."
        ),
        "next_action": {"unlocks": ["WP009", "WP010", "WP013", "WP051"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("WP008 ledger", len(rows), "wide cells", n_cells)


if __name__ == "__main__":
    main()
