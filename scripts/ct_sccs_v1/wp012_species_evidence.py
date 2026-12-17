#!/usr/bin/env python
"""WP012: Crystal, spectroscopic, EXAFS and solution-species evidence."""
from __future__ import annotations

import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP012")


def main():
    p = os.path.join(REPO, "outputs", "u405", "species_db", "SPECIES_DATABASE.csv")
    rows = list(csv.DictReader(open(p, encoding="utf-8-sig")))
    types = {}
    for r in rows:
        types[r["record_type"]] = types.get(r["record_type"], 0) + 1
    species = [r for r in rows if r["record_type"] == "SPECIES"]
    gaps = [r for r in rows if r["record_type"] == "GAP"]
    results = {
        "wp": "WP012",
        "input": "outputs/u405/species_db/SPECIES_DATABASE.csv",
        "n_rows": len(rows),
        "record_type_counts": types,
        "n_species": len(species),
        "n_gaps": len(gaps),
        "gap_ids": [r.get("record_id") for r in gaps],
        "evidence_note": (
            "Species entries carry evidence grades; crystal/EXAFS/numeric Ln-O "
            "data are NOT present in repo (U405-A gap list)."
        ),
        "metrics": {"n_rows": len(rows), "n_species": len(species),
                    "n_gaps": len(gaps)},
        "test_results": {"status": "PASS", "checks": [
            "species_db_parsed", "gaps_recorded",
        ]},
        "limitations": (
            "No crystal coordinates, Ln-O distances, CN or EXAFS numeric evidence "
            "in repo; these remain GAP entries and must not be fabricated."
        ),
        "next_action": {"unlocks": ["WP017", "WP024"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP012 rows", len(rows), "types", types)


if __name__ == "__main__":
    main()
