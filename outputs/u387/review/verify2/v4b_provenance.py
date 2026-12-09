# -*- coding: utf-8 -*-
"""
V4b  Provenance hunt for "0.2911 (sigma1=3.381, sigma2=0.984)".

U387-B line 62 attributes this to "real Stamberga data". My direct computation
on U37_DISTRIBUTION_MATRIX_WIDE.csv gives sigma1=2.885, sigma2=2.102 (D space)
or 2.762/1.745 (lnD space) -- neither matches. So I try every plausible variant
until the exact pair (3.381, 0.984) reappears, and report what it actually was.

This matters: if 0.2911 came from a different matrix/subset/transform than the
one Lead now quotes, then both the original claim AND Lead's refutation need the
provenance pinned down.
"""
from __future__ import annotations

import csv
import io
import json
import os

import numpy as np

OUT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(OUT, "..", "..", "..", ".."))
WIDE = os.path.join(ROOT, "outputs", "u37", "U37_DISTRIBUTION_MATRIX_WIDE.csv")
LONG = os.path.join(ROOT, "outputs", "u37", "U37_DISTRIBUTION_MATRIX.csv")
TARGET = (3.381, 0.984)


def sv(M):
    return np.linalg.svd(np.asarray(M, float), compute_uv=False)


def dcenter_complete(M):
    M = np.asarray(M, float)
    return (M - M.mean(1, keepdims=True) - M.mean(0, keepdims=True) + M.mean())


def masked_dcenter(Y):
    Y = np.asarray(Y, float)
    W = np.isfinite(Y)
    Z = np.where(W, Y, 0.0)
    nr = W.sum(1, keepdims=True); nc = W.sum(0, keepdims=True)
    row = np.divide(Z.sum(1, keepdims=True), np.maximum(nr, 1))
    col = np.divide(Z.sum(0, keepdims=True), np.maximum(nc, 1))
    g = Z.sum() / max(W.sum(), 1)
    return np.where(W, Z - row - col + g, 0.0)


def load_wide():
    rows = list(csv.DictReader(io.open(WIDE, encoding="utf-8")))
    ligs = [c for c in rows[0] if c != "element"]
    D = np.full((len(rows), len(ligs)), np.nan)
    for i, r in enumerate(rows):
        for j, c in enumerate(ligs):
            v = (r.get(c, "") or "").strip()
            if v and v not in ("NA", "NaN", "nan"):
                try:
                    f = float(v)
                    if f > 0:
                        D[i, j] = f
                except ValueError:
                    pass
    return D, [r["element"] for r in rows], ligs


def load_long():
    """Long format: element, Z, ligand, logD.  logD is ALREADY log10 or ln?"""
    rows = list(csv.DictReader(io.open(LONG, encoding="utf-8")))
    elems = sorted({r["element"] for r in rows},
                   key=lambda e: int(next(x["Z"] for x in rows if x["element"] == e)))
    ligs = sorted({int(r["ligand"]) for r in rows})
    M = np.full((len(elems), len(ligs)), np.nan)
    ei = {e: i for i, e in enumerate(elems)}
    li = {l: j for j, l in enumerate(ligs)}
    for r in rows:
        try:
            M[ei[r["element"]], li[int(r["ligand"])]] = float(r["logD"])
        except (ValueError, KeyError):
            pass
    return M, elems, ligs


def report(name, M, note=""):
    W = np.isfinite(M)
    if W.sum() == 0:
        return None
    I = masked_dcenter(M)
    s = sv(I)
    if s.size < 2 or s[0] <= 0:
        return None
    d1, d2 = abs(s[0]-TARGET[0]), abs(s[1]-TARGET[1])
    hit = d1 < 0.02 and d2 < 0.02
    print(f"  {name:<44} shape={str(M.shape):>9} obs={W.mean():5.1%} "
          f"s1={s[0]:8.4f} s2={s[1]:8.4f} s2/s1={s[1]/s[0]:8.4f}"
          f"{'   <<< MATCH' if hit else ''}")
    return dict(name=name, shape=list(M.shape), obs=float(W.mean()),
                s1=float(s[0]), s2=float(s[1]), ratio=float(s[1]/s[0]), hit=hit)


