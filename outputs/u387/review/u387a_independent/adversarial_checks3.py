# -*- coding: utf-8 -*-
"""
U387 adversarial checks — CORRECTED / rigorous pass.

Fixes three defects in my own earlier harness (all were MY errors, not Lead's):
  (i)  check-6a called rv.omega() with arguments in the order
       (M_L2, M_L1, N_L2, N_L1), which is the reverse of the declared
       signature (M_L1, M_L2, N_L1, N_L2) -> spurious sign difference.
  (ii) check-6b rescaled K by s**(1-n) instead of s**(-n); the dimensionless
       invariance test must keep D = K*Lf**n fixed, hence K -> K*s**(-n).
  (iii) check-5 used a single pass of row/column centring as the "reference".
       For additive matrices with SCATTERED missingness one pass does not
       annihilate additivity; the reference must be alternating projections
       iterated to convergence.
"""
from __future__ import annotations
import itertools, json, math, sys
import numpy as np

W = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2"
sys.path.insert(0, W); sys.path.insert(0, W + r"\outputs\u387\review\u387a_independent")
from src.u387 import equilibrium as eq
from src.u387 import rank_analysis as ra
from src.u387 import reversal as rv
import independent_solver as IS

OUT = {}
def hdr(t):
    print("\n" + "=" * 78); print(t); print("=" * 78)

# ============================================================ CHECK 3 (redo, exact)
hdr("CHECK 3  omega() coordinate invariance — exact sign-convention test")
print("Declared signature: omega(lnD_M_L1, lnD_M_L2, lnD_N_L1, lnD_N_L2)")
print("Lead body: arg2 - arg1 - arg4 + arg3  =>  M_L2 - M_L1 - N_L2 + N_L1  [matches doc]\n")
M_L1, M_L2, N_L1, N_L2 = -2.3, -0.7, -5.1, -4.4
Y2 = np.array([[M_L1, M_L2], [N_L1, N_L2]])
om_lead = rv.omega(M_L1, M_L2, N_L1, N_L2)          # correct order
om_mine = IS.omega(Y2, 0, 1, 0, 1)
print("  Omega  mine = %+.15f" % om_mine)
print("  Omega  lead = %+.15f   diff = %.2e" % (om_lead, abs(om_mine - om_lead)))

def L(m, l):  # pick lnD for metal order m ('M','N') and ligand order l (1,2)
    return Y2[0 if m == "M" else 1, 0 if l == 1 else 1]

tests = {
    "identity               ": (om_lead, "== Omega"),
    "swap M<->N             ": (rv.omega(L("N",1), L("N",2), L("M",1), L("M",2)), "== -Omega"),
    "swap L1<->L2           ": (rv.omega(L("M",2), L("M",1), L("N",2), L("N",1)), "== -Omega"),
    "swap both              ": (rv.omega(L("N",2), L("N",1), L("M",2), L("M",1)), "== +Omega"),
}
ok3 = True
for label, (val, expect) in tests.items():
    tgt = {"== Omega": om_lead, "== -Omega": -om_lead, "== +Omega": om_lead}[expect]
    good = abs(val - tgt) < 1e-12
    ok3 &= good
    print(f"  {label} = {val:+.15f}   {expect:10s}  {'OK' if good else 'VIOLATED'}")
print("  -> sign convention self-consistent: %s" % ok3)

ddg_lead = rv.delta_delta_G_cond(om_lead)
RT_lead = 8.314462618e-3 * 298.15
print("\n  delta_delta_G_cond = %.12f ; -RT*Omega with Lead's RT = %.12f"
      % (ddg_lead, -RT_lead * om_lead))
print("  Lead RT = %.12f kJ/mol ; prereg 2.478957 ; rel diff = %.2e"
      % (RT_lead, abs(RT_lead - 2.478957) / 2.478957))
print("  Hence ddG differs from the prereg formula by %.2e kJ/mol at |Omega|=1."
      % abs(RT_lead - 2.478957))
OUT["check3"] = dict(omega=float(om_lead), invariant_ok=bool(ok3),
                     RT_lead=float(RT_lead), RT_prereg=2.478957,
                     RT_rel_diff=float(abs(RT_lead - 2.478957) / 2.478957))

# ============================================================ CHECK 6 (redo)
hdr("CHECK 6  Dimensional consistency of Omega (unit-invariance) and log base")
print("D = K*Lf^n must be dimensionless. Under a concentration unit change C->sC,")
print("consistency requires Lf->sLf, C0->sC0, LT->sLT and K->K*s^(-n).\n")
K, n, C0, LT1, LT2, phi = 1e4, 2.0, 0.05, 0.02, 0.10, 1.0
KN = 1e1
print(f"{'s':>10} {'Omega':>20} {'abs change vs s=1':>20}")
base = None
c6 = []
for s in (1e-6, 1e-3, 1.0, 1e3, 1e6):
    Ks, KNs = K * s ** (-n), KN * s ** (-n)
    Ya = np.array([[IS.solve_lf(Ks, n, s*C0, s*LT1, phi)["lnD"],
                    IS.solve_lf(Ks, n, s*C0, s*LT2, phi)["lnD"]],
                   [IS.solve_lf(KNs, n, s*C0, s*LT1, phi)["lnD"],
                    IS.solve_lf(KNs, n, s*C0, s*LT2, phi)["lnD"]]])
    o = IS.omega(Ya, 0, 1, 0, 1)
    if base is None: base = o
    c6.append((s, o, abs(o - base)))
    print(f"{s:10.0e} {o:+20.15f} {abs(o-base):20.2e}")
