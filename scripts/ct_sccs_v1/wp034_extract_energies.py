#!/usr/bin/env python
"""Extract optimized multi-seed energies from HPC outputs into seed_energies.json.

Reads a local copy of the HPC .out files (or a provided directory) and pulls
the final single-point energy of each seed_YYYYMMDD_STATE job. Also records
whether HURRAY (converged) was seen.
"""
from __future__ import annotations

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP034")
IN_DIR = os.environ.get("MSEED_OUT_DIR", os.path.join(REPO, "calculations", "ct_sccs_v1", "WP030", "hpc_out"))


def parse(path):
    txt = open(path, encoding="utf-8", errors="replace").read()
    es = re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", txt)
    return {
        "energy_hartree": float(es[-1]) if es else None,
        "converged": "HURRAY" in txt or "THE OPTIMIZATION HAS CONVERGED" in txt,
        "terminated_normally": "ORCA TERMINATED NORMALLY" in txt,
    }


def main():
    d = IN_DIR
    if not os.path.isdir(d):
        print("no HPC output dir", d)
        return
    energies = {}
    meta = {}
    for fn in sorted(os.listdir(d)):
        m = re.match(r"seed_(\d+)_(La|Lu)_(LI|LII)\.out$", fn)
        if not m:
            continue
        seed, metal, lig = m.groups()
        st = f"{metal}_{lig}"
        r = parse(os.path.join(d, fn))
        if r["energy_hartree"] is not None:
            energies.setdefault(st, {})[seed] = r["energy_hartree"]
            meta.setdefault(st, {})[seed] = {k: v for k, v in r.items() if k != "energy_hartree"}
    out = os.path.join(OUT, "seed_energies.json")
    os.makedirs(OUT, exist_ok=True)
    json.dump({"energies": energies, "meta": meta},
              open(out, "w", encoding="utf-8"), indent=2)
    print("extracted", {k: len(v) for k, v in energies.items()})


if __name__ == "__main__":
    main()
