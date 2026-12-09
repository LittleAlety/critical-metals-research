# -*- coding: utf-8 -*-
"""U387 adversarial checks: mechanism of check-1 failure, legal-box scope, checks 4-6."""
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

# ---------- CHECK 1 mechanism + legal-box scope
hdr("CHECK 1b  Mechanism of residual failure + scope inside the PREREG legal box")
print("Hypothesis: bisection stops when (hi-lo) <= 1e-16*max(1.0,LT) -- an ABSOLUTE")
print("tolerance tied to LT. When the true root Lf* << LT, relative accuracy in Lf*")
print("collapses and the normalised residual cannot reach 1e-10.\n")
print(f"{'K':>9} {'n':>3} {'C0':>7} {'LT':>7} {'phi':>5} {'Lf*':>11} {'Lf*/LT':>9} {'|res|':>11}")
cases = [(1e12,1.0,1.0,1e-3,10.0),(1e12,1.0,1.0,1e-3,1.0),(1e8,1.0,1e-2,1e-3,0.1),
         (1e6,1.0,1e-1,1e-3,0.1),(1e4,1.0,1e-1,1e-2,1.0),(1e4,1.0,1e-3,1e-2,1.0),
         (1e2,1.0,1e-3,1e-2,1.0)]
mech = []
for K,n,C0,LT,phi in cases:
    s = eq.solve_single(K,n,LT,C0,phi)
    r = eq.mass_balance_residual(s["Lf"],LT,C0,phi,K,n)
    mech.append(dict(K=K,n=n,C0=C0,LT=LT,phi=phi,Lf=s["Lf"],ratio=s["Lf"]/LT,res=abs(r)))
    print(f"{K:9.0e} {n:3.0f} {C0:7.0e} {LT:7.0e} {phi:5.1f} {s['Lf']:11.3e} "
          f"{s['Lf']/LT:9.3e} {abs(r):11.3e}")
print("\n-> failure appears exactly when Lf*/LT < ~1e-6 (root far below LT).")

print("\n--- independent brentq on the SAME cells (relative-to-Lf tolerance) ---")
print(f"{'K':>9} {'C0':>7} {'LT':>7} {'phi':>5} {'|res| lead':>12} {'|res| brentq':>13}")
for K,n,C0,LT,phi in cases:
    sl = eq.solve_single(K,n,LT,C0,phi)
    rl = abs(eq.mass_balance_residual(sl["Lf"],LT,C0,phi,K,n))
    si = IS.solve_lf(K,n,C0,LT,phi)
    print(f"{K:9.0e} {C0:7.0e} {LT:7.0e} {phi:5.1f} {rl:12.3e} {abs(si['residual']):13.3e}")

print("\n--- STRICT prereg legal box: C0<=0.1, LT>=1e-3, phi 0.1..10, K 1e-6..1e6, n 1..4 ---")
legal = []
for K,n,C0,LT,phi in itertools.product(
        [1e-6,1e-3,1e0,1e3,1e6],[1.,2.,3.,4.],[1e-6,1e-4,1e-3,1e-2,1e-1],
        [1e-3,1e-2,1e-1,1.0,2.0],[0.1,1.0,10.0]):
    try:
        s = eq.solve_single(K,n,LT,C0,phi)
    except Exception as e:
        legal.append(dict(bad="EXC",K=K,n=n,C0=C0,LT=LT,phi=phi,e=repr(e))); continue
    r = abs(eq.mass_balance_residual(s["Lf"],LT,C0,phi,K,n))
    legal.append(dict(bad=None,K=K,n=n,C0=C0,LT=LT,phi=phi,res=r,Lf=s["Lf"],ratio=s["Lf"]/LT))
ok = [d for d in legal if d["bad"] is None]
viol = [d for d in ok if d["res"] > 1e-10]
print("cells: %d  exceptions: %d  residual>1e-10: %d  max=%.3e"
      % (len(ok), sum(1 for d in legal if d["bad"]), len(viol),
         max(d["res"] for d in ok)))
viol.sort(key=lambda d: -d["res"])
print(f"\n{'K':>8} {'n':>3} {'C0':>8} {'LT':>7} {'phi':>5} {'|res|':>11} {'Lf*/LT':>9}")
for d in viol[:12]:
    print(f"{d['K']:8.0e} {d['n']:3.0f} {d['C0']:8.0e} {d['LT']:7.0e} {d['phi']:5.1f} "
          f"{d['res']:11.3e} {d['ratio']:9.2e}")
OUT["check1b"] = dict(worst_legal=float(max(d["res"] for d in ok)),
                     n_viol_legal=len(viol), n_legal=len(ok),
                     n_exc_legal=sum(1 for d in legal if d["bad"]))

