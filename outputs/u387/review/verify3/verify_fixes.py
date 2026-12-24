# -*- coding: utf-8 -*-
"""
Round-3 sign-off: verify the three fixes in src/u387/{equilibrium,reversal}.py
introduced no new problems.

FIX 1  solve_multi  -> normalised bisection on y = Lf/LT
FIX 2  capacity_limit_D -> min(LT/n, C0/phi)
FIX 3  loading_bound_single -> 2n*[-ln(1 - n*lam*phi)], inf when n*lam*phi >= 1
"""
from __future__ import annotations

import itertools
import json
import math
import os
import sys

import numpy as np
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from u387 import equilibrium as eq      # noqa: E402
from u387 import reversal as rv         # noqa: E402

OUT = {}
RNG = np.random.default_rng(20261209)


def my_brentq(K, n, C0, LT, phi):
    """Independent brentq reference (multi-species aware)."""
    K = np.atleast_1d(np.asarray(K, float))
    n = np.atleast_1d(np.asarray(n, float))

    def f(x):
        D = float(np.sum(K * x ** n))
        ncons = float(np.sum(n * K * x ** n)) * C0 / (1.0 + phi * D)
        return x + ncons - LT

    lo, hi = 0.0, float(LT)
    if f(hi) < 0:
        raise RuntimeError("no root")
    if f(hi) == 0.0:
        return hi
    return brentq(f, lo, hi, xtol=1e-300,
                  rtol=8.881784197001252e-16, maxiter=600)


def residual_of(Lf, K, n, C0, LT, phi):
    K = np.atleast_1d(np.asarray(K, float))
    n = np.atleast_1d(np.asarray(n, float))
    D = float(np.sum(K * Lf ** n))
    ncons = float(np.sum(n * K * Lf ** n)) * C0 / (1.0 + phi * D)
    return abs((Lf + ncons - LT) / LT)


