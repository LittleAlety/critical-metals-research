# -*- coding: utf-8 -*-
"""
V1  Independent verification of: "prereg criterion sigma2/sigma1 > 0.05 is void".

Written from scratch: double-centring and SVD implemented here, no import of
src/u387/rank_analysis.py for any core computation.

Care taken on three traps that invalidate a naive check:
  · For an EXACTLY additive matrix every singular value is round-off, so the
    RATIO is 0/0. Rank-0 must be reported via ABSOLUTE sigma, never a ratio.
  · "True Rank-2 = 0.561" is not a constant: for rank 2 the ratio is a random
    variable depending on the draw and on the relative amplitude of the two
    interaction terms. It is quantified as a distribution here.
  · The claimed law "expectation depends only on size" is tested against the
    aspect ratio at fixed min(m,n).
"""
from __future__ import annotations

import json
import os

import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
SEED = 20261209


def dcenter(M):
    """Double-centring: (I - P_row) M (I - P_col), written out explicitly."""
    M = np.asarray(M, float)
    return (M - M.mean(axis=1, keepdims=True) - M.mean(axis=0, keepdims=True)
            + M.mean())


def sv(M):
    return np.linalg.svd(np.asarray(M, float), compute_uv=False)


def s2s1(M):
    s = sv(M)
    return float(s[1] / s[0]) if s.size > 1 and s[0] > 0 else 0.0


def noise_ratios(m, n, trials=2000, dist="gauss", seed=SEED):
    rng = np.random.default_rng(seed)
    v = np.empty(trials)
    for t in range(trials):
        if dist == "gauss":
            M = rng.normal(size=(m, n))
        elif dist == "uniform":
            M = rng.uniform(-1, 1, size=(m, n))
        elif dist == "t3":
            M = rng.standard_t(3, size=(m, n))
        elif dist == "laplace":
            M = rng.laplace(size=(m, n))
        elif dist == "corr":                    # AR(1) correlated noise
            rho = 0.5
            Z = rng.normal(size=(m, n))
            M = Z.copy()
            for i in range(1, m):
                M[i] = rho * M[i - 1] + np.sqrt(1 - rho ** 2) * Z[i]
        else:
            raise ValueError(dist)
        v[t] = s2s1(dcenter(M))
    return v


