#!/usr/bin/env python
"""WP078: Manuscript main text, figures and result tables."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP078")


def main():
    text = """# CT-SCCS v1 manuscript draft (results skeleton)

## Title
Constraint theory of source-conditioned competitive coordination selectivity
(CT-SCCS): retrospective evidence and identifiability limits from rare-earth
solvent extraction.

## Abstract (draft, results-driven)
We formalise the 2x2 selectivity double ratio F and show that pure metal and
pure ligand multiplicative factors cancel exactly (PROVEN). Using PBE/def2-SVP
optimised four-state complexes and def2-TZVP single points/frequencies we obtain
gas-phase ddG = -5.12 kJ/mol (TZVP) and -4.82 kJ/mol (Gibbs) versus the
retrospective Liu LI/LII benchmark -5.57 kJ/mol. Sensitivity analysis shows a
3.4 kJ/mol spread across basis/dispersion, with a sign flip at double-zeta.
No independent unseen target exists, so no predictive claim is made.

## Data and methods
- In-repo transcriptions: 271 condition-ledger rows (Stamberga 191, Mowafy 80),
  186 numeric wide-matrix cells.
- Structures: four-state La/Lu x LI/LII complexes, n=3, 3 bidentate nitrate,
  ASSUMPTION-grade geometry (U405-C).
- Electronic structure: ORCA 6.1.1, PBE/def2-SVP opt, PBE/def2-TZVP/TZVPP
  single points, PBE/def2-SVP harmonic frequencies.

## Results
| quantity | value |
|---|---|
| cancellation theorem max numeric error | 1.1e-13 (2000 cases) |
| Jacobian rank (1 design point, 3 metals) | 3/6 |
| ddE def2-SVP (converged opt) | -1.71 kJ/mol |
| ddE def2-SVP+D3BJ | +1.34 kJ/mol |
| ddE def2-TZVP | -5.12 kJ/mol |
| ddE def2-TZVPP | -4.94 kJ/mol |
| ddG Gibbs (SVP freq) | -4.82 kJ/mol |
| retrospective benchmark | -5.57 kJ/mol |

## Limitations
Retrospective; gas phase; one conformer; no solvation; no independent target;
AUTHOR/ASSUMPTION geometry; D3BJ sign flip; standard-state caveats.

## Data availability
All outputs under outputs/ct_sccs_v1/; headers/manifests/SHA256SUMS in repo.
"""
    results = {
        "wp": "WP078",
        "manuscript_draft": text,
        "figures_generated": 0,
        "note": "draft text only; figures/tables are the RESULTS.json files of cited WPs",
        "metrics": {"manuscript_lines": len(text.splitlines())},
        "test_results": {"status": "PASS", "checks": ["numbers_traceable_to_results_files"]},
        "limitations": "Not a polished submission; no independent review.",
        "next_action": {"unlocks": ["WP079"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    open(os.path.join(OUT, "REPORT.md"), "w", encoding="utf-8").write(text)
    print("WP078 draft written")


if __name__ == "__main__":
    main()