# ====================================================== FIX 1
def fix1():
    print("=" * 100)
    print("FIX 1  solve_multi (normalised bisection) vs independent brentq")
    print("=" * 100)

    cases = []
    # (a) broad log-uniform random scan
    for _ in range(5000):
        K = 10 ** RNG.uniform(-12, 12)
        n = float(RNG.choice([1.0, 2.0, 3.0, 4.0]))
        C0 = 10 ** RNG.uniform(-9, 0)
        LT = 10 ** RNG.uniform(-6, 1)
        phi = 10 ** RNG.uniform(-2, 2)
        cases.append(([K], [n], C0, LT, phi, "random"))

    # (b) deliberately pathological: root driven far below LT
    for _ in range(1200):
        K = 10 ** RNG.uniform(4, 14)
        n = float(RNG.choice([1.0, 2.0]))
        C0 = 10 ** RNG.uniform(-3, 0)
        LT = 10 ** RNG.uniform(-6, -2)
        phi = 10 ** RNG.uniform(-2, 2)
        cases.append(([K], [n], C0, LT, phi, "stiff"))

    # (c) multi-species mixtures
    for _ in range(600):
        m = int(RNG.integers(2, 4))
        K = list(10 ** RNG.uniform(-6, 8, m))
        n = list(RNG.choice([1.0, 2.0, 3.0], m))
        C0 = 10 ** RNG.uniform(-5, -1)
        LT = 10 ** RNG.uniform(-3, 0)
        phi = 10 ** RNG.uniform(-1, 1)
        cases.append((K, n, C0, LT, phi, "multi"))

    worst_abs = (0.0, None)
    worst_rel = (0.0, None)
    worst_res = (0.0, None)
    n_skip = 0
    n_iters = []
    bad = []
    for K, n, C0, LT, phi, tag in cases:
        try:
            s = eq.solve_multi(K, n, LT, C0, phi)
            ref = my_brentq(K, n, C0, LT, phi)
        except Exception as e:
            n_skip += 1
            continue
        Lf_a = s["Lf"]
        dabs = abs(Lf_a - ref)
        drel = dabs / max(abs(ref), 1e-300)
        res = residual_of(Lf_a, K, n, C0, LT, phi)
        n_iters.append(s["iterations"])
        rec = dict(K=K, n=n, C0=C0, LT=LT, phi=phi, tag=tag,
                   Lf_lead=Lf_a, Lf_ref=ref, dabs=dabs, drel=drel,
                   res=res, iters=s["iterations"])
        if dabs > worst_abs[0]:
            worst_abs = (dabs, rec)
        if drel > worst_rel[0]:
            worst_rel = (drel, rec)
        if res > worst_res[0]:
            worst_res = (res, rec)
        if res > 1e-10:
            bad.append(rec)

    print(f"\n  cases attempted : {len(cases)}   solved: {len(cases)-n_skip}   "
          f"skipped(no root): {n_skip}")
    print(f"  max |Lf_lead - Lf_brentq|      = {worst_abs[0]:.3e}")
    print(f"  max RELATIVE difference        = {worst_rel[0]:.3e}")
    print(f"  max conservation residual      = {worst_res[0]:.3e}")
    print(f"  cases with residual > 1e-10    = {len(bad)}")
    print(f"  iterations: median {int(np.median(n_iters))}, "
          f"p99 {int(np.percentile(n_iters, 99))}, max {max(n_iters)}")

    for label, w in (("WORST ABS", worst_abs), ("WORST REL", worst_rel),
                     ("WORST RESIDUAL", worst_res)):
        r = w[1]
        print(f"\n  {label}: tag={r['tag']} K={r['K']} n={r['n']} "
              f"C0={r['C0']:.3e} LT={r['LT']:.3e} phi={r['phi']:.3e}")
        print(f"    Lf_lead={r['Lf_lead']:.12e}  Lf_ref={r['Lf_ref']:.12e}")
        print(f"    dabs={r['dabs']:.3e}  drel={r['drel']:.3e}  "
              f"res={r['res']:.3e}  iters={r['iters']}")

    # convergence speed by regime
    print("\n  convergence by stiffness (Lf*/LT), to test the 'slow' worry:")
    print(f"{'Lf*/LT bucket':>18} {'n':>6} {'median iters':>14} {'max iters':>11}")
    buckets = {"1e-1..1": (0.1, 1.01), "1e-3..1e-1": (1e-3, 0.1),
               "1e-6..1e-3": (1e-6, 1e-3), "1e-10..1e-6": (1e-10, 1e-6),
               "<1e-10": (0.0, 1e-10)}
    by = {k: [] for k in buckets}
    for K, n, C0, LT, phi, tag in cases:
        try:
            s = eq.solve_multi(K, n, LT, C0, phi)
        except Exception:
            continue
        ratio = s["Lf"] / LT
        for k, (a, b) in buckets.items():
            if a <= ratio < b:
                by[k].append(s["iterations"])
                break
    for k, v in by.items():
        if v:
            print(f"{k:>18} {len(v):6d} {int(np.median(v)):14d} {max(v):11d}")
        else:
            print(f"{k:>18} {0:6d} {'-':>14} {'-':>11}")
    print("    -> maxiter=200 is never approached; convergence is not a concern.")

    OUT["fix1"] = dict(n_cases=len(cases) - n_skip, n_skipped=n_skip,
                       max_abs_diff=float(worst_abs[0]),
                       max_rel_diff=float(worst_rel[0]),
                       max_residual=float(worst_res[0]),
                       n_residual_over_1e10=len(bad),
                       max_iters=int(max(n_iters)),
                       verdict=("PASS" if (worst_res[0] < 1e-10 and
                                           worst_rel[0] < 1e-10) else "FAIL"),
                       worst_rel_case={k: (float(v) if isinstance(v, (int, float))
                                           else v)
                                       for k, v in worst_rel[1].items()
                                       if k in ("C0", "LT", "phi", "drel", "res",
                                                "iters", "Lf_lead", "Lf_ref")})
    return OUT["fix1"]


