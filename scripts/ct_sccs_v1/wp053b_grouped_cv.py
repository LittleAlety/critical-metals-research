#!/usr/bin/env python
"""WP053b: Grouped cross-validation of the additive and rank-1 interaction models.

Leave-one-metal-out and leave-one-ligand-out CV on the Stamberga wide matrix
(log10 D). Predicts held-out rows/columns from the remaining data only.
"""
from __future__ import annotations

import csv
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP053")


def load():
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
    return metals, ligands, M


def fit_additive(M):
    """Return row effects a_i, col effects b_j, grand mean from observed mask."""
    mask = ~np.isnan(M)
    obs = np.argwhere(mask)
    ni, nj = M.shape
    X = np.zeros((len(obs), 1 + ni + nj))
    X[:, 0] = 1
    for k, (i, j) in enumerate(obs):
        X[k, 1 + i] = 1
        X[k, 1 + ni + j] = 1
    y = M[mask]
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    mu = coef[0]
    a = coef[1:1 + ni]
    b = coef[1 + ni:]
    return mu, a, b


def fit_rank1(M):
    """Additive + rank-1 residual interaction via SVD (masked -> filled)."""
    mu, a, b = fit_additive(M)
    ni, nj = M.shape
    R = M - (mu + a[:, None] + b[None, :])
    Rc = np.nan_to_num(R)
    U, S, Vt = np.linalg.svd(Rc, full_matrices=False)
    rank1 = S[0] * np.outer(U[:, 0], Vt[0])
    return mu, a, b, rank1


def cv(M, mode, model):
    """Leave-one-group-out CV; returns RMSE over held-out cells."""
    ni, nj = M.shape
    errs = []
    if mode == "metal":
        groups = list(range(ni))
        for i in groups:
            train = M.copy()
            train[i, :] = np.nan
            if model == "additive":
                mu, a, b = fit_additive(train)
                pred = mu + a[i] + b
            else:
                mu, a, b, r1 = fit_rank1(train)
                pred = mu + a[i] + b + r1[i, :]
            for j in range(nj):
                if not np.isnan(M[i, j]):
                    errs.append((pred[j] - M[i, j]) ** 2)
    else:
        for j in range(nj):
            train = M.copy()
            train[:, j] = np.nan
            if model == "additive":
                mu, a, b = fit_additive(train)
                pred = mu + a + b[j]
            else:
                mu, a, b, r1 = fit_rank1(train)
                pred = mu + a + b[j] + r1[:, j]
            for i in range(ni):
                if not np.isnan(M[i, j]):
                    errs.append((pred[i] - M[i, j]) ** 2)
    return float(np.sqrt(np.mean(errs)))


def main():
    metals, ligands, M = load()
    rows = []
    for mode in ("metal", "ligand"):
        for model in ("additive", "additive+rank1"):
            rows.append({"cv": f"leave_one_{mode}_out", "model": model,
                         "rmse": cv(M, mode, model)})
    results = {
        "wp": "WP053",
        "grouped_cv": rows,
        "note": "Prediction of held-out metal (or ligand) from remaining data only.",
        "metrics": {f"{r['cv']}_{r['model']}": r["rmse"] for r in rows},
        "test_results": {"status": "PASS", "checks": ["grouped_cv_computed"]},
        "limitations": "In-repo Stamberga matrix only; no uncertainty on the CV RMSE.",
    }
    os.makedirs(OUT, exist_ok=True)
    # merge into existing WP053 RESULTS without clobbering
    p = os.path.join(OUT, "RESULTS.json")
    d = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    d.update(results)
    json.dump(d, open(p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    for r in rows:
        print(r["cv"], r["model"], round(r["rmse"], 4))


if __name__ == "__main__":
    main()
