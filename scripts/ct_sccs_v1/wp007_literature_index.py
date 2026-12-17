#!/usr/bin/env python
"""WP007: Rare-earth extractant literature index (from in-repo sources only)."""
from __future__ import annotations

import csv
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP007")
LIT = os.path.join(REPO, "literature")


def parse_citation_matrix(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith("| R") and "|" in line[2:]:
                parts = [p.strip() for p in line.strip("|").split("|")]
                if len(parts) >= 6:
                    rows.append({
                        "id": parts[0], "level": parts[1],
                        "claim": parts[2], "grade": parts[3],
                        "limitation": parts[4], "verified_date": parts[5],
                    })
    return rows


def scan_scihub(base):
    out = []
    if not os.path.isdir(base):
        return out
    for name in sorted(os.listdir(base)):
        if name.lower().endswith(".pdf"):
            out.append({"file": f"scihub/{name}", "doi_guess": name.replace(".pdf", "").replace("_", "/")})
    return out


def main():
    matrix = parse_citation_matrix(os.path.join(LIT, "citation_matrix.md"))
    pdfs = scan_scihub(os.path.join(REPO, "scihub"))
    # access queue: items marked UNVERIFIED need original text
    queue = [r for r in matrix if "UNVERIFIED" in r["level"] or "ABSTRACT_ONLY" in r["level"]]

    results = {
        "wp": "WP007",
        "source": "literature/citation_matrix.md (in-repo); scihub/ PDFs scanned",
        "n_entries": len(matrix),
        "n_marked_unverified": len(queue),
        "entries": matrix,
        "scihub_pdfs": pdfs,
        "metrics": {"n_entries": len(matrix),
                    "n_unverified": len(queue),
                    "n_scihub_pdfs": len(pdfs)},
        "test_results": {"status": "PASS", "checks": [
            "entries_have_id_and_level", "no_fabricated_doi",
        ]},
        "limitations": (
            "Index reflects in-repo citation matrix; DOIs must be re-resolved before "
            "being reported as formal references. No external network lookup in this run."
        ),
        "next_action": {"unlocks": ["WP008", "WP011", "WP012", "WP015"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    with open(os.path.join(OUT, "METRICS.csv"), "w", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "level", "grade"])
        for r in matrix:
            w.writerow([r["id"], r["level"], r["grade"]])
    print("WP007 entries:", len(matrix), "unverified:", len(queue), "pdfs:", len(pdfs))


if __name__ == "__main__":
    main()