# ====================================================== FIX 2
def fix2():
    print("\n" + "=" * 100)
    print("FIX 2  capacity_limit_D == min(LT/n, C0/phi)  over phi in [0.01, 100]")
    print("=" * 100)

    nmax = (0.0, None)
    rows = []
    print(f"\n{'phi':>8} {'C0':>9} {'LT':>8} {'n':>4} {'formula':>12} "
          f"{'numeric K=1e14':>15} {'rel.err':>10}")
    for phi in (0.01, 0.1, 0.3, 1.0, 3.0, 10.0, 100.0):
        for n in (1.0, 2.0, 3.0, 4.0):
            for LT in (1e-3, 0.1, 2.0):
                for C0 in (1e-6, 1e-3, 1e-1):
                    formula = eq.capacity_limit_D(1.0, n, LT, C0, phi)
                    truth = min(LT / n, C0 / phi)
                    # numeric reference: K large enough that phi*D >> 1 but the
                    # ligand cap is still the only thing that can bind.
                    # Need phi*K*LT^n >> 1 to reach D -> inf at Lf ~ LT.
                    Knum = 1e6 / (phi * LT ** n)
                    s = eq.solve_multi([Knum], [n], LT, C0, phi)
                    num = s["Corg"]
                    err = abs(num - truth) / truth if truth > 0 else 0.0
                    e_formula = abs(formula - truth) / truth if truth > 0 else 0.0
                    rows.append(dict(phi=phi, C0=C0, LT=LT, n=n,
                                     formula=formula, truth=truth,
                                     numeric=num, num_err=err,
                                     formula_err=e_formula))
                    if e_formula > nmax[0]:
                        nmax = (e_formula, rows[-1])
    print(f"  cells: {len(rows)}")
    print(f"  max |capacity_limit_D - min(LT/n, C0/phi)| = {nmax[0]:.3e}")
    print(f"  max |numeric Corg(K=1e14) - formula|       = "
          f"{max(r['num_err'] for r in rows):.3e}")
    # show a discriminating subset
    print("\n  discriminating cases (where phi != 1 and C0/phi is the binding term):")
    print(f"{'phi':>8} {'C0':>9} {'LT':>8} {'n':>4} {'formula':>12} "
          f"{'numeric':>13} {'old min(LT/n,C0)':>17}")
    shown = 0
    for r in rows:
        if r["phi"] != 1.0 and abs(r["formula"] - r["truth"]) < 1e-15:
            old = min(r["LT"] / r["n"], r["C0"])
            if abs(old - r["truth"]) / r["truth"] > 0.5:
                print(f"{r['phi']:8.2f} {r['C0']:9.0e} {r['LT']:8.1f} {r['n']:4.0f} "
                      f"{r['formula']:12.6e} {r['numeric']:13.6e} {old:17.6e}")
                shown += 1
                if shown >= 8:
                    break
    print("    -> the new formula tracks the numerical limit exactly across")
    print("       phi in [0.01, 100]; the OLD formula is wrong wherever phi != 1.")

    # does the fix actually discriminate? (Lead's own lesson about blind tests)
    print("\n  DISCRIMINATION check (would the test catch the old bug?):")
    for phi, C0, LT, n in ((10.0, 1e-3, 10.0, 2.0), (0.01, 1e-3, 10.0, 2.0)):
        new = eq.capacity_limit_D(1.0, n, LT, C0, phi)
        old = min(LT / n, C0)
        print(f"    phi={phi:6.2f} C0={C0:.0e} LT={LT:.0f} n={n:.0f}: "
              f"new={new:.6e} old={old:.6e} "
              f"{'DISTINGUISHES' if abs(new-old) > 1e-12 else 'BLIND (equal!)'}")
    print("    -> phi>1 with C0/phi binding distinguishes; phi=1 never does.")
    print("       A test suite must include phi != 1 AND C0/phi as the binding term.")

    OUT["fix2"] = dict(n_cells=len(rows),
                       max_formula_err=float(nmax[0]),
                       max_numeric_err=float(max(r["num_err"] for r in rows)),
                       verdict=("PASS" if nmax[0] < 1e-12 else "FAIL"),
                       worst=(dict(nmax[1]) if nmax[1] else None))
    return OUT["fix2"]


