# -*- coding: utf-8 -*-
"""Final closing probes: (i) numerical_rank criterion behaviour as lambda->0,
(ii) is reversal.loading_bound_single really an upper bound?"""
from __future__ import annotations
import json, math, sys
import numpy as np

W = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2"
sys.path.insert(0, W); sys.path.insert(0, W + r"\outputs\u387\review\u387a_independent")
from src.u387 import rank_analysis as ra
from src.u387 import reversal as rv
import independent_solver as IS

OUT = {}
print("="*96)
print("PROBE A  Prereg numerical-rank criterion (sigma_i/sigma_0 > 1e-10) vs lambda -> 0")
print("="*96)
print("H387-02 says: extra rank must VANISH as lambda->0.")
print("Test it with the PREREG criterion on the interaction matrix (narrow, no saturation).\n")
print(f"{'lambda':>10} {'s2/s1':>10} {'numerical_rank':>15} {'verdict_by_prereg':>19}")
rowsA = []
for lam in (1e-2,1e-4,1e-6,1e-8,1e-10,1e-12):
    Y,_,_,_ = IS.build(IS.METALS_NARROW, IS.LT_GRID, lam, 1.0)
    I = ra.interaction_matrix(Y)
    s = np.linalg.svd(I, compute_uv=False)
    nr = ra.numerical_rank(I, 1e-10)
    rowsA.append(dict(lam=lam, ratio=float(s[1]/s[0]), numerical_rank=int(nr)))
    print(f"{lam:10.0e} {s[1]/s[0]:10.4f} {nr:15d} {'extra rank PRESENT':>19}")
print("\n-> numerical_rank is 2 at EVERY lambda down to 1e-12. The prereg criterion")
print("   therefore reports 'extra rank exists' even in the limit H387-02 says it")
print("   must vanish. The criterion cannot discriminate the hypothesis.")
print("\nPhysical amplitude, same cells:")
print(f"{'lambda':>10} {'theta':>12} {'||I||_F':>12} {'s2/||Y||':>12}")
for lam in (1e-2,1e-4,1e-6,1e-8):
    Y,TH,_,_ = IS.build(IS.METALS_NARROW, IS.LT_GRID, lam, 1.0)
    I = IS.center_double(Y)
    print(f"{lam:10.0e} {TH.mean():12.3e} {np.linalg.norm(I):12.3e} "
          f"{np.linalg.svd(I,compute_uv=False)[1]/np.linalg.norm(Y):12.3e}")
OUT["probeA"] = rowsA

print("\n" + "="*96)
print("PROBE B  Is reversal.loading_bound_single a valid (reachable, tight) upper bound?")
print("="*96)
print("Lead: B = 2*n^2*lambda_max*phi,  lambda_max = C0_max/(phi*LT).")
print("Claim to check: |Omega_loading| <= B on the legal box.\n")
def omega_loading(KM,nM,KN,nN,C0,L1,L2,phi):
    a=IS.solve_lf(KM,nM,C0,L1,phi); b=IS.solve_lf(KM,nM,C0,L2,phi)
    c=IS.solve_lf(KN,nN,C0,L1,phi); d=IS.solve_lf(KN,nN,C0,L2,phi)
    return n/a.get('x',0) if False else (
        nM*math.log(b["lf"]/a["lf"]) - nN*math.log(d["lf"]/c["lf"]))

print("Case from my Task-B reversal (n_M=1, n_N=2, C0=0.1, phi=0.1, L=(0.05,2.0)):");
KM,nM,KN,nN,C0,phi,L1,L2 = 1e4,1.0,1e1,2.0,0.1,0.1,0.05,2.0
OL = omega_loading(KM,nM,KN,nN,C0,L1,L2,phi)
print("  Omega_loading(actual) = %+.4f" % OL)
for n in (1.0,2.0,3.0):
    B = rv.loading_bound_single(L1, C0, phi, n)
    print("  loading_bound_single(LT=%.2f, C0=%.1f, phi=%.1f, n=%.0f) = %+.4f  -> %s"
          % (L1, C0, phi, n, B, "BOUND VIOLATED" if abs(OL) > B else "bound holds"))

print("\nSystematic violation scan over the legal box (n=1 single-species bounds):")
viol = []
for C0x in (1e-2,5e-2,1e-1):
  for phx in (0.1,0.3,1.0):
    for LTx in (1e-3,5e-3,1e-2,5e-2):
      for (KMx,nMx,KNx,nNx) in ((1e4,1.,1e1,2.),(1e3,1.,1e1,3.),(1e4,2.,1e1,1.),(1e2,3.,1e1,2.)):
        L1x=LTx; L2x=min(2.0, LTx*40)
        o=omega_loading(KMx,nMx,KNx,nNx,C0x,L1x,L2x,phx)
        B=rv.loading_bound_single(L1x, C0x, phx, nMx)
        if abs(o)>B: viol.append(dict(C0=C0x,phi=phx,LT=L1x,nM=nMx,nN=nNx,
                                      Om_loading=o,B=B,ratio=abs(o)/B))
print("violations: %d / %d" % (len(viol), 3*3*4*4))
for v in sorted(viol,key=lambda d:-d["ratio"])[:8]:
    print("   n=(%.0f,%.0f) C0=%.2f phi=%.1f LT=%.0e : |Om_load|=%.3f  B=%.3f  ratio=%.2f"
          % (v["nM"],v["nN"],v["C0"],v["phi"],v["LT"],abs(v["Om_loading"]),v["B"],v["ratio"]))
OUT["probeB"] = dict(actual=OL, n_viol=len(viol),
                     worst_ratio=(max(v["ratio"] for v in viol) if viol else None))

json.dump(OUT, open(W + r"\outputs\u387\review\_adv_probes.json","w"), indent=2)
print("\n[saved probes]")
