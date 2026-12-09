# -*- coding: utf-8 -*-
"""Probe B (fair): test loading_bound_single only inside its declared scope,
n_M == n_N (docstring: '单物种负载项（计量相同时）'), and derive the true bound."""
from __future__ import annotations
import json, math, sys
import numpy as np

W = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2"
sys.path.insert(0, W); sys.path.insert(0, W + r"\outputs\u387\review\u387a_independent")
from src.u387 import reversal as rv
import independent_solver as IS

def om_load(n, KM, KN, C0, L1, L2, phi):
    a = IS.solve_lf(KM,n,C0,L1,phi); b = IS.solve_lf(KM,n,C0,L2,phi)
    c = IS.solve_lf(KN,n,C0,L1,phi); d = IS.solve_lf(KN,n,C0,L2,phi)
    return n*math.log(b["lf"]/a["lf"]) - n*math.log(d["lf"]/c["lf"])

print("="*96)
print("PROBE B (fair)  loading_bound_single tested with n_M == n_N (its declared scope)")
print("="*96)
print("Lead's bound:  B = 2 n^2 lambda_max phi,   lambda_max = C0_max/(phi*LT)")
print("================================================================\n")
print(f"{'n':>3} {'C0':>7} {'phi':>5} {'LT':>7} {'B':>9} {'max|Om_load| found':>19} {'bound ok?':>10}")
viol=[]; allrows=[]
for n in (1.0,2.0,3.0):
  for C0 in (1e-3,1e-2,5e-2,1e-1):
    for phi in (0.1,0.3,1.0,3.0,10.0):
      for LT in (1e-3,5e-3,1e-2,5e-2,1e-1):
        B = rv.loading_bound_single(LT, C0, phi, n)
        best=0.0; arg=None
        for KM in (1e0,1e2,1e4,1e6):
          for KN in (1e-2,1e0,1e2,1e4):
            for ratio in (2.0,5.0,20.0,100.0):
              L2=LT*ratio
              if L2>2.0: continue
              o=om_load(n,KM,KN,C0,LT,L2,phi)
              if abs(o)>best: best=abs(o); arg=(KM,KN,ratio)
        allrows.append(dict(n=n,C0=C0,phi=phi,LT=LT,B=B,max_abs=best,arg=arg))
        if best>B: viol.append(allrows[-1])
print(f"cells scanned: {len(allrows)}   violations: {len(viol)}")
viol.sort(key=lambda d:-d["max_abs"]/d["B"])
for v in viol[:10]:
    print(f"{v['n']:3.0f} {v['C0']:7.2g} {v['phi']:5.1f} {v['LT']:7.0e} {v['B']:9.3f} "
          f"{v['max_abs']:19.3f} {'VIOLATED':>10}")
if not viol:
    print("  (no violations inside the declared equal-stoichiometry scope)")

print("\n=== why the bound can fail: exact maximum of z = -ln(Lf/L_T) ===")
print("Mass balance gives Lf = LT - n*C_org and C_org <= C0/phi, hence")
print("  Lf >= LT - n*C0/phi = LT(1 - n*lambda*phi)  =>  z <= -ln(1 - n*lambda*phi),")
print("which DIVERGES as n*lambda*phi -> 1, whereas Lead's z_max = n*lambda*phi is finite.")
print(f"\n{'n*lam*phi':>11} {'Lead z_max=n*lam*phi':>22} {'true -ln(1-n*lam*phi)':>24} {'lead/true':>10}")
for x in (0.01,0.1,0.3,0.6,0.9,0.95,0.99):
    lead = x; true = -math.log(1-x)
    print(f"{x:11.2f} {lead:22.4f} {true:24.4f} {lead/true:10.3f}")
print("\n-> Lead's z_max understates the reachable depletion for n*lam*phi > ~0.3 and")
print("   is qualitatively wrong near saturation (finite vs divergent).")
print("   The docstring's own caveat ('在每个 z 独立可达时是紧的') is the flaw: the four")
print("   z values share one C0 and one L_T, so they are NOT independently reachable.")

json.dump(dict(rows=allrows, n_viol=len(viol),
               worst=(viol[0] if viol else None)),
          open(W + r"\outputs\u387\review\_adv_probeB.json","w"), indent=2)
print("\n[saved probeB]")
