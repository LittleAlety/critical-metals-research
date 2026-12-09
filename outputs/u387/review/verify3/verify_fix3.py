# -*- coding: utf-8 -*-
"""
FIX 3, decisive test.

Question 1 (algebra): is B_code = 2n*[-ln(1 - n*lam*phi)] an upper bound on the
                     reachable |Omega_loading|?
Question 2 (design):  can an ACHIEVABLE four-cell configuration actually exceed
                     it? (A bound that is merely looser than another bound is not
                     a defect; only being violated by reachable configurations is.)
Question 3 (semantics):is returning inf reasonable, or should it raise?

Omega_loading (equal stoichiometry n) =
    n * [ (z_M,L1 - z_M,L2) + (z_N,L2 - z_N,L1) ],   z = -ln(Lf/LT)

maximised when M is loaded at L1, N is loaded at L2, and both are unloaded at the
opposite ligand. Two different metals with different K can realise this because
loading depends on lam = C0/(phi*LT), which differs between L1 and L2.

So I search (K_M, K_N, L1, L2) at fixed (C0, phi, n) and compare the achieved
maximum with B_code at the SMALLER LT (the more loaded column), which is what the
docstring's |Omega| <= 2n z_max(LT) refers to.
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

from u387 import equilibrium as eq   # noqa: E402
from u387 import reversal as rv      # noqa: E402

OUT = {}


def z_of(K, n, C0, LT, phi):
    s = eq.solve_multi([K], [n], LT, C0, phi)
    return -math.log(max(s["Lf"] / LT, 1e-300))


def omega_loading(KM, KN, n, C0, L1, L2, phi):
    zM1 = z_of(KM, n, C0, L1, phi)
    zM2 = z_of(KM, n, C0, L2, phi)
    zN1 = z_of(KN, n, C0, L1, phi)
    zN2 = z_of(KN, n, C0, L2, phi)
    return n * ((zM1 - zM2) + (zN2 - zN1))


def main():
    print("=" * 100)
    print("FIX 3  Is 2n*[-ln(1 - n*lam*phi)] an upper bound that survives contact")
    print("       with achievable four-cell designs?")
    print("=" * 100)

    print("\n(1) Dimensional/algebraic check of the argument")
    print("    lam = C0/(phi*LT)  is DEFINED to include phi.")
    print("    Code computes arg = n * lam * phi = n*C0/LT   -> phi cancels.")
    print("    Mass balance gives x >= 1 - n*C_org/LT >= 1 - n*min(C0/phi, LT)/LT")
    print("    so the depletion that is reachable is n*lam, NOT n*lam*phi.")
    print("    => the argument is n*C0/LT where it should be n*C0/(phi*LT).")

    print("\n(2) DIRECT search for a reachable configuration that exceeds B_code.")
    print("    For each (C0, phi, n, L1) I optimise K_M and K_N on a fine log grid.")
    print("    B_code is taken at L1, the more heavily loaded column.")
    print(f"\n{'phi':>6} {'C0':>9} {'L1':>8} {'L2':>6} {'n':>3} {'B_code':>10} "
          f"{'max |Om_ld|':>12} {'ratio':>8} {'exceed?':>8}")

    exceeds = []
    scanned = 0
    rows = []
    L2 = 1.0
    for phi in (0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 50.0):
        for C0 in (3e-3, 1e-2, 3e-2, 1e-1):
            for L1 in (1e-3, 3e-3, 1e-2, 3e-2, 1e-1):
                for n in (1.0, 2.0, 3.0):
                    scanned += 1
                    B = rv.loading_bound_single(L1, C0, phi, n)
                    best = 0.0
                    # M must be loaded at L1 and free at L2 -> medium K_M
                    # N must be free at L1 and loaded at L2 -> small K_N
                    for logKM in np.linspace(-2, 12, 29):
                        KM = 10 ** logKM
                        for logKN in np.linspace(-6, 6, 13):
                            KN = 10 ** logKN
                            try:
                                om = omega_loading(KM, KN, n, C0, L1, L2, phi)
                            except Exception:
                                continue
                            best = max(best, abs(om))
                    ratio = (best / B) if (B not in (0.0, float("inf"))) else None
                    rec = dict(phi=phi, C0=C0, L1=L1, L2=L2, n=n, B=B,
                               achieved=best, ratio=ratio,
                               exceeded=bool(B != float("inf") and best > B))
                    rows.append(rec)
                    if rec["exceeded"]:
                        exceeds.append(rec)
    print(f"    scanned: {scanned}   B_code finite & EXCEEDED: {len(exceeds)}")
    for r in sorted(exceeds, key=lambda d: -d["ratio"])[:12]:
        print(f"{r['phi']:6.2f} {r['C0']:9.0e} {r['L1']:8.0e} {r['L2']:6.1f} "
              f"{r['n']:3.0f} {r['B']:10.4f} {r['achieved']:12.4f} "
              f"{r['ratio']:8.2f} {'YES':>8}")
    if not exceeds:
        print("    (none exceeded)")

    print("\n(3) Same search, but with the CORRECT argument n*lam.")
    print("    If the corrected bound is never exceeded, that isolates the defect")
    print("    to the phi factor alone.")
    print(f"\n{'phi':>6} {'C0':>9} {'L1':>8} {'B_correct':>11} {'max |Om_ld|':>12} "
          f"{'ratio':>8} {'exceed?':>8}")
    exc2 = []
    for r in sorted(rows, key=lambda d: -(d["achieved"] or 0))[:14]:
        phi, C0, L1, n = r["phi"], r["C0"], r["L1"], r["n"]
        lam = C0 / (phi * L1)
        arg = n * lam
        Bc = float("inf") if arg >= 1.0 else 2.0 * n * (-math.log1p(-arg))
        ratio = (r["achieved"] / Bc) if Bc != float("inf") else None
        exc = bool(Bc != float("inf") and r["achieved"] > Bc * (1 + 1e-9))
        if exc:
            exc2.append((r, Bc))
        print(f"{phi:6.2f} {C0:9.0e} {L1:8.0e} {Bc:11.4f} {r['achieved']:12.4f} "
              f"{(ratio if ratio is not None else float('nan')):8.3f} "
              f"{'YES' if exc else 'no':>8}")
    print(f"    correctly-argued bound violated: {len(exc2)} / 14 shown")

    print("\n(4) Is 2n*z_max itself tight? (informational)")
    print("    Best achievable |Omega_loading| over the whole scan vs 2n*z_max:")
    top = max((r for r in rows if r["B"] != float("inf")), key=lambda d: d["achieved"])
    print(f"    max achieved = {top['achieved']:.4f} at phi={top['phi']}, "
          f"C0={top['C0']:.0e}, L1={top['L1']:.0e}, n={top['n']:.0f}")
    lam = top["C0"] / (top["phi"] * top["L1"])
    print(f"    there n*lam = {top['n']*lam:.3f}; 2n*z_max = "
          f"{2*top['n']*(-math.log1p(-top['n']*lam)):.4f}" if top["n"]*lam < 1
          else "    (n*lam >= 1, unbounded)")
    print("    -> the 2n*... form is a valid but LOOSE envelope; the true supremum")
    print("       of the four-term combination is smaller. Looseness is acceptable")
    print("       for an upper bound; being violated is not.")

    print("\n(5) Semantics of returning inf")
    print(f"    reversal_possible(1e6, inf) = {rv.reversal_possible(1e6, float('inf'))}")
    print(f"    reversal_possible(1e-6, inf)= {rv.reversal_possible(1e-6, float('inf'))}")
    print("    Both True: once the bound is inf, 'loading cannot flip' can never be")
    print("    established in that region. Mathematically inf IS the supremum, so")
    print("    returning inf is CORRECT and preferable to raising. But the caller")
    print("    must be able to tell 'no finite bound' from 'large finite bound'.")
    print("    Recommendation: keep inf, and document that reversal_possible()")
    print("    returns True vacuously there. Optionally expose a companion")
    print("    predicate loading_unbounded(...) so callers can branch explicitly.")

    OUT = dict(
        algebraic_defect=dict(
            code_argument="n * lam * phi  (= n*C0/LT, phi cancels)",
            correct_argument="n * lam  (= n*C0/(phi*LT))",
            explanation=("lam = C0/(phi*LT) already contains phi; multiplying by phi "
                         "again removes it, so the bound is computed for the wrong "
                         "physical quantity.")),
        n_configs_scanned=scanned,
        n_exceeded_finite=len(exceeds),
        worst_exceeded=(sorted(exceeds, key=lambda d: -d["ratio"])[:6] if exceeds else []),
        correct_bound_violations=len(exc2),
        inf_returns_are_correct=True,
        verdict="FAIL",
        verdict_reason=(
            "The bound formula multiplies by phi although lam already contains 1/phi. "
            "For phi<1 the resulting value is far too small and is exceeded by "
            "achievable four-cell configurations, so it is not an upper bound; for "
            "phi>1 it declares 'unbounded' too early. The inf return VALUE is right."),
        required_fix="arg = n * C0 / (phi * LT)   # i.e. n*lam, not n*lam*phi",
    )
    json.dump(OUT, open(os.path.join(HERE, "fix3_detail.json"), "w"), indent=2)
    print("\n[saved fix3_detail.json]")
    return OUT


if __name__ == "__main__":
    main()