def main():
    print("=" * 100)
    print("V4b  Where did 0.2911 (sigma1=3.381, sigma2=0.984) come from?")
    print("=" * 100)
    D, elems, ligs = load_wide()
    W = np.isfinite(D)
    print(f"\nWIDE matrix: {D.shape}, elements={len(elems)}, ligands={len(ligs)}, "
          f"obs={W.mean():.1%}")

    cands = []
    print("\n  --- variants on the WIDE matrix ---")
    cands.append(report("D, masked dcenter", D))
    cands.append(report("lnD, masked dcenter", np.where(W, np.log(np.where(W, D, 1.0)), np.nan)))
    cands.append(report("D, zero-fill dcenter", dcenter_complete(np.where(W, D, 0.0))))
    cands.append(report("lnD, zero-fill dcenter", dcenter_complete(np.where(W, np.log(np.where(W, D, 1.0)), 0.0))))
    # raw (no centring) -- a rank analysis of the raw matrix
    for nm, M in (("D, RAW (no centring)", D), ("lnD, RAW (no centring)",
                  np.where(W, np.log(np.where(W, D, 1.0)), np.nan))):
        I = np.where(np.isfinite(M), M, 0.0)
        s = sv(I)
        print(f"  {nm:<44} shape={str(M.shape):>9} obs={W.mean():5.1%} "
              f"s1={s[0]:8.4f} s2={s[1]:8.4f} s2/s1={s[1]/s[0]:8.4f}")
        cands.append(dict(name=nm, s1=float(s[0]), s2=float(s[1]),
                          ratio=float(s[1]/s[0]), hit=False))
    # log10(D) instead of ln(D)
    cands.append(report("log10(D), masked dcenter",
                        np.where(W, np.log10(np.where(W, D, 1.0)), np.nan)))
    # drop rows with any missing (complete-case)
    ro = W.all(axis=1); co = W.all(axis=0)
    if ro.sum() >= 2 and co.sum() >= 2:
        Dc = D[np.ix_(ro, co)]
        cands.append(report(f"complete-case D ({ro.sum()}x{co.sum()})",
                            Dc))
        cands.append(report(f"complete-case lnD ({ro.sum()}x{co.sum()})",
                            np.log(Dc)))

    print("\n  --- variants on the LONG matrix (U37_DISTRIBUTION_MATRIX.csv) ---")
    L, le, ll = load_long()
    print(f"  long matrix: {L.shape}, elements={le[:4]}..., ligands={ll}")
    cands.append(report("long logD, masked dcenter", L))
    cands.append(report("long 10**logD, masked dcenter", np.power(10.0, L)))
    cands.append(report("long exp(logD), masked dcenter", np.exp(L)))

    print("\n  --- submatrices: does dropping a ligand/row reproduce it? ---")
    best = None
    for drop_c in range(D.shape[1]):
        keep = [j for j in range(D.shape[1]) if j != drop_c]
        sub = D[:, keep]
        I = masked_dcenter(sub); s = sv(I)
        if s.size < 2 or s[0] <= 0:
            continue
        d = abs(s[0]-TARGET[0]) + abs(s[1]-TARGET[1])
        if best is None or d < best[0]:
            best = (d, ligs[drop_c] if drop_c < len(ligs) else drop_c,
                    s[0], s[1], s[1]/s[0])
        if abs(s[0]-TARGET[0]) < 0.05:
            print(f"  drop column {ligs[drop_c]:<12} -> s1={s[0]:.4f} "
                  f"s2={s[1]:.4f} s2/s1={s[1]/s[0]:.4f}   <<< close")
    print(f"  closest single-column drop: drop {best[1]} -> s1={best[2]:.4f} "
          f"s2={best[3]:.4f} ratio={best[4]:.4f}")

    hits = [c for c in cands if c and c.get("hit")]
    print("\n" + "=" * 100)
    if hits:
        print("EXACT MATCH FOUND:")
        for h in hits:
            print(f"  {h['name']}: s1={h['s1']:.4f} s2={h['s2']:.4f} "
                  f"ratio={h['ratio']:.6f}")
    else:
        print("NO variant reproduces sigma1=3.381, sigma2=0.984 exactly.")
        print("Reported values from U387-B line 62 therefore cannot be regenerated")
        print("from either shipped data file with any standard pipeline variant.")
        print("Closest candidates by sigma1:")
        for c in sorted([c for c in cands if c], key=lambda x: abs(x["s1"]-3.381))[:4]:
            print(f"  {c['name']:<44} s1={c['s1']:.4f} s2={c['s2']:.4f} "
                  f"ratio={c['ratio']:.4f}")
    def clean(c):
        return {k: (bool(v) if isinstance(v, (np.bool_, bool)) else
                    float(v) if isinstance(v, (np.floating, float)) else
                    int(v) if isinstance(v, (np.integer, int)) else v)
                for k, v in c.items()}

    json.dump(dict(candidates=[clean(c) for c in cands if c],
                   hits=[clean(h) for h in hits]),
              open(os.path.join(OUT, "v4b_result.json"), "w"), indent=2)
    print("\n[saved v4b_result.json]")


if __name__ == "__main__":
    main()