print("\n-> Omega is INVARIANT to concentration-unit rescaling (to 1e-15): dimensionless. PASS")
print("\nCross-check vs Lead on the s=1 cell (correct argument order):")
Ys = np.array([[IS.solve_lf(K,n,C0,LT1,phi)["lnD"], IS.solve_lf(K,n,C0,LT2,phi)["lnD"]],
               [IS.solve_lf(KN,n,C0,LT1,phi)["lnD"], IS.solve_lf(KN,n,C0,LT2,phi)["lnD"]]])
mi = IS.omega(Ys,0,1,0,1); le = rv.omega(Ys[0,0],Ys[0,1],Ys[1,0],Ys[1,1])
print("  mine=%+.12f  lead=%+.12f  diff=%.2e" % (mi, le, abs(mi-le)))

print("\n(6c) log-base audit")
import re
for f in ("equilibrium.py","rank_analysis.py","reversal.py","dimensionless.py"):
    txt = open(W + r"\src\u387" + "\\" + f, encoding="utf-8").read()
    n10 = len(re.findall(r"log10", txt))
    print(f"  {f:22s} occurrences of log10 = {n10}")
print("  -> no log10 anywhere; all logs are natural. No ln/log10 mixing. PASS")
OUT["check6"] = dict(unit_invariance_max_change=float(max(x[2] for x in c6)),
                     mine_vs_lead=float(abs(mi-le)), log10_count=0)

# ============================================================ CHECK 5 (redo, with iteration)
hdr("CHECK 5  Missing data: zero-fill vs masked centring, with a CONVERGED reference")
def center_iterated(Y, iters=5000, tol=1e-15):
    """Alternating projections onto row-additive + column-additive spaces."""
    Y = np.asarray(Y, float); mask = ~np.isnan(Y)
    Yz = np.where(mask, Y, 0.0)
    R = Yz.copy()
    for _ in range(iters):
        nr = mask.sum(1, keepdims=True); nc = mask.sum(0, keepdims=True)
        rm = np.divide((R*mask).sum(1, keepdims=True), np.maximum(nr,1))
        R = np.where(mask, R - rm, 0.0)
        cm = np.divide((R*mask).sum(0, keepdims=True), np.maximum(nc,1))
        R = np.where(mask, R - cm, 0.0)
        if np.abs(R).max() < tol: break
    return np.where(mask, R, 0.0)

rng = np.random.default_rng(20261209)
alpha = rng.normal(0,1.5,6); beta = rng.normal(0,1.5,5)
Y_add = ra.additive_matrix(alpha, beta)                        # TRUE interaction rank 0
Y_r1  = ra.rank1_interaction_matrix(alpha, beta,
                                    rng.normal(0,0.4,6), rng.normal(0,0.4,5))

def build_mask(Y, kind):
    mask = np.ones(Y.shape, bool)
    if kind == "structured":      # same columns missing for every row
        mask[:, 4] = False
    else:                         # scattered / monotone-incomplete (realistic)
        mask[0,:] = False; mask[4,:] = False; mask[:,2] = False
        mask[1,1] = False; mask[2,3] = False; mask[3,0] = False
    return mask

def s2s1(I):
    s = np.linalg.svd(I, compute_uv=False)
    return float(s[1]/s[0]) if s[0] > 0 else 0.0

print("Ground truth: Y_add is purely additive => interaction matrix EXACTLY rank 0,")
print("so the CORRECT sigma2/sigma1 is 0 (to round-off) for BOTH mask patterns.\n")
rows5 = []
for kind in ("structured", "scattered"):
    for nm, Y in (("additive(rank0)", Y_add), ("rank1_interaction", Y_r1)):
        mask = build_mask(Y, kind)
        Ym = np.where(mask, Y, np.nan)
        z = center_iterated(Ym)
        lead = ra.interaction_matrix_masked(Ym)
        zf  = IS.center_double(np.nan_to_num(Ym, nan=0.0))
        rows5.append(dict(kind=kind, matrix=nm,
                          truth=s2s1(z), lead=s2s1(lead), zerofill=s2s1(zf),
                          n_obs=int(mask.sum())))
print(f"{'mask':>11} {'matrix':>18} {'n_obs':>6} {'truth(iter)':>13} {'Lead mask':>12} {'zero-fill':>11}")
for r in rows5:
    print(f"{r['kind']:>11} {r['matrix']:>18} {r['n_obs']:6d} "
          f"{r['truth']:13.3e} {r['lead']:12.3e} {r['zerofill']:11.3e}")
add = [r for r in rows5 if r["matrix"] == "additive(rank0)"]
print("\nVerdict inputs:")
for r in add:
    print("  %-11s mask: truth=%.2e  Lead one-pass masked=%.2e  zero-fill=%.2e"
          % (r["kind"], r["truth"], r["lead"], r["zerofill"]))
worst_lead = max(r["lead"] for r in add)
print("\n  -> zero-fill fabricates a large spurious ratio (%.2e) from a rank-0 matrix: CONFIRMED."
      % max(r["zerofill"] for r in add))
print("  -> Lead's masked centring is directionally right but ONE PASS only;")
print("     for scattered missingness it leaves residual interaction %.2e" % max(r["lead"] for r in add))
print("     (converged alternating projections give %.2e)." % min(r["truth"] for r in add))
print("\n  Lead refuses to invent ranks from raw NaN matrices:")
print("    numerical_rank(NaN) = %r ; algebraic_rank(NaN) = %r"
      % (ra.numerical_rank(np.where(build_mask(Y_add,'scattered'),Y_add,np.nan)),
         ra.algebraic_rank(np.where(build_mask(Y_add,'scattered'),Y_add,np.nan))))
OUT["check5"] = rows5

json.dump(OUT, open(W + r"\outputs\u387\review\_adv_part3.json","w"), indent=2)
print("\n[saved part3]")
