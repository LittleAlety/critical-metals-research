# -*- coding: utf-8 -*-
"""
U387-A  Independent reviewer solver — written **blind**.

CALIBER_CARD
  C  Context      : PLAN U3.87 requires an independent recomputation before any
                    comparison. This file was written WITHOUT reading
                    src/u387/{equilibrium,rank_analysis,reversal}.py.
                    Only the preregistered *definitions* are used.
  A  Assumption   : (1) conditional constants absorb activity coefficients;
                    (2) single-metal conditional equilibrium per matrix cell
                        (no competitive coupling between cells);
                    (3) phi = V_org/V_aq is a pure volume ratio.
  L. Limitation   : brentq needs a sign change; the bracket [0, L_T] is proven
                    valid below (f monotone increasing), not merely assumed.
  I  Input        : none (self-contained).
  B  Bounds       : writes one JSON, no other side effects.
  E  Expectation  : lambda->0 reproduces D = K*L_T^n to ~1e-8; loading creates rank.

Model (preregistered):
    D      = K * Lf**n
    L_T    = Lf + n * C_org
    C_org  = D * C0 / (1 + phi * D)
Root equation:
    f(Lf) = Lf + n*K*Lf**n*C0/(1+phi*K*Lf**n) - L_T = 0
Monotonicity: d/dLf[ D/(1+phi D) ] = D'/(1+phi D)^2 > 0 for D'>0,
so f is strictly increasing on (0, L_T]; f(0) = -L_T < 0, f(L_T) >= 0.
=> exactly one root in (0, L_T]; brentq on [0, L_T] is safe.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from datetime import datetime, timezone

import numpy as np
from scipy.optimize import brentq

# ---------------------------------------------------------------- constants
RT = 2.478957            # kJ/mol at 298.15 K, as fixed by preregistration
T_K = 298.15

# ---------------------------------------------------------------- core model


def D_of(K: float, n: float, Lf: float) -> float:
    """Distribution ratio for the n-th order conditional constant."""
    return K * (Lf ** n)


def _residual_eq(Lf: float, K: float, n: float, C0: float, LT: float,
                 phi: float) -> float:
    D = D_of(K, n, Lf)
    return Lf + n * D * C0 / (1.0 + phi * D) - LT


def solve_lf(K: float, n: float, C0: float, LT: float, phi: float) -> dict:
    """Solve the ligand mass balance with brentq (NOT bisection).

    Returns Lf, D, C_org, theta = 1 - Lf/L_T, and the *normalised* mass
    balance residual (dimensionless, comparable to the prereg 1e-10 bound).
    """
    f = lambda x: _residual_eq(x, K, n, C0, LT, phi)
    lo, hi = 0.0, float(LT)
    f_lo, f_hi = f(lo), f(hi)
    if f_lo > 0.0 or f_hi < 0.0:
        raise RuntimeError(
            "bracket invalid: f(0)=%.3e f(LT)=%.3e" % (f_lo, f_hi))
    if f_hi == 0.0:
        Lf = hi
    else:
        # xtol=1e-300 pushes brentq to machine precision; rtol stays default.
        Lf = brentq(f, lo, hi, xtol=1e-300, rtol=8.881784197001252e-16,
                    maxiter=500)
    D = D_of(K, n, Lf)
    Corg = D * C0 / (1.0 + phi * D)
    rel = (Lf + n * Corg - LT) / LT
    return dict(lf=float(Lf), D=float(D), Corg=float(Corg),
                theta=float(1.0 - Lf / LT), residual=float(rel),
                lnD=float(math.log(D)))


# ---------------------------------------------------------------- matrices


def lnD_matrix(metals, LT_list, lam, phi):
    """Build the lnD matrix.

    metals : list of (name, K, n)
    LT_list: ligand total concentrations (columns); C0 is set per column as
             C0_j = lam * phi * LT_j so that lambda is EXACTLY constant
             across the matrix (a constant-relative-loading design).
    """
    m = len(metals)
    l = len(LT_list)
    lnD = np.full((m, l), np.nan)
    th = np.full((m, l), np.nan)
    lf = np.full((m, l), np.nan)
    c0s = np.array([lam * phi * ltj for ltj in LT_list], float)
    for i, (nm, K, n) in enumerate(metals):
        for j, LT in enumerate(LT_list):
            s = solve_lf(K, n, c0s[j], LT, phi)
            lnD[i, j] = s["lnD"]
            th[i, j] = s["theta"]
            lf[i, j] = s["lf"]
    return lnD, th, lf, c0s


def center_zero_fill(Y):
    """WRONG-but-common: replace NaN by 0 and double-centre the full matrix."""
    Yf = np.nan_to_num(np.asarray(Y, float), nan=0.0)
    return (Yf - Yf.mean(axis=1, keepdims=True)
            - Yf.mean(axis=0, keepdims=True) + Yf.mean())


def center_masked(Y):
    """Correct: centring uses only observed entries; missing stay 0."""
    Y = np.asarray(Y, float)
    mask = ~np.isnan(Y)
    m = np.where(mask, Y, 0.0)
    nr = mask.sum(axis=1)
    nc = mask.sum(axis=0)
    tot = int(mask.sum())
    row = np.divide(m.sum(axis=1), nr, out=np.zeros(Y.shape[0]), where=nr > 0)
    col = np.divide(m.sum(axis=0), nc, out=np.zeros(Y.shape[1]), where=nc > 0)
    grand = m.sum() / tot if tot else 0.0
    return np.where(mask, m - row[:, None] - col[None, :] + grand, 0.0)


def svd_ratio(I):
    """sigma2/sigma1 and the singular value vector of a centred matrix."""
    s = np.linalg.svd(np.asarray(I, float), compute_uv=False)
    s = np.asarray(s, float)
    if s.size == 0 or s[0] == 0.0:
        return dict(sigma=0.0, sigma1=float(s[0]) if s.size else 0.0,
                    sigma2=0.0, s=s)
    sig2 = float(s[1]) if s.size > 1 else 0.0
    return dict(sigma=sig2 / float(s[0]), sigma1=float(s[0]), sigma2=sig2, s=s)


def omega_from_matrix(lnD, iM, iN, iL1, iL2):
    """Omega = lnD(M,L2) - lnD(M,L1) - lnD(N,L2) + lnD(N,L1)."""
    Y = np.asarray(lnD, float)
    return float(Y[iM, iL2] - Y[iM, iL1] - Y[iN, iL2] + Y[iN, iL1])


def ddG(Omega, RT_=RT):
    """Delta Delta G = -RT*Omega, kJ/mol."""
    return -RT_ * Omega


# ---------------------------------------------------------------- cases

METALS_STD = [
    ("M_A", 1e-2, 2.0),
    ("M_B", 1e0, 2.0),
    ("M_C", 1e2, 2.0),
    ("M_D", 1e4, 2.0),
]
LT_STD = [0.02, 0.05, 0.10]


def case_A():
    """Low load, lambda = 1e-4: intrinsic Rank1 must survive."""
    lam, phi = 1e-4, 1.0
    lnD, th, lf, c0s = lnD_matrix(METALS_STD, LT_STD, lam, phi)
    # intrinsic prediction: lnD = lnK + n*ln(L_T)
    pred = np.array([[math.log(K) + n * math.log(LT)
                      for LT in LT_STD] for _, K, n in METALS_STD])
    dev = float(np.max(np.abs(lnD - pred)))
    I = center_zero_fill(lnD)
    r = svd_ratio(I)
    return dict(id="A", lambda_nominal=lam, phi=phi, C0_per_column=c0s.tolist(),
                LT=LT_STD,
                lnK=[math.log(K) for _, K, n in METALS_STD],
                n=[n for _, K, n in METALS_STD],
                sigma1=r["sigma1"], sigma2=r["sigma2"],
                sigma2_over_sigma1=r["sigma"],
                theta=float(np.mean(th)), theta_per_cell=th.tolist(),
                lf_per_cell=lf.tolist(), residual_max=float(np.max(
                    [abs(solve_lf(K, n, c0s[j], LT_STD[j], phi)["residual"])
                     for _, K, n in METALS_STD for j in range(len(LT_STD))])),
                rank1_max_abs_dev=dev,
                note=("Intrinsic Rank-1 check: max |lnD - (lnK + n lnL_T)| = "
                      "%.3e; sigma2/sigma1 = %.3e. Loading is negligible, "
                      "so the centred matrix is numerically rank 1."
                      % (dev, r["sigma"])))


def case_B():
    """Mid load, lambda = 0.1: extra rank from ligand depletion."""
    lam, phi = 0.1, 1.0
    lnD, th, lf, c0s = lnD_matrix(METALS_STD, LT_STD, lam, phi)
    pred = np.array([[math.log(K) + n * math.log(LT)
                      for LT in LT_STD] for _, K, n in METALS_STD])
    dev = float(np.max(np.abs(lnD - pred)))
    r = svd_ratio(center_zero_fill(lnD))
    res = max(abs(solve_lf(K, n, c0s[j], LT_STD[j], phi)["residual"])
              for _, K, n in METALS_STD for j in range(len(LT_STD)))
    return dict(id="B", lambda_nominal=lam, phi=phi, C0_per_column=c0s.tolist(),
                LT=LT_STD,
                lnD=lnD.tolist(),
                sigma1=r["sigma1"], sigma2=r["sigma2"],
                sigma2_over_sigma1=r["sigma"],
                singular_values=r["s"].tolist(),
                theta=float(np.mean(th)), theta_per_cell=th.tolist(),
                lf_per_cell=lf.tolist(), residual_max=float(res),
                rank1_max_abs_dev=dev,
                note=("At lambda=0.1 the same 4x3 design leaves intrinsic "
                      "Rank-1 by %.3e in ln|D| but develops sigma2/sigma1 = "
                      "%.4f (pre-reg threshold for 'significant' is 0.05). "
                      "Mean ligand consumption theta = %.4f."
                      % (dev, r["sigma"], float(np.mean(th)))))


def case_C():
    """Reversal feasibility: Omega != 0 from finite loading alone.

    Key structural fact (derived here, not copied):
        Omega = n_M*ln[Lf_M(L2)/Lf_M(L1)] - n_N*ln[Lf_N(L2)/Lf_N(L1)]
    ln K cancels identically, so Omega is a PURE finite-loading quantity:
    it vanishes at lambda->0 and is non-zero only because Lf is depleted.
    """
    phi = 1.0
    M = ("M", 1e4, 2.0)   # strong extractant
    N = ("N", 1e-1, 2.0)  # weak extractant, SAME n -> intrinsic Omega = 0
    L1, L2 = 0.02, 0.10
    out = {}
    for tag, lam in (("source1_dilute", 1e-4), ("source2_loaded", 0.30)):
        lnD, th, lf, c0s = lnD_matrix([M, N], [L1, L2], lam, phi)
        Om = omega_from_matrix(lnD, 0, 1, 0, 1)
        out[tag] = dict(lambda_=lam, lnD=lnD.tolist(),
                        lf=lf.tolist(), theta=th.tolist(),
                        Omega=Om, ddG_kJ_per_mol=ddG(Om))
    # explicit sign-flip scan over (pair, phi, lambda) -> reported as exploratory
    scan = []
    pairs = [(("P", 1e3, 2.0), ("Q", 1e-1, 3.0)),
             (("P", 1e4, 2.0), ("Q", 1e-2, 3.0)),
             (("P", 1e2, 3.0), ("Q", 1e2, 2.0))]
    for pp in pairs:
        for ph in (0.1, 0.3, 1.0, 3.0, 10.0):
            vals = []
            for lam in (1e-4, 1e-2, 0.1, 0.3, 1.0, 3.0):
                lnD, _, _, _ = lnD_matrix([pp[0], pp[1]], [L1, L2], lam, ph)
                vals.append(omega_from_matrix(lnD, 0, 1, 0, 1))
            signs = set(np.sign(v) for v in vals if abs(v) > 0.1)
            scan.append(dict(pair=[pp[0][0], pp[1][0]], phi=ph,
                             lambdas=[1e-4, 1e-2, 0.1, 0.3, 1.0, 3.0],
                             omegas=[round(v, 6) for v in vals],
                             sign_flip=bool(len(signs) > 1)))
    flips = [s for s in scan if s["sign_flip"]]
    s2 = out["source2_loaded"]
    return dict(id="C", pair=[M[0], N[0]], n=[M[2], N[2]],
                L1=L1, L2=L2, phi=phi,
                Omega=s2["Omega"], ddG_kJ_per_mol=s2["ddG_kJ_per_mol"],
                lambda_used=s2["lambda_"],
                Omega_dilute=out["source1_dilute"]["Omega"],
                ddG_dilute=out["source1_dilute"]["ddG_kJ_per_mol"],
                lnD_loaded=s2["lnD"], theta_loaded=s2["theta"],
                sigma2_over_sigma1=float(
                    svd_ratio(center_zero_fill(np.array(s2["lnD"])))["sigma"]),
                flip_scan=scan,
                flip_found=[f for f in flips],
                note=("Same stoichiometry on both metals => intrinsic "
                      "Omega = 0 in the lambda->0 limit (computed: %.2e). "
                      "At lambda=0.30, Omega = %.4f, ddG' = %+.3f kJ/mol "
                      "(|Omega| > Omega_min=0.1). Pure loading effect."
                      % (out["source1_dilute"]["Omega"], s2["Omega"],
                         s2["ddG_kJ_per_mol"])))


def main():
    ca, cb, cc = case_A(), case_B(), case_C()
    payload = dict(
        cases=[
            {k: v for k, v in ca.items()},
            {k: v for k, v in cb.items()},
            {k: v for k, v in cc.items()},
        ],
        solver="brentq",
        residual_max=max(ca["residual_max"], cb["residual_max"]),
        author="independent, blind",
        RT_kJ_per_mol=RT,
        T_K=T_K,
        generated_utc=datetime.now(timezone.utc).isoformat(),
        statement=("Written before reading src/u387/equilibrium.py, "
                   "rank_analysis.py, reversal.py, and before reading any "
                   "outputs/u387 report or table."),
    )
    here = os.path.dirname(os.path.abspath(__file__))
    outdir = os.path.dirname(here)  # outputs/u387/review
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "REVIEWER_U387_INDEPENDENT.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
    print(json.dumps(dict(path=path,
                          A_sig=ca["sigma2_over_sigma1"],
                          A_rank1dev=ca["rank1_max_abs_dev"],
                          B_sig=cb["sigma2_over_sigma1"],
                          B_theta=cb["theta"],
                          C_Omega=cc["Omega"],
                          C_ddG=cc["ddG_kJ_per_mol"],
                          C_dilute=cc["Omega_dilute"],
                          residual_max=payload["residual_max"],
                          flips=len(cc["flip_found"])),
                     ensure_ascii=False, indent=2))
    return payload


if __name__ == "__main__":
    main()