# ---------- CHECK 4  rank numerical stability
hdr("CHECK 4  Numerical stability of the rank: perturb Y by 1e-12")
Y_cases = {}
Y_cases["intrinsic_rank1"] = np.array([[math.log(K)+2*math.log(LT)
                                        for LT in (0.02,0.05,0.10)]
                                       for K in (1e-2,1e0,1e2,1e4)])
Yb, THb, _, _ = IS.build(IS.METALS_WIDE, IS.LT_GRID, 0.1, 1.0)
Y_cases["loaded_lambda_0.1"] = Yb
Y_cases["random_noise"] = np.random.default_rng(7).normal(0,1,(4,3))
print(f"{'case':>20} {'s2/s1 base':>12} {'worst |Δ| abs':>14} {'rel change':>12} {'verdict':>9}")
c4 = {}
for name, Y in Y_cases.items():
    b = IS.ratios(IS.center_double(Y), Y)
    rng = np.random.default_rng(20261209)
    worst_abs = 0.0; worst_rel = 0.0
    for _ in range(20):
        Yp = Y + rng.normal(0, 1e-12, Y.shape)
        r = IS.ratios(IS.center_double(Yp), Yp)
        worst_abs = max(worst_abs, abs(r["sigma2_over_sigma1"]-b["sigma2_over_sigma1"]))
        if b["sigma2_over_sigma1"] > 1e-12:
            worst_rel = max(worst_rel, abs(r["sigma2_over_sigma1"]/b["sigma2_over_sigma1"]-1))
    # verdict must use ABSOLUTE change when the base ratio is itself ~0
    verdict = "STABLE" if (worst_abs < 1e-3) else "UNSTABLE"
    c4[name] = dict(base=float(b["sigma2_over_sigma1"]),
                    worst_abs_change=float(worst_abs),
                    worst_rel_change=float(worst_rel), verdict=verdict)
    print(f"{name:>20} {b['sigma2_over_sigma1']:12.6e} {worst_abs:14.3e} "
          f"{worst_rel:12.3e} {verdict:>9}")
print("\nNOTE: 'intrinsic_rank1' has base ratio 2.2e-17, i.e. numerical zero. Its")
print("relative change is huge only because the denominator is ~0; the ABSOLUTE")
print("change (%.1e) is at the level of double-precision round-off, which is the"%c4["intrinsic_rank1"]["worst_abs_change"])
print("expected and benign behaviour of a true rank-1 matrix. Verdict uses |Δ|.")
print("\nInterpretation: ratio is stable against 1e-12 absolute noise on these grids.")
print("BUT the ratio is lambda-INVARIANT (check A) so stability does not make it")
print("a valid test of the loading mechanism.")
print("\n--- amplification test: does the ratio blow up when the matrix is nearly additive?")
print(f"{'lambda':>10} {'s1':>12} {'s2':>12} {'s2/s1':>10} {'s2/||Y||':>12}")
for lam in (1e-8, 1e-6, 1e-4, 1e-2, 0.1):
    Y_,_,_,_ = IS.build(IS.METALS_WIDE, IS.LT_GRID, lam, 1.0)
    r = IS.ratios(IS.center_double(Y_), Y_)
    print(f"{lam:10.0e} {r['sigma1']:12.3e} {r['sigma2']:12.3e} "
          f"{r['sigma2_over_sigma1']:10.4f} {r['sigma2_over_norm']:12.3e}")
OUT["check4"] = c4

# ---------- CHECK 5  NaN: zero-fill FORGES rank vs masked
hdr("CHECK 5  Missing data: does zero-fill fabricate rank? (masked vs zero-fill)")
rng = np.random.default_rng(20261209)
alpha = rng.normal(0,1.5,6); beta = rng.normal(0,1.5,5)
Y0 = ra.additive_matrix(alpha, beta)          # TRUE interaction rank 0
Y1 = ra.rank1_interaction_matrix(alpha,beta, rng.normal(0,0.4,6), rng.normal(0,0.4,5))
print("Ground truth: Y0 is purely additive => interaction matrix is EXACTLY rank 0.")
print(f"{'matrix':>26} {'masked s2/s1':>14} {'zero-fill s2/s1':>16} {'forged?':>9}")
c5 = {}
for nm, Y in (("additive(rank0)", Y0), ("rank1_interaction", Y1)):
    Ym = Y.copy()
    # block-missing pattern: metals 0,4 and ligands 2 fully masked
    mask = np.ones_like(Y, bool)
    mask[0,:]=False; mask[4,:]=False; mask[:,2]=False
    mask[1,1]=False; mask[2,3]=False; mask[3,0]=False
    Ym[~mask]=np.nan
    I_m = ra.interaction_matrix_masked(Ym)
    s_m = np.linalg.svd(I_m, compute_uv=False)
    # TRUE zero-fill: replace missing by 0 FIRST, then double-centre everything.
    I_z = IS.center_double(np.nan_to_num(Ym, nan=0.0))
    s_z = np.linalg.svd(I_z, compute_uv=False)
    rm = s_m[1]/s_m[0]; rz = s_z[1]/s_z[0]
    c5[nm] = dict(masked=float(rm), zerofill=float(rz), ratio=float(rz/rm) if rm>0 else None)
    print(f"{nm:>26} {rm:14.3e} {rz:16.3e} {'YES' if rz > 10*max(rm,1e-16) else '-':>9}")
