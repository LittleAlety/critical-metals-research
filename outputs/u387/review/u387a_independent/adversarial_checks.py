# -*- coding: utf-8 -*-
"""U387 adversarial checks 1-6 against Lead's code. Reviewer, post-blind phase."""
from __future__ import annotations
import itertools, json, math, sys
import numpy as np

W = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2"
sys.path.insert(0, W)
sys.path.insert(0, W + r"\outputs\u387\review\u387a_independent")

from src.u387 import equilibrium as eq
from src.u387 import rank_analysis as ra
from src.u387 import reversal as rv
import independent_solver as IS

RT_REF = 2.478957
OUT = {}

def hdr(t):
    print("\n" + "=" * 78); print(t); print("=" * 78)

# ---------------------------------------------------------------- CHECK 1
hdr("CHECK 1  Conservation residual at extremes — is it REALLY < 1e-10 ?")
K_vals = [1e-8, 1e-4, 1e0, 1e4, 1e8, 1e12]
C0_vals = [1e-6, 1e-3, 1e-2, 1e-1, 1.0]
LT_vals = [1e-3, 1e-2, 1e-1, 1.0, 2.0]
phi_vals = [0.1, 1.0, 10.0]
n_vals = [1.0, 2.0, 3.0, 4.0]
worst = []
fails = []
ncells = 0
for K, n, C0, LT, phi in itertools.product(K_vals, n_vals, C0_vals, LT_vals, phi_vals):
    ncells += 1
    try:
        s = eq.solve_single(K, n, LT, C0, phi)
    except Exception as e:
        fails.append(("EXC", K, n, C0, LT, phi, repr(e))); continue
    # Lead's own reported residual
    r_lead = eq.mass_balance_residual(s["Lf"], LT, C0, phi, K, n)
    # INDEPENDENT residual recomputed from scratch
    Lf = s["Lf"]; D = K * Lf ** n
    Corg_ind = D * C0 / (1.0 + phi * D)
    r_ind = (Lf + n * Corg_ind - LT) / LT
    rec = dict(K=K, n=n, C0=C0, LT=LT, phi=phi,
               r_lead=abs(r_lead), r_ind=abs(r_ind),
               r_reported=abs(s["residual_normalized"]),
               iters=s["iterations"], Lf=Lf)
    worst.append(rec)
    if abs(r_ind) > 1e-10:
        fails.append(("RESID", rec))
worst.sort(key=lambda d: -d["r_ind"])
print("cells tested: %d   exceptions: %d   residual>1e-10: %d"
      % (ncells, sum(1 for f in fails if f[0] == "EXC"),
         sum(1 for f in fails if f[0] == "RESID")))
print("\nTop-8 worst INDEPENDENT residuals:")
print(f"{'K':>8} {'n':>3} {'C0':>8} {'LT':>7} {'phi':>5} {'|r_lead|':>11} {'|r_indep|':>11} {'iters':>6}")
for d in worst[:8]:
    print(f"{d['K']:8.0e} {d['n']:3.0f} {d['C0']:8.0e} {d['LT']:7.0e} {d['phi']:5.1f} "
          f"{d['r_lead']:11.2e} {d['r_ind']:11.2e} {d['iters']:6d}")
for f in fails[:8]:
    print("  FAIL:", f)
OUT["check1"] = dict(ncells=ncells,
                     n_exceptions=sum(1 for f in fails if f[0] == "EXC"),
                     n_resid_over_1e10=sum(1 for f in fails if f[0] == "RESID"),
                     worst_independent=worst[0]["r_ind"],
                     worst_case={k: worst[0][k] for k in ("K","n","C0","LT","phi")})

# ---------------------------------------------------------------- CHECK 2
hdr("CHECK 2  Boundary behaviour: lambda->0  and  lambda->inf")
print("\n(2a) lambda -> 0 : D -> K*L_T^n   [Lead's dilution_limit_D]")
dev0 = []
for K, n, LT, phi, lam in itertools.product([1e-2,1e0,1e2],[1.0,2.0,3.0],
                                            [1e-2,0.1,1.0],[0.1,1.0,10.0],
                                            [1e-2,1e-4,1e-6,1e-8]):
    C0 = lam * phi * LT
    s = eq.solve_single(K, n, LT, C0, phi)
    pred = eq.dilution_limit_D(K, n, LT)
    dev0.append(abs(s["D"]/pred - 1.0))
print("  max rel.dev D vs dilution_limit_D, lambda<=1e-2 : %.3e  (n=%d cells)"
      % (max(dev0), len(dev0)))
print("  lambda<=1e-6 : %.3e" % max(
    abs(eq.solve_single(K,n,LT,lam*phi*LT,phi)["D"]/(K*LT**n)-1)
    for K,n,LT,phi,lam in itertools.product([1e-2,1e0,1e2],[1.,2.,3.],
        [1e-2,0.1,1.0],[0.1,1.,10.],[1e-6,1e-8])))

