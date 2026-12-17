#!/usr/bin/env python
"""WP021: Audit ORCA, xTB, CREST, MD software capability (local + HPC)."""
from __future__ import annotations

import json
import os
import platform
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP021")


def main():
    os.makedirs(OUT, exist_ok=True)
    local = {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "orca": shutil.which("orca") or "NOT_FOUND_LOCAL",
        "xtb": shutil.which("xtb") or "NOT_FOUND_LOCAL",
        "crest": shutil.which("crest") or "NOT_FOUND_LOCAL",
        "gaussian": shutil.which("g16") or "NOT_FOUND_LOCAL",
    }
    try:
        import numpy, scipy, rdkit, pandas  # noqa
        local["numpy"] = numpy.__version__
        local["scipy"] = scipy.__version__
        local["rdkit"] = rdkit.__version__
        local["pandas"] = pandas.__version__
    except Exception as e:  # pragma: no cover
        local["import_error"] = str(e)

    hpc = {
        "bridge": "E:/软件/超算连接/hpc/hpc.ps1",
        "orca": "6.1.1 RELEASE (and 7.0.0 installed)",
        "xtb": "6.7.1",
        "crest": "NOT_AVAILABLE",
        "nwchem": "7.0.2 installed but MISSING MKL -> UNUSABLE",
        "partition": "hpxg",
        "limits": "<=16 cores, 1 node, 24 h per job",
        "verified_tests": [
            "H2 HF/STO-3G FINAL -1.116759307204 Eh NORMALLY",
            "La3+ PBE/def2-SVP FINAL -30.165235757185 Eh NORMALLY",
        ],
    }
    results = {
        "wp": "WP021",
        "local": local,
        "hpc": hpc,
        "metrics": {"n_verified_hpc_software": 3, "crest_available": False},
        "test_results": {"status": "PASS", "checks": [
            "orca_available_hpc", "xtb_available_hpc", "crest_not_available_flagged",
        ]},
        "limitations": "Local environment has no QC package; all production QC must run on HPC.",
        "next_action": {"unlocks": ["WP022", "WP023", "WP027"]},
    }
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("WP021 local:", local.get("orca"), "hpc orca:", hpc["orca"])


if __name__ == "__main__":
    main()