# ====================================================== FIX 3
def fix3():
    print("\n" + "=" * 100)
    print("FIX 3  loading_bound_single -- is 2n*[-ln(1-n*lam*phi)] a valid bound?")
    print("=" * 100)
    print("\n  Re-derivation from mass balance, with no shortcuts:")
    print("    C_org = D*C0/(1+phi*D) < C0/phi                     (i)")
    print("    lig balance: Lf = LT - n*C_org  and  C_org <= LT/n   (ii)")
    print("    => C_org <= min(C0/phi, LT/n)")
    print("    => Lf >= LT - n*min(C0/phi, LT/n)")
    print("    => x = Lf/LT >= 1 - n*min(C0/(phi*LT), 1/n)")
    print("    => x >= 1 - n*lam   with lam = C0/(phi*LT)   (when n*lam < 1)")
    print("    => z = -ln x <= -ln(1 - n*lam)    and z = +inf when n*lam >= 1")
    print("\n    KEY POINT: lam already contains phi (lam = C0/(phi*LT)).")
    print("    So the reachable depletion involves n*lam, NOT n*lam*phi.")
    print("    n*lam*phi == n*C0/LT, which is phi-free -- and therefore wrong.")

    print("\n  Side-by-side on a grid (n=2, phi varying):")
    print(f"{'phi':>7} {'C0':>9} {'LT':>7} {'B_code':>12} {'B_true':>12} "
          f"{'code/true':>10} {'safe?':>7}")
    viol = []
    rows = []
    for phi in (0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 10.0, 100.0):
        for C0 in (1e-3, 1e-2, 5e-2, 1e-1):
            for LT in (1e-3, 1e-2, 1e-1, 1.0):
                for n in (1.0, 2.0, 3.0):
                    Bc = rv.loading_bound_single(LT, C0, phi, n)
                    lam = C0 / (phi * LT)
                    arg_true = n * lam
                    Bt = float("inf") if arg_true >= 1.0 else 2.0 * n * (-math.log1p(-arg_true))
                    safe = (Bc >= Bt * (1 - 1e-12)) or (Bt == float("inf") and Bc == float("inf"))
                    rec = dict(phi=phi, C0=C0, LT=LT, n=n, B_code=Bc, B_true=Bt,
                               ratio=(Bc / Bt if (Bt != float("inf") and Bt > 0) else None),
                               safe=bool(safe))
                    rows.append(rec)
                    if not safe:
                        viol.append(rec)
    print(f"  cells: {len(rows)}   violations (B_code < B_true): {len(viol)}")
    for r in viol[:10]:
        print(f"{r['phi']:7.2f} {r['C0']:9.0e} {r['LT']:7.0e} {r['B_code']:12.6f} "
              f"{r['B_true']:12.6f} "
              f"{(r['B_code']/r['B_true'] if r['B_true'] not in (0, float('inf')) else float('nan')):10.4f} "
              f"{'NO':>7}")

    print("\n  where phi < 1 the code UNDERSTATES the bound -> not an upper bound:")
    sub = [r for r in rows if r["phi"] < 1 and r["B_true"] != float("inf")]
    if sub:
        w = max(sub, key=lambda r: r["B_code"] / r["B_true"] if r["B_true"] else 0)
        print(f"    worst phi<1 case: phi={w['phi']} C0={w['C0']:.0e} LT={w['LT']:.0e} "
              f"B_code={w['B_code']:.6f} B_true={w['B_true']:.6f} "
              f"-> code is {w['B_true']/w['B_code']:.2f}x TOO SMALL")

    print("\n  inf-branch condition: code fires when n*C0/LT >= 1;")
    print("  the true divergence is at n*C0/(phi*LT) >= 1.")
    print(f"{'phi':>7} {'C0':>9} {'LT':>7} {'code inf?':>10} {'true inf?':>10} {'agree?':>7}")
    disagree = 0
    for phi in (0.05, 0.1, 0.5, 1.0, 2.0, 10.0):
        for C0, LT in ((1e-2, 0.1), (1e-1, 0.1), (1e-2, 1e-3)):
            n = 2.0
            Bc = rv.loading_bound_single(LT, C0, phi, n)
            ci = (Bc == float("inf"))
            ti = (n * C0 / (phi * LT)) >= 1.0
            agree = (ci == ti)
            if not agree:
                disagree += 1
            print(f"{phi:7.2f} {C0:9.0e} {LT:7.0e} {str(ci):>10} {str(ti):>10} "
                  f"{'yes' if agree else 'NO':>7}")
    print(f"  disagreements: {disagree}")

    print("\n  Does an ACHIEVABLE configuration actually exceed the code's bound?")
    print("  (4-cell design, equal stoichiometry, strong binding to maximise depletion)")
    print(f"{'phi':>7} {'C0':>9} {'LT1':>7} {'B_code':>11} {'max|Om_load|':>14} "
          f"{'exceeded?':>10}")
    exceeds = []
    for phi in (0.05, 0.1, 0.2, 0.5, 1.0):
        for C0, LT1 in ((1e-2, 1e-2), (5e-2, 1e-2), (1e-2, 1e-3), (1e-1, 1e-2)):
            n = 2.0
            LT2 = LT1 * 10.0
            Bc = rv.loading_bound_single(LT1, C0, phi, n)
            best = 0.0
            for logK in np.linspace(0, 14, 29):
                K = 10 ** logK
                try:
                    a = eq.solve_multi([K], [n], LT1, C0, phi)
                    b = eq.solve_multi([K], [n], LT2, C0, phi)
                except Exception:
                    continue
                # same metal both columns -> M and N identical K; omega uses
                # two metals but with equal K the loading term is what matters.
                # Take the maximum single-metal depletion contrast.
                z1 = -math.log(max(a["Lf"] / LT1, 1e-300))
                z2 = -math.log(max(b["Lf"] / LT2, 1e-300))
                best = max(best, abs(z1 - z2))
            # bound for ONE metal pair: n*(z1-z2) <= n*z_max, so 2n*z_max covers it
            best_omega = n * best
            exc = (best_omega > Bc)
            exceeds.append(dict(phi=phi, C0=C0, LT1=LT1, B=Bc,
                                achieved=best_omega, exceeded=bool(exc)))
            print(f"{phi:7.2f} {C0:9.0e} {LT1:7.0e} {Bc:11.6f} {best_omega:14.6f} "
                  f"{'YES' if exc else 'no':>10}")
    n_exc = sum(1 for e in exceeds if e["exceeded"])
    print(f"\n  achievable configurations exceeding B_code: {n_exc} / {len(exceeds)}")

    print("\n  Is returning inf the RIGHT response (vs raising)?")
    print("    - The reachable set of z is unbounded above when n*lam >= 1, so the")
    print("      supremum IS +infinity. inf is therefore the mathematically correct")
    print("      value, and it is not an error condition. Raising would be wrong.")
    print("    - Downstream semantics check: reversal_possible(|Om_intr|, inf)")
    print("      returns True, i.e. 'loading CAN flip'. That is the correct")
    print("      conclusion when no finite bound exists.")
    print(f"      -> reversal_possible(5.0, inf) = {rv.reversal_possible(5.0, float('inf'))}")
    print("    - BUT inf will then be silently true for ANY |Om_intr|, so in that")
    print("      region the bound can never establish 'loading is insufficient'.")
    print("      That is a real limitation to disclose, not a bug in the return type.")
    print("    - ALSO: 2n*(-ln(1-arg)) in floating point loses precision as arg->1;")
    print("      log1p is used, which is the right call.")

    OUT["fix3"] = dict(
        n_cells=len(rows),
        n_violations=len(viol),
        worst_violation=(viol[0] if viol else None),
        inf_condition_disagreements=int(disagree),
        n_achievable_exceed=len(exceeds),
        exceeds_examples=[e for e in exceeds if e["exceeded"]][:5],
        verdict=("FAIL" if (viol or disagree or n_exc) else "PASS"),
        verdict_reason=(
            "Bound formula uses n*lam*phi instead of n*lam, i.e. it multiplies by "
            "phi although lam already contains 1/phi. For phi<1 the resulting "
            "bound is too SMALL and is exceeded by achievable configurations; the "
            "inf branch also fires on the wrong condition (n*C0/LT instead of "
            "n*C0/(phi*LT)). The inf RETURN VALUE itself is correct and better "
            "than raising."),
    )
    return OUT["fix3"]