print("\n(2b) lambda -> inf : what is the CORRECT C_org limit?")
print("  Theory: Corg = D*C0/(1+phi*D) -> C0/phi as D->inf,")
print("          but ligand supply caps it at L_T/n.  => Corg -> min(L_T/n, C0/phi)")
print(f"\n{'K':>9} {'n':>3} {'C0':>8} {'LT':>6} {'phi':>5} {'Corg_solved':>13} {'LT/n':>10} {'C0/phi':>10} {'min':>10} {'C0/n':>10}")
rows2 = []
for K, n, C0, LT, phi in itertools.product([1e8,1e12],[2.0,3.0],[0.1,1.0,10.0],[0.05,0.5],[0.1,1.0,10.0]):
    s = eq.solve_single(K, n, LT, C0, phi)
    cap = eq.capacity_limit_D(K, n, LT, C0, phi)
    truth = min(LT/n, C0/phi)
    rows2.append(dict(K=K,n=n,C0=C0,LT=LT,phi=phi,Corg=s["Corg"],
                      cap_lead=cap, truth=truth, C0_over_n=C0/n,
                      err=abs(cap - truth)/truth))
for d in rows2[:10]:
    print(f"{d['K']:9.0e} {d['n']:3.0f} {d['C0']:8.1f} {d['LT']:6.2f} {d['phi']:5.1f} "
          f"{d['Corg']:13.6e} {d['LT']/d['n']:10.3e} {d['C0']/d['phi']:10.3e} "
          f"{d['truth']:10.3e} {d['C0_over_n']:10.3e}")
maxcap = max(d["err"] for d in rows2)
print("\n  MAX rel.error of capacity_limit_D vs true min(LT/n, C0/phi): %.3f" % maxcap)
bad = [d for d in rows2 if d["err"] > 1e-6]
print("  cells where capacity_limit_D is wrong: %d / %d" % (len(bad), len(rows2)))
if bad:
    d = bad[0]
    print("  e.g. K=%.0e n=%.0f C0=%.1f LT=%.2f phi=%.1f -> lead=%.4e, truth=%.4e"
          % (d["K"],d["n"],d["C0"],d["LT"],d["phi"],d["cap_lead"],d["truth"]))
OUT["check2"] = dict(dilution_max_dev=float(max(dev0)),
                     capacity_max_rel_err=float(maxcap),
                     capacity_bad_cells=len(bad), capacity_cells=len(rows2))

# ---------------------------------------------------------------- CHECK 3
hdr("CHECK 3  omega() coordinate invariance (sign convention)")
A1, A2, B1, B2 = -2.3, -0.7, -5.1, -4.4   # lnD(M,L1), lnD(M,L2), lnD(N,L1), lnD(N,L2)
def call_omega(AA1,AA2,BB1,BB2):
    return rv.omega(AA1, AA2, BB1, BB2)
base = call_omega(A1,A2,B1,B2)
swapM = call_omega(B1,B2,A1,A2)      # swap metal roles M<->N
swapL = call_omega(A2,A1,B2,B1)      # swap ligand roles L1<->L2
swapBoth = call_omega(B2,B1,A2,A1)
print("  Omega                 = %+.12f" % base)
print("  swap M<->N            = %+.12f   (expected -Omega)  diff=%.2e" % (swapM, abs(swapM+base)))
print("  swap L1<->L2          = %+.12f   (expected -Omega)  diff=%.2e" % (swapL, abs(swapL+base)))
print("  swap both             = %+.12f   (expected +Omega)  diff=%.2e" % (swapBoth, abs(swapBoth-base)))
ok3 = (abs(swapM+base)<1e-12) and (abs(swapL+base)<1e-12) and (abs(swapBoth-base)<1e-12)
print("  -> sign convention self-consistent: %s" % ok3)
print("\n  Cross-check against my independent omega():")
print("    mine=%+.12f  lead=%+.12f  diff=%.2e" % (IS.omega(np.array([[A1,A2],[B1,B2]]),0,1,0,1), base,
      abs(IS.omega(np.array([[A1,A2],[B1,B2]]),0,1,0,1)-base)))
print("\n  RISK: parameters are positional and named lnD_M_L1, lnD_M_L2, lnD_N_L1, lnD_N_L2.")
print("  Verify the *docs* match the body: body = arg2 - arg1 - arg4 + arg3 = M_L2 - M_L1 - N_L2 + N_L1. OK.")
print("  But a caller that passes (M_L2, M_L1, N_L2, N_L1) silently gets -Omega. Name-blind risk.")

# delta_delta_G consistency
ddg_lead = rv.delta_delta_G_cond(base)
ddg_ref = -RT_REF * base
print("\n  delta_delta_G_cond: lead=%+.9f  mine(-2.478957*Om)=%+.9f  diff=%.2e"
      % (ddg_lead, ddg_ref, abs(ddg_lead-ddg_ref)))
R = 8.314462618e-3
print("  RT implied by Lead's R,T = %.9f kJ/mol ; prereg uses %.6f ; diff=%.2e"
      % (R*298.15, RT_REF, abs(R*298.15-RT_REF)))
OUT["check3"] = dict(omega=base, swapM=swapM, swapL=swapL, invariant_ok=bool(ok3),
                     ddg_diff=float(abs(ddg_lead-ddg_ref)),
                     RT_lead=float(R*298.15), RT_prereg=RT_REF)

json.dump(OUT, open(W + r"\outputs\u387\review\_adv_part1.json","w"), indent=2)
print("\n[saved part1]")