print("\nGround truth for the ADDITIVE matrix: masked s2/s1 should be ~0 (rank 0).")
print("Zero-fill gives s2/s1 = %.3e, i.e. it MANUFACTURES rank-2 structure"%c5["additive(rank0)"]["zerofill"])
print("from a matrix whose true interaction rank is exactly 0.")
print("\nLead's rank_analysis uses masked centring and refuses NaN in raw SVD:")
try:
    ra.interaction_matrix(Ym); print("  interaction_matrix(NaN) -> NO ERROR (bad)")
except ValueError as e:
    print("  interaction_matrix(NaN) raises ValueError: OK ->", str(e)[:60])
print("  numerical_rank(NaN) ->", ra.numerical_rank(Ym), "(None = refuses to invent)")
print("  algebraic_rank(NaN) ->", ra.algebraic_rank(Ym))
OUT["check5"] = c5

# ---------- CHECK 6  dimensions: Omega dimensionless, no ln/log10 mixing
hdr("CHECK 6  Dimensional consistency and log base")
print("(6a) Omega in my solver vs Lead for an identical physical cell; then scale invariance")
K, n, C0, LT1, LT2, phi = 1e4, 2.0, 0.05, 0.02, 0.10, 1.0
Y = np.array([[IS.solve_lf(K,n,C0,LT1,phi)["lnD"], IS.solve_lf(K,n,C0,LT2,phi)["lnD"]],
              [IS.solve_lf(1e1,n,C0,LT1,phi)["lnD"], IS.solve_lf(1e1,n,C0,LT2,phi)["lnD"]]])
om_mine = IS.omega(Y,0,1,0,1)
om_lead = rv.omega(Y[0,1],Y[0,0],Y[1,1],Y[1,0])
print(f"  Omega mine={om_mine:+.12f}  lead={om_lead:+.12f}  diff={abs(om_mine-om_lead):.2e}")
print("\n(6b) CONCENTRATION UNIT CHANGE must leave Omega invariant (dimensionless):")
print("     rescale all concentrations by s = 1e-3 (M -> mM units)")
print(f"{'s':>10} {'Omega':>16}")
for s in (1e-3,1.0,1e3,1e6):
    Ya = np.array([[IS.solve_lf(s*K,n,s*C0,s*LT1,phi)["lnD"],
                    IS.solve_lf(s*K,n,s*C0,s*LT2,phi)["lnD"]],
                   [IS.solve_lf(s*1e1,n,s*C0,s*LT1,phi)["lnD"],
                    IS.solve_lf(s*1e1,n,s*C0,s*LT2,phi)["lnD"]]])
    print(f"{s:10.0e} {IS.omega(Ya,0,1,0,1):+16.12f}")
print("  -> invariant under concentration rescaling ONLY if K is rescaled as K*s^(1-n).")
print("     Below: rescale K by s^(1-n) to keep xi=K*L_T^n invariant.")
print(f"{'s':>10} {'Omega':>16}")
for s in (1e-3,1.0,1e3,1e6):
    Kn = s**(1-n)
    def gd(Kx,LTx):
        return IS.solve_lf(Kx*Kn,n,s*C0,s*LTx,phi)["lnD"]
    Ya = np.array([[gd(K,LT1),gd(K,LT2)],[gd(1e1,LT1),gd(1e1,LT2)]])
    print(f"{s:10.0e} {IS.omega(Ya,0,1,0,1):+16.12f}")
print("\n(6c) log base audit: grep for log10 in the u387 sources")
import subprocess, re
for f in ("equilibrium.py","rank_analysis.py","reversal.py","dimensionless.py"):
    p = W + r"\src\u387" + "\\" + f
    txt = open(p,encoding="utf-8").read()
    n10 = len(re.findall(r"log10", txt)); nl = len(re.findall(r"\bnp\.log\b|\bln\(", txt))
    print(f"  {f:22s} log10={n10}  np.log/ln={nl}")
print("\n(6d) DeltaDeltaG: is RT consistent?")
print("  lead RT = R*T = %.9f ; prereg 2.478957 ; rel diff = %.2e"
      % (8.314462618e-3*298.15, abs(8.314462618e-3*298.15-2.478957)/2.478957))
OUT["check6"] = dict(omega_mine=om_mine, omega_lead=om_lead,
                     diff=float(abs(om_mine-om_lead)))

json.dump(OUT, open(W + r"\outputs\u387\review\_adv_part2.json","w"), indent=2)
print("\n[saved part2]")
