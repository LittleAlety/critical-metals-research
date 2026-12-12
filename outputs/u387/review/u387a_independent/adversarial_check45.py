# -*- coding: utf-8 -*-
"""
CHECK 5 (final, absolute-scale reference) + a dedicated probe of the
sigma2/sigma1 criterion near the lambda -> 0 limit that H387-02 targets.

Why absolute scale is mandatory:
  For a truly additive matrix the fitted residual is ~1e-16, so BOTH sigma1 and
  sigma2 are round-off and their RATIO is an arbitrary noise number. Only
  sigma2 normalised by a method-independent scale (||Y_obs||_F) is meaningful.
"""
from __future__ import annotations
import json, sys
import numpy as np

W = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2"
sys.path.insert(0, W); sys.path.insert(0, W + r"\outputs\u387\review\u387a_independent")
from src.u387 import rank_analysis as ra
import independent_solver as IS

def als_additive(Y, iters=20000, tol=1e-16):
    Y = np.asarray(Y, float); mask = ~np.isnan(Y); Yz = np.where(mask, Y, 0.0)
    nr, nc = mask.sum(1), mask.sum(0)
    mu = Yz[mask].mean()
    a = np.zeros(Y.shape[0]); b = np.zeros(Y.shape[1]); prev = None; cur = np.inf
    for _ in range(iters):
        num = ((Yz - mu - b[None, :]) * mask).sum(1)
        a = np.divide(num, nr, out=np.zeros_like(a, float), where=nr > 0)
        num = ((Yz - mu - a[:, None]) * mask).sum(0)
        b = np.divide(num, nc, out=np.zeros_like(b, float), where=nc > 0)
        res = (Yz - mu - a[:, None] - b[None, :]) * mask
        cur = float(np.abs(res).max())
        if prev is not None and abs(prev - cur) < tol: break
        prev = cur
    return np.where(mask, res, 0.0)

def metrics(I, Yobs):
    s = np.linalg.svd(np.asarray(I, float), compute_uv=False)
    sc = float(np.linalg.norm(np.nan_to_num(np.asarray(Yobs, float), nan=0.0)))
    s1 = float(s[0]) if s.size else 0.0
    s2 = float(s[1]) if s.size > 1 else 0.0
    return dict(s1=s1, s2=s2, ratio=(s2/s1 if s1 > 0 else 0.0),
                s2_over_scale=(s2/sc if sc > 0 else 0.0))

rng = np.random.default_rng(20261209)
alpha = rng.normal(0,1.5,6); beta = rng.normal(0,1.5,5)
Y_add = ra.additive_matrix(alpha, beta)
Y_r1  = ra.rank1_interaction_matrix(alpha,beta,rng.normal(0,0.4,6),rng.normal(0,0.4,5))

def mask_of(shape, kind):
    m = np.ones(shape, bool)
    if kind == "structured": m[:,4] = False
    elif kind == "scattered":
        m[0,:]=False; m[4,:]=False; m[:,2]=False; m[1,1]=False; m[2,3]=False; m[3,0]=False
    return m

OUT = {}
print("="*100)
print("CHECK 5 (final)  zero-fill vs masked centring, ABSOLUTE normalisation")
print("="*100)
print("Reference scale = ||Y_obs||_F (method independent).")
print("For the additive truth the CORRECT interaction matrix is identically 0,")
print("so the correct s2/||Y|| is ~1e-16 for EVERY method.\n")
print(f"{'mask':>11} {'matrix':>18} {'method':>12} {'s1':>10} {'s2':>10} {'s2/s1':>9} {'s2/||Y||':>11}")
rows = []
for kind in ("structured","scattered","complete"):
    Yobs = np.where(mask_of(Y_add.shape, kind), Y_add, np.nan)
    sc = float(np.linalg.norm(np.nan_to_num(Yobs, nan=0.0)))
    for nm, Y in (("additive(rank0)", Y_add), ("rank1_interaction", Y_r1)):
        mm = mask_of(Y.shape, kind)
        Yo = np.where(mm, Y, np.nan)
        for meth, I in (("ALS(truth)", als_additive(Yo)),
                        ("Lead masked", ra.interaction_matrix_masked(Yo)),
                        ("zero-fill", IS.center_double(np.nan_to_num(Yo, nan=0.0)))):
            d = metrics(I, Yo)
            rows.append(dict(kind=kind, matrix=nm, method=meth, **d))
            print(f"{kind:>11} {nm:>18} {meth:>12} {d['s1']:10.2e} {d['s2']:10.2e} "
                  f"{d['ratio']:9.2e} {d['s2_over_scale']:11.2e}")
    print()

print("--- verdict table on the ADDITIVE truth (correct s2/||Y|| ~ 1e-16) ---")
print(f"{'mask':>11} {'method':>12} {'s2/||Y||':>12} {'forged?':>9}")
for r in rows:
    if r["matrix"] != "additive(rank0)": continue
    forged = "YES" if r["s2_over_scale"] > 1e-6 else "no"
    print(f"{r['kind']:>11} {r['method']:>12} {r['s2_over_scale']:12.2e} {forged:>9}")
OUT["check5"] = rows

print("\n" + "="*100)
print("CHECK 4b  Does sigma2/sigma1 break down as lambda -> 0 ?  (the regime H387-02 tests)")
print("="*100)
M_narrow = IS.METALS_NARROW
print("Narrow unsaturated grid (phi*D <= 0.1) so saturation cannot mask the effect.")
print(f"{'lambda':>10} {'s1':>12} {'s2':>12} {'s2/s1':>10} {'s2/||Y||':>11} {'verdict':>26}")
probe = []
for lam in (1e-4,1e-6,1e-8,1e-10,1e-12,1e-14,1e-15,1e-16):
    Y,_,_,_ = IS.build(M_narrow, IS.LT_GRID, lam, 1.0)
    d = metrics(IS.center_double(Y), Y)
    # is s1 above double-precision noise floor for this matrix magnitude?
    sc = float(np.linalg.norm(Y))
    noise = sc * 1e-16
    reliable = d["s1"] > 10*noise
    v = "ok" if reliable else "ROUND-OFF DOMINATED"
    probe.append(dict(lam=lam, **d, scale=sc, noise_floor=noise, reliable=bool(reliable)))
    print(f"{lam:10.0e} {d['s1']:12.3e} {d['s2']:12.3e} {d['ratio']:10.4f} "
          f"{d['s2_over_scale']:11.3e} {v:>26}")
print("\n-> below the noise floor sigma1 and sigma2 are both round-off; their RATIO")
print("   stops being a measure of anything, while s2/||Y|| keeps a clean meaning.")
OUT["check4b"] = probe

json.dump(OUT, open(W + r"\outputs\u387\review\_adv_check45.json","w"), indent=2)
print("\n[saved]")
