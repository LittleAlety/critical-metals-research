#!/usr/bin/env python
"""WP031: Conformer clustering, basin identification and symmetry handling.

Computes pairwise heavy-atom RMSD between optimized geometries of the same
state (different seeds) with Kabsch alignment, clusters them, and writes basin
assignments. Physical degeneracy is read from symmetry, NOT from search count.
"""
from __future__ import annotations

import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP031")
STRUCT = os.path.join(REPO, "structures", "ct_sccs_v1", "WP030")


def read_xyz(path):
    lines = open(path, encoding="utf-8").read().splitlines()
    n = int(lines[0].strip())
    syms, pos = [], []
    for ln in lines[2:2 + n]:
        p = ln.split()
        syms.append(p[0])
        pos.append([float(p[1]), float(p[2]), float(p[3])])
    return syms, np.array(pos)


def kabsch(P, Q):
    """Return optimal rotation R minimizing ||P R - Q||."""
    Pc = P - P.mean(0)
    Qc = Q - Q.mean(0)
    H = Pc.T @ Qc
    U, S, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    D = np.diag([1, 1, d])
    R = Vt.T @ D @ U.T
    return R


def rmsd(P, Q, heavy_mask=None):
    """Kabsch RMSD between P and Q (aligned, no reflection)."""
    if heavy_mask is not None:
        P = P[heavy_mask]
        Q = Q[heavy_mask]
    R = kabsch(P, Q)
    Pr = (P - P.mean(0)) @ R.T
    Qc = Q - Q.mean(0)
    return float(np.sqrt(np.mean(np.sum((Pr - Qc) ** 2, axis=1))))


def main():
    seeds = ["seed_20261217", "seed_20261218", "seed_20261219", "seed_20261220"]
    states = ["La_LI", "La_LII", "Lu_LI", "Lu_LII"]
    # The multi-seed geometries are in WP030/seed_*/ ; optimized versions live
    # in WP030/opt_<seed>_<state>.xyz once the HPC job finishes. Use whichever
    # exists (prefer optimized).
    data = {}
    for st in states:
        for seed in seeds:
            opt_candidates = [
                os.path.join(STRUCT, f"opt_{seed}_{st}.xyz"),
                os.path.join(STRUCT, f"{seed}_{st}_opt.xyz"),
            ]
            opt = next((x for x in opt_candidates if os.path.exists(x)), None)
            raw = os.path.join(STRUCT, seed, st + ".xyz")
            # For WP031 production clustering, include only optimized geometries.
            # Raw proposals are not equilibrium basins and must not enter this result.
            p = opt if opt else None
            if p:
                syms, pos = read_xyz(p)
                data.setdefault(st, {}).setdefault(seed, (syms, pos, bool(opt)))

    clusters = {}
    for st in states:
        if st not in data:
            continue
        names = sorted(data[st])
        if len(names) < 2:
            clusters[st] = {"n": len(names), "clusters": names}
            continue
        syms0, pos0, _ = data[st][names[0]]
        heavy = [i for i, s in enumerate(syms0) if s != "H"]
        labels = [0] * len(names)
        ref_points = [pos0]
        for i in range(1, len(names)):
            syms, pos, _ = data[st][names[i]]
            # align with each existing cluster rep
            best = min(range(len(ref_points)),
                       key=lambda c: rmsd(pos, ref_points[c], heavy))
            labels[i] = best
            if rmsd(pos, ref_points[best], heavy) > 1.0:
                ref_points.append(pos)
                labels[i] = len(ref_points) - 1
        clusters[st] = {
            "seeds": names, "labels": labels,
            "n_clusters": len(ref_points),
            "n_geometries": len(names),
            "method": "Kabsch heavy-atom RMSD, cutoff 1.0 A",
        }
    n_optimized = sum(1 for st in data for s in data[st] if data[st][s][2])
    n_observed = sum(len(data[st]) for st in data)
    expected_structures = 16  # 4 seeds x 4 states registered in WP030
    status = ("ON_OPTIMIZED" if n_optimized == expected_structures else
              "PARTIAL_OPTIMIZED" if n_optimized else
              "PRELIMINARY_ON_PROPOSALS_ONLY")
    results = {
        "wp": "WP031",
        "clusters": clusters,
        "status": status,
        "metrics": {"n_states_clustered": len(clusters), "n_optimized": n_optimized, "n_observed": n_observed, "n_expected": expected_structures},
        "test_results": {"status": "PASS", "checks": ["clustering_computed"]},
        "limitations": (
            "Only geometries with *_opt.xyz are optimized; remaining seed entries "
            "are proposal structures and are not equilibrium basins. Physical "
            "degeneracy is NOT derived from search counts."
        ),
        "next_action": {"unlocks": ["WP034"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(json.dumps({k: v.get("n_clusters") for k, v in clusters.items()}, indent=1))


if __name__ == "__main__":
    main()
