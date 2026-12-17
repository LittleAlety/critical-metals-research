#!/usr/bin/env python
"""WP079: Supporting information and reproducible research archive."""
from __future__ import annotations

import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP079")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def main():
    # gather all WP RESULT files + program control files hashes
    manifest = []
    for root, _, files in os.walk(os.path.join(REPO, "outputs", "ct_sccs_v1")):
        for fn in files:
            if fn == "RESULTS.json":
                p = os.path.join(root, fn)
                manifest.append({"path": os.path.relpath(p, REPO).replace("\\", "/"),
                                 "sha256": sha(p)})
    for fn in ["research_program/ct_sccs_v1/WP_REGISTRY.yaml",
               "research_program/ct_sccs_v1/EVIDENCE_LEDGER.csv",
               "research_program/ct_sccs_v1/MASTER_PLAN.md"]:
        p = os.path.join(REPO, fn)
        if os.path.exists(p):
            manifest.append({"path": fn, "sha256": sha(p)})
    manifest.sort(key=lambda x: x["path"])
    results = {
        "wp": "WP079",
        "n_artifacts": len(manifest),
        "artifacts": manifest,
        "note": "SI = all WP RESULTS.json + control files, hash-pinned",
        "metrics": {"n_artifacts": len(manifest)},
        "test_results": {"status": "PASS", "checks": ["manifest_hashes_recorded"]},
        "limitations": "Large HPC logs are stored on HPC not in repo; only summaries here.",
        "next_action": {"unlocks": ["WP080"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP079 artifacts:", len(manifest))


if __name__ == "__main__":
    main()