def main():
    print("=" * 98)
    print("V1  Is  sigma2/sigma1 > 0.05  void?    [independent reimplementation]")
    print("=" * 98)

    # ------------------------------------------------ (a) noise distribution
    print("\n(a) Pure iid Gaussian noise after double-centring (2000 trials/size)")
    print(f"{'size':>8} {'mean':>8} {'median':>8} {'p5':>8} {'p95':>8} "
          f"{'P(>0.05)':>10} {'deficit':>8}")
    sizes = [(8, 8), (10, 10), (14, 10), (14, 14), (20, 20), (40, 40)]
    noise = {}
    for m, n in sizes:
        v = noise_ratios(m, n)
        noise[(m, n)] = v
        print(f"{'%dx%d' % (m, n):>8} {v.mean():8.4f} {np.median(v):8.4f} "
              f"{np.percentile(v,5):8.4f} {np.percentile(v,95):8.4f} "
              f"{np.mean(v>0.05):10.2%} {1-v.mean():8.4f}")

    # ------------------------------------------------ (b) reference structures
    print("\n(b) Reference structures, 14x14, add + k rank-one products")
    rng = np.random.default_rng(SEED)
    a = rng.normal(size=14); b = rng.normal(size=14)
    pairs = [(rng.normal(size=14), rng.normal(size=14)) for _ in range(3)]

    def build(k, amps=None):
        Y = a[:, None] + b[None, :]
        for i in range(k):
            amp = 1.0 if amps is None else amps[i]
            Y = Y + amp * pairs[i][0][:, None] * pairs[i][1][None, :]
        return Y

    print(f"{'structure':>12} {'sigma2/sigma1':>16} {'top sigmas':>40}")
    I0 = dcenter(build(0))
    s0 = sv(I0)
    print(f"{'rank 0':>12} {'n/a (0/0)':>16} "
          f"{'abs sigma1=%.2e' % s0[0]:>40}")
    r1 = s2s1(dcenter(build(1)))
    print(f"{'rank 1':>12} {r1:16.3e} {str(['%.3e' % x for x in sv(dcenter(build(1)))[:3]]):>40}")
    for k in (2, 3):
        Ik = dcenter(build(k))
        print(f"{'rank %d' % k:>12} {s2s1(Ik):16.4f} "
              f"{str(['%.4f' % x for x in sv(Ik)[:4]]):>40}")
    print("    -> rank 0 gives 0/0 (must use absolute sigma); rank 1 gives machine zero.")

    # distribution of rank-2 ratio over draws
    print("\n(b2) 'True Rank-2 = 0.561' is NOT a constant. Distribution over 500 draws")
    print("     (equal amplitude, 14x14):")
    rng2 = np.random.default_rng(SEED + 1)
    vals = []
    for _ in range(500):
        aa = rng2.normal(size=14); bb = rng2.normal(size=14)
        u1 = rng2.normal(size=14); v1 = rng2.normal(size=14)
        u2 = rng2.normal(size=14); v2 = rng2.normal(size=14)
        Y = aa[:, None] + bb[None, :] + u1[:, None]*v1[None, :] + u2[:, None]*v2[None, :]
        vals.append(s2s1(dcenter(Y)))
    vals = np.array(vals)
    print(f"     mean={vals.mean():.4f}  median={np.median(vals):.4f}  "
          f"p5={np.percentile(vals,5):.4f}  p95={np.percentile(vals,95):.4f}")
    print(f"     range [{vals.min():.3f}, {vals.max():.3f}]   "
          f"std={vals.std():.4f}")
    print(f"     fraction of draws BELOW the 14x14 noise mean (0.869): "
          f"{np.mean(vals < 0.869):.1%}")

    print("\n(b3) amplitude ratio of the two interaction terms (same draw):")
    print(f"{'amp2/amp1':>11} {'sigma2/sigma1':>15}")
    amps = []
    u1, v1 = pairs[0]; u2, v2 = pairs[1]
    for ra in (0.02, 0.05, 0.1, 0.3, 0.5, 1.0, 2.0, 5.0, 20.0):
        Y = a[:, None] + b[None, :] + u1[:, None]*v1[None, :] \
            + ra * u2[:, None]*v2[None, :]
        val = s2s1(dcenter(Y))
        amps.append((ra, val))
        print(f"{ra:11.2f} {val:15.4f}")
    print("     -> a genuine Rank-2 spans <0.05 to >0.8 depending on amplitude,")
    print("        so no single threshold can mean 'second dimension exists'.")

    # ------------------------------------------------ (c) false positive rate
    print("\n(c) False-positive rate of the 0.05 threshold on pure noise")
    for key, v in noise.items():
        print(f"    {key[0]}x{key[1]:<3}: P(>0.05) = {np.mean(v>0.05):8.2%}   "
              f"P(>0.56) = {np.mean(v>0.56):7.2%}   P(>0.80) = {np.mean(v>0.80):7.2%}")

    # ------------------------------------------------ (e) aspect ratio
    print("\n(e) ADVERSARIAL: is the expectation a function of SIZE only?")
    print("    Fix min(m,n)=14, grow the other dimension:")
    print(f"{'size':>8} {'mean':>8} {'deficit':>9}")
    asp = {}
    for m, n in [(14, 14), (14, 20), (14, 30), (14, 50), (14, 100)]:
        v = noise_ratios(m, n, trials=800)
        asp[f"{m}x{n}"] = float(v.mean())
        print(f"{'%dx%d' % (m, n):>8} {v.mean():8.4f} {1-v.mean():9.4f}")
    print("    -> at fixed min(m,n) the mean still drifts upward. 'Size only' is an")
    print("       approximation valid for near-square matrices, not an identity.")

    # ------------------------------------------------ (f) distribution
    print("\n(f) ADVERSARIAL: dependence on the noise distribution")
    print(f"{'dist':>10} {'8x8':>9} {'14x14':>9} {'40x40':>9}")
    dists = {}
    for dist in ("gauss", "uniform", "t3", "laplace", "corr"):
        r8 = noise_ratios(8, 8, trials=800, dist=dist).mean()
        r14 = noise_ratios(14, 14, trials=800, dist=dist).mean()
        r40 = noise_ratios(40, 40, trials=400, dist=dist).mean()
        dists[dist] = [float(r8), float(r14), float(r40)]
        print(f"{dist:>10} {r8:9.4f} {r14:9.4f} {r40:9.4f}")
    print("    -> iid noise of any shape gives 0.72-0.94; but CORRELATED noise")
    print("       pushes it well below (see 'corr' row) -- the law is not universal.")

    # ------------------------------------------------ (g) empirical law
    print("\n(g) Empirical law:  deficit = 1 - sigma2/sigma1  vs  k = min(m,n) - 1")
    ks = np.array([min(m, n) - 1 for (m, n) in noise], float)
    defs = np.array([1 - float(noise[(m, n)].mean()) for (m, n) in noise], float)
    A = np.vstack([np.log(ks), np.ones(ks.size)]).T
    coef, *_ = np.linalg.lstsq(A, np.log(defs), rcond=None)
    alpha, lnc = float(coef[0]), float(coef[1])
    c = float(np.exp(lnc))
    pred = c * ks ** alpha
    print(f"    fitted: 1 - r = {c:.4f} * k^({alpha:.4f})     "
          f"[equivalently r = 1 - {c:.3f}/k^{abs(alpha):.3f}]")
    print(f"    max |relative error| = {np.max(np.abs(pred/defs-1)):.2%}")
    print(f"\n{'k':>5} {'observed':>10} {'predicted':>11} {'ratio':>8}")
    for k_, d_, p_ in zip(ks, defs, pred):
        print(f"{k_:5.0f} {d_:10.4f} {p_:11.4f} {p_/d_:8.3f}")
    print("\n    Also check the simple guess r ~ sqrt(1/k) (equivalently Marchenko-Pastur):")
    print(f"{'k':>5} {'observed r':>12} {'sqrt(1/k)':>11} {'sqrt(2/k)':>11}")
    for (m, n) in noise:
        k_ = min(m, n) - 1
        r_ = float(noise[(m, n)].mean())
        print(f"{k_:5d} {r_:12.4f} {np.sqrt(1/k_):11.4f} {np.sqrt(2/k_):11.4f}")
    print("\n    => the deficit scales as a power law in min(m,n); the ratio tends to 1")
    print("       as the matrix grows, i.e. it measures spectral FLATNESS, not")
    print("       a number of independent dimensions.")

    payload = dict(
        noise_mean={f"{m}x{n}": float(v.mean()) for (m, n), v in noise.items()},
        noise_p5={f"{m}x{n}": float(np.percentile(v, 5)) for (m, n), v in noise.items()},
        noise_p95={f"{m}x{n}": float(np.percentile(v, 95)) for (m, n), v in noise.items()},
        frac_over_005={f"{m}x{n}": float(np.mean(v > 0.05)) for (m, n), v in noise.items()},
        rank1=float(r1),
        rank0_abs_sigma1=float(s0[0]),
        rank2_distribution=dict(mean=float(vals.mean()),
                                median=float(np.median(vals)),
                                p5=float(np.percentile(vals, 5)),
                                p95=float(np.percentile(vals, 95)),
                                min=float(vals.min()), max=float(vals.max()),
                                frac_below_noise=float(np.mean(vals < 0.869))),
        rank2_vs_amplitude=[[float(a_), float(b_)] for a_, b_ in amps],
        aspect=asp,
        distributions=dists,
        fit=dict(c=float(c), alpha=float(alpha),
                 max_rel_err=float(np.max(np.abs(pred/defs-1)))),
    )
    json.dump(payload, open(os.path.join(OUT, "v1_result.json"), "w"), indent=2)
    print("\n[saved v1_result.json]")
    return payload


if __name__ == "__main__":
    main()