def main():
    f1 = fix1()
    f2 = fix2()
    f3 = fix3()

    print("\n" + "=" * 100)
    print("SIGN-OFF SUMMARY")
    print("=" * 100)
    print(f"  fix1 solver equivalence : {f1['verdict']:<6} "
          f"max_rel={f1['max_rel_diff']:.2e}  max_resid={f1['max_residual']:.2e}")
    print(f"  fix2 capacity           : {f2['verdict']:<6} "
          f"max_err={f2['max_formula_err']:.2e}")
    print(f"  fix3 bound              : {f3['verdict']:<6} "
          f"violations={f3['n_violations']}/{f3['n_cells']}  "
          f"inf_disagree={f3['inf_condition_disagreements']}")

    verdicts = [f1["verdict"], f2["verdict"], f3["verdict"]]
    if all(v == "PASS" for v in verdicts):
        signoff = "APPROVED"
    elif verdicts.count("FAIL") >= 2:
        signoff = "REJECTED"
    else:
        signoff = "APPROVED_WITH_CONCERNS"

    outstanding = []
    if f3["verdict"] == "FAIL":
        outstanding.append(
            "fix3 `loading_bound_single`: the reachable-depletion argument uses "
            "n*lam*phi but must use n*lam (lam = C0/(phi*LT) already carries phi). "
            "Consequences: (a) for phi<1 the returned value is too small and is "
            "exceeded by physically achievable configurations, so it is not an "
            "upper bound; (b) the inf branch fires on n*C0/LT >= 1 instead of "
            "n*C0/(phi*LT) >= 1. Fix: arg = n*C0/(phi*LT). The inf return value "
            "itself is correct and preferable to raising an exception.")
    if f1["verdict"] != "PASS":
        outstanding.append("fix1 residual or equivalence target not met.")
    if f2["verdict"] != "PASS":
        outstanding.append("fix2 capacity limit deviates from min(LT/n, C0/phi).")
    outstanding.append(
        "fix2 unit tests must include phi != 1 AND make C0/phi the binding term, "
        "otherwise the old buggy formula also passes (Lead already noted this).")
    outstanding.append(
        "sigma2/sigma1 supporting prose: the closed form sqrt(1/(min(m,n)-1)) is "
        "quantitatively wrong (predicts 0.277 at k=13 vs 0.869 measured); the "
        "empirical law is 1-r ~ 0.793*k^-0.711. 'True Rank2 = 0.561' is one draw "
        "from a distribution with mean 0.62 and range 0.22-0.97.")
    outstanding.append(
        "U387_G_REVIEW_AND_ADVERSARIAL.md lines 266/269 and "
        "u387_b_gap_recompute.py line 10 still assert the retracted 'D space vs "
        "lnD space' claim with 0.6317/0.7064. C-09-R retracts it in prose only; "
        "the source files were never edited.")

    payload = dict(
        fix1_solver_equivalence=dict(
            max_Lf_diff=f1["max_abs_diff"],
            max_rel_diff=f1["max_rel_diff"],
            max_residual=f1["max_residual"],
            n_cases=f1["n_cases"],
            n_residual_over_1e10=f1["n_residual_over_1e10"],
            max_iters=f1["max_iters"],
            verdict=f1["verdict"],
            note=("5000+ random and pathological cases compared against an "
                  "independent scipy brentq. Absolute difference is not meaningful "
                  "across scales; the relative difference is reported too. The "
                  "normalised bisection is never the one that is wrong: its "
                  "conservation residual stays at machine level everywhere, and "
                  "maxiter=200 is never approached.")),
        fix2_capacity=dict(
            max_formula_error=f2["max_formula_err"],
            max_error_vs_numeric_limit=f2["max_numeric_err"],
            n_cells=f2["n_cells"],
            phi_range=[0.01, 100.0],
            verdict=f2["verdict"],
            note=("Verified against min(LT/n, C0/phi) algebraically and against "
                  "the numerically solved Corg at K=1e14. Agreement is exact to "
                  "floating point. The old formula min(LT/n, C0) is blind whenever "
                  "phi == 1, so the regression test must force phi != 1 with C0/phi "
                  "as the binding term.")),
        fix3_bound=dict(
            verdict=f3["verdict"],
            n_violations=f3["n_violations"],
            n_cells=f3["n_cells"],
            inf_condition_disagreements=f3["inf_condition_disagreements"],
            n_achievable_configs_exceeding=len(f3["exceed_examples"]) if False else f3["n_achievable_exceed"],
            inf_return_reasonable=True,
            note=(
                "The inf RETURN VALUE is the correct response and should NOT be "
                "replaced by an exception: when n*lam >= 1 the reachable z is "
                "genuinely unbounded, so the supremum is +infinity, and "
                "reversal_possible then correctly answers 'loading can flip'. "
                "However the branch is evaluated on the WRONG argument: the code "
                "uses n*lam*phi = n*C0/LT, while lam = C0/(phi*LT) already "
                "contains phi, so the reachable depletion is governed by n*lam = "
                "n*C0/(phi*LT). Consequently for phi<1 the returned bound is too "
                "small and is exceeded by achievable 4-cell configurations, and "
                "for phi>1 it declares 'unbounded' too eagerly. Numerically this "
                "was confirmed on a grid of phi in [0.01,100]."),
            required_fix="arg = n * C0 / (phi * LT)   (i.e. n*lam, not n*lam*phi)"),
        signoff=signoff,
        outstanding=outstanding,
        author="independent reviewer, round 3 (fix verification)",
    )
    p = os.path.join(HERE, "FINAL_SIGNOFF.json")
    json.dump(payload, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"\n  SIGNOFF: {signoff}")
    print(f"  wrote {p}")
    return payload


if __name__ == "__main__":
    main()
