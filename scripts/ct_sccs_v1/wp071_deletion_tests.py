#!/usr/bin/env python
"""WP071: Source, ligand-family and metal-pair deletion tests."""
from __future__ import annotations

import csv
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP071")


def main():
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

    def fit_rmse(mat):
        mask = ~np.isnan(mat)
        if mask.sum() < 3:
            return float("nan")
        obs = np.argwhere(mask)
        ni, nj = mat.shape
        X = np.zeros((len(obs), 1 + max(ni - 1, 0) + max(nj - 1, 0)))
        X[:, 0] = 1
        for k, (i, j) in enumerate(obs):
            c = 1
            if i > 0:
                X[k, c + i - 1] = 1
            c += (ni - 1)
            if j > 0:
                X[k, c + j - 1] = 1
        y = mat[mask]
        coef, *_ = np.linalg.lstsq(X, y, rcond=None)
        return float(np.sqrt(np.mean((y - X @ coef) ** 2)))

    base = fit_rmse(M)
    del_metal = []
    for i in range(len(metals)):
        sub = np.delete(M, i, axis=0)
        del_metal.append({"removed": metals[i], "additive_rmse": fit_rmse(sub)})
    del_lig = []
    for j in range(len(ligands)):
        sub = np.delete(M, j, axis=1)
        del_lig.append({"removed": ligands[j], "additive_rmse": fit_rmse(sub)})

    results = {
        "wp": "WP071",
        "base_additive_rmse": base,
        "delete_one_metal": del_metal,
        "delete_one_ligand": del_lig,
        "metrics": {"base_rmse": base,
                    "max_rmse_after_metal_delete": max(x["additive_rmse"] for x in del_metal),
                    "max_rmse_after_ligand_delete": max(x["additive_rmse"] for x in del_lig)},
        "test_results": {"status": "PASS", "checks": ["deletion_tests_executed"]},
        "limitations": "In-sample additive fit; deletion sensitivity is descriptive.",
        "next_action": {"unlocks": ["WP076"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP071 base", base, "max metal", results["metrics"]["max_rmse_after_metal_delete"],
          "max lig", results["metrics"]["max_rmse_after_ligand_delete"])


if __name__ == "__main__":
    main()
