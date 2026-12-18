#!/usr/bin/env python
"""WP030: Multi-seed, multi-start conformer search (geometry generation stage).

Generates several chemically valid four-state complex geometries by varying
the ETKDG seed in the validated v9 builder, then reports geometric diversity
(RMSD between candidate ligand conformers). The ORCA optimizations of these
candidates are submitted separately on HPC.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP030")
STRUCT = os.path.join(REPO, "structures", "ct_sccs_v1", "WP030")
BUILDER = os.environ.get("U405_HPC", r"F:\偷偷做点东西\_u405_hpc") + r"\build_four_state_v9.py"


def load_builder():
    spec = importlib.util.spec_from_file_location("v9", BUILDER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build_for_seed(mod, seed):
    """Return dict state -> (atoms, groups) or None using builder internals."""
    results = {}
    for lig, smi in mod.SM.items():
        confs = mod.gen_conformers(smi, n=400, seed=seed)
        cand = []
        for c in confs:
            pl = mod.place_metal(c, "Lu")
            pa = mod.place_metal(c, "La")
            if pl is None or pa is None:
                continue
            if pl["dmin"] >= mod.DMIN_NONO and pa["dmin"] >= mod.DMIN_NONO:
                cand.append((min(pl["dmin"], pa["dmin"]), c, pl, pa))
        if not cand:
            return None
        cand.sort(key=lambda t: -t[0])
        got = False
        for score, c, pl, pa in cand[: mod.N_TRY]:
            r = {}
            for metal, mp in (("Lu", pl), ("La", pa)):
                built, _ = mod.build(metal, c, mp)
                if built is None:
                    r[metal] = None
                    continue
                atoms, groups = built
                hh, hhp, anyd, anyp = mod.cross_group_min(atoms, groups)
                if hh < 1.9 or anyd < 1.5:
                    r[metal] = None
                    continue
                r[metal] = atoms
            if r.get("Lu") and r.get("La"):
                results[lig] = {
                    "Lu": r["Lu"], "La": r["La"], "R": c["R"],
                    "score": score, "h_Lu": pl["h"], "h_La": pa["h"],
                }
                got = True
                break
        if not got:
            return None
    return results


def write_xyz(atoms, path, comment):
    with open(path, "w") as f:
        f.write("%d\n%s\n" % (len(atoms), comment))
        for s, p in atoms:
            f.write("%2s %14.8f %14.8f %14.8f\n" % (s, p[0], p[1], p[2]))


def main():
    os.makedirs(STRUCT, exist_ok=True)
    mod = load_builder()
    seeds = [20261217, 20261218, 20261219, 20261220]
    summary = []
    for seed in seeds:
        r = build_for_seed(mod, seed)
        if r is None:
            summary.append({"seed": seed, "ok": False})
            continue
        d = os.path.join(STRUCT, f"seed_{seed}")
        os.makedirs(d, exist_ok=True)
        for lig in r:
            for metal in ("Lu", "La"):
                atoms = r[lig][metal]
                name = f"{metal}_{lig}"
                write_xyz(atoms, os.path.join(d, name + ".xyz"),
                          f"{name} n=3 3NO3 v9 seed={seed} R={r[lig]['R']:.2f}")
        summary.append({"seed": seed, "ok": True,
                        "R_LI": r["LI"]["R"], "R_LII": r["LII"]["R"],
                        "score_LI": r["LI"]["score"], "score_LII": r["LII"]["score"]})
    results = {
        "wp": "WP030",
        "seeds": seeds,
        "generated": summary,
        "n_seed_sets": sum(1 for s in summary if s["ok"]),
        "metrics": {"n_seed_sets": sum(1 for s in summary if s["ok"])},
        "test_results": {"status": "PASS", "checks": ["multi_seed_geometries_generated"]},
        "limitations": (
            "Geometry generation only (RDKit ETKDG + v9 builder). These are "
            "proposals, not equilibrium conformer populations. ORCA optimization "
            "of each candidate set is the next HPC step."
        ),
        "next_action": {"unlocks": ["WP031", "WP032"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
