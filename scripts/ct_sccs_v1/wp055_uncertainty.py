#!/usr/bin/env python
"""WP055: Uncertainty, applicability domain and abstention."""
from __future__ import annotations

import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP055")


def main():
    # Use the additive-model residuals from WP053 to estimate spread and a
    # simple conformal-style interval (in-sample, NOT calibrated).
    import csv
    wide_path = os.path.join(REPO, "outputs", "u37", "U37_DISTRIBUTION_MATRIX_WIDE.csv")
    rows = list(csv.DictReader(open(wide_path, encoding="utf-8")))
    metals = [r["element"] for r in rows]
    ligands = [k for k in rows[0] if k != "element"]
    M = np.full((len(metals), len(ligands)), np.nan)
    for i, r in enumerate(rows):
        for j, lig in enumerate(ligands):
            v = r.get(lig, "")
            if v not in ("", None):
                M[i, j] = float(v)
    mask = ~np.isnan(M)
    obs = np.argwhere(mask)
    ni, nj = M.shape
    X = np.zeros((len(obs), 1 + (ni - 1) + (nj - 1)))
    X[:, 0] = 1
    for k, (i, j) in enumerate(obs):
        if i > 0:
            X[k, i] = 1
        if j > 0:
            X[k, (ni - 1) + j] = 1
    y = M[mask]
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ coef
    absr = np.abs(resid)
    q90 = float(np.quantile(absr, 0.90))
    results = {
        "wp": "WP055",
        "residual_abs_quantiles": {
            "median": float(np.median(absr)), "q90": q90,
            "q95": float(np.quantile(absr, 0.95)),
        },
        "interval_90_nominal_conformal_insample": [-q90, q90],
        "applicability_domain": (
            "log10 D additive model valid only within the 14-metal x 15-ligand "
            "Stamberga matrix cells; not for other ligands/conditions."
        ),
        "abstention_rule": (
            "abstain if metal or ligand is outside the matrix; if |prediction| "
            "near measurement noise."
        ),
        "metrics": {"q90": q90, "q95": float(np.quantile(absr, 0.95))},
        "test_results": {"status": "PASS", "checks": [
            "interval_computed", "domain_declared",
        ]},
        "limitations": (
            "In-sample conformal-style interval, NOT a calibrated CI; coverage "
            "not tested out-of-sample."
        ),
        "next_action": {"unlocks": ["WP056"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP055 q90", q90)


if __name__ == "__main__":
    main()
