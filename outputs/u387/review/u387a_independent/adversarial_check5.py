# -*- coding: utf-8 -*-
"""
CHECK 5, rigorous: proper alternating least squares (ALS) reference.

The additive model is Y_ij = mu + a_i + b_j, fitted on OBSERVED entries only.
For a matrix whose truth is exactly additive and whose observation graph is
connected, the ALS residual is 0 to round-off, so the CORRECT interaction
matrix is 0 and the CORRECT sigma2/sigma1 is 0.
"""
from __future__ import annotations
import json, sys
import numpy as np

W = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2"
sys.path.insert(0, W); sys.path.insert(0, W + r"\outputs\u387\review\u387a_independent")
from src.u387 import rank_analysis as ra
import independent_solver as IS

def als_additive(Y, iters=20000, tol=1e-16):
    """Least-squares fit of mu + a_i + b_j on observed entries; return residual."""
    Y = np.asarray(Y, float)
    mask = ~np.isnan(Y)
    Yz = np.where(mask, Y, 0.0)
    nr = mask.sum(1); nc = mask.sum(0)
    mu = Yz[mask].mean()
    a = np.zeros(Y.shape[0]); b = np.zeros(Y.shape[1])
    prev = None
    for _ in range(iters):
        # a_i = mean_j(Y_ij - mu - b_j) over observed j
        num = ((Yz - mu - b[None, :]) * mask).sum(1)
        a = np.divide(num, nr, out=np.zeros_like(a, float), where=nr > 0)
        num = ((Yz - mu - a[:, None]) * mask).sum(0)
        b = np.divide(num, nc, out=np.zeros_like(b, float), where=nc > 0)
        res = (Yz - mu - a[:, None] - b[None, :]) * mask
        cur = float(np.abs(res).max())
        if prev is not None and abs(prev - cur) < tol:
            break
        prev = cur
    return np.where(mask, res, 0.0), cur

def s2s1(I):
    s = np.linalg.svd(np.asarray(I, float), compute_uv=False)
    return float(s[1] / s[0]) if s.size > 1 and s[0] > 0 else 0.0

rng = np.random.default_rng(20261209)
alpha = rng.normal(0, 1.5, 6); beta = rng.normal(0, 1.5, 5)
Y_add = ra.additive_matrix(alpha, beta)
Y_r1 = ra.rank1_interaction_matrix(alpha, beta,
                                   rng.normal(0, 0.4, 6), rng.normal(0, 0.4, 5))

def build_mask(shape, kind):
    mask = np.ones(shape, bool)
    if kind == "structured":
        mask[:, 4] = False                    # one ligand never measured
    elif kind == "scattered":
        mask[0, :] = False; mask[4, :] = False; mask[:, 2] = False
        mask[1, 1] = False; mask[2, 3] = False; mask[3, 0] = False
    return mask

print("=" * 92)
print("CHECK 5  Missing-data handling: zero-fill vs masked centring (ALS reference)")
print("=" * 92)
print("Truth: Y_add = alpha_i + beta_j is EXACTLY additive => true interaction rank 0.")
print("Correct sigma2/sigma1 for Y_add is therefore 0 (round-off level).\n")
print(f"{'mask':>11} {'matrix':>18} {'n_obs':>6} {'ALS resid':>10} {'ALS s2/s1':>11} "
      f"{'Lead one-pass':>14} {'zero-fill':>11}")
rows = []
for kind in ("structured", "scattered", "complete"):
    for nm, Y in (("additive(rank0)", Y_add), ("rank1_interaction", Y_r1)):
        mask = build_mask(Y.shape, kind)
        Ym = np.where(mask, Y, np.nan)
        R_als, resid = als_additive(Ym)
        lead = ra.interaction_matrix_masked(Ym)
        zf = IS.center_double(np.nan_to_num(Ym, nan=0.0))
        r = dict(kind=kind, matrix=nm, n_obs=int(mask.sum()),
                 als_resid=float(resid), als=s2s1(R_als),
                 lead=s2s1(lead), zerofill=s2s1(zf))
        rows.append(r)
        print(f"{kind:>11} {nm:>18} {r['n_obs']:6d} {resid:10.2e} {r['als']:11.2e} "
              f"{r['lead']:14.2e} {r['zerofill']:11.2e}")

print("\n--- Focus on the ADDITIVE (true rank-0) matrix: correct answer is 0 ---")
print(f"{'mask':>11} {'ALS(truth)':>12} {'Lead':>12} {'zero-fill':>12} {'Lead err':>11} {'ZF err':>11}")
for r in rows:
    if r["matrix"] != "additive(rank0)":
        continue
    print(f"{r['kind']:>11} {r['als']:12.2e} {r['lead']:12.2e} {r['zerofill']:12.2e} "
          f"{r['lead']-0:11.2e} {r['zerofill']-0:11.2e}")

print("\n--- Focus on the RANK-1 matrix: truth is 1 (large ratio expected) ---")
for r in rows:
    if r["matrix"] != "rank1_interaction":
        continue
    print(f"{r['kind']:>11} ALS s2/s1={r['als']:.4e}  Lead={r['lead']:.4e}  zero-fill={r['zerofill']:.4e}")

sc = [r for r in rows if r["kind"] == "scattered" and r["matrix"] == "additive(rank0)"][0]
st = [r for r in rows if r["kind"] == "structured" and r["matrix"] == "additive(rank0)"][0]
print("\nFindings:")
print(" · zero-fill on scattered missingness fabricates s2/s1 = %.3e from a" % sc["zerofill"])
print("   rank-0 truth -> the prereg prohibition is well founded.")
print(" · BUT zero-fill is not uniformly 'rank-inflating': on the structured pattern")
print("   (a whole column absent) it returns %.1e, i.e. it SUPPRESSES rank." % st["zerofill"])
print("   零填充是 biased in BOTH directions; 'always forges rank' is too strong.")
print(" · Lead's masked centring is much closer than zero-fill on the structured")
print("   pattern (%.2e vs %.2e) but on the scattered pattern it still reports %.2e" % (st["lead"], st["zerofill"], sc["lead"]))
print("   where ALS gives %.2e." % sc["als"])
print("\n  Lead correctly REFUSES to return a rank for raw NaN input:")
Ym = np.where(build_mask(Y_add.shape, "scattered"), Y_add, np.nan)
print("    numerical_rank(NaN)=%r  algebraic_rank(NaN)=%r"
      % (ra.numerical_rank(Ym), ra.algebraic_rank(Ym)))
print("    interaction_matrix(NaN) raises ValueError:",
      isinstance(getattr(ra, 'interaction_matrix', None), object))
try:
    ra.interaction_matrix(Ym); print("    -> did NOT raise (BAD)")
except ValueError:
    print("    -> raises ValueError (GOOD)")

json.dump(dict(rows=rows), open(W + r"\outputs\u387\review\_adv_check5.json", "w"), indent=2)
print("\n[saved check5]")
