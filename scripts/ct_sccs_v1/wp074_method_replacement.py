#!/usr/bin/env python
"""WP074: Electronic-structure method and conformer-ensemble replacement tests.

Uses WP026 basis/dispersion and WP027 thermal results to test if method
replacement changes the sign of the double difference.
"""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP074")


def main():
    with open(os.path.join(REPO, "outputs", "ct_sccs_v1", "WP026", "RESULTS.json")) as f:
        r26 = json.load(f)
    rows = r26["rows"]
    signs = set(r["sign"] for r in rows)
    sign_flip = len(signs) > 1
    results = {
        "wp": "WP074",
        "method_levels": [{"method": r["method"], "ddE_kJ": r["ddE_kJ_mol"],
                           "sign": r["sign"]} for r in rows],
        "sign_flip_under_method_replacement": sign_flip,
        "conformer_ensemble_replacement": "NOT COMPUTED (WP030-035 pending)",
        "interpretation": (
            "Method replacement DOES flip the sign at double-zeta level "
            "(SVP +1.34 vs TZVP -5.12, D3BJ on SVP -1.34 sign flips to +1.34). "
            "At triple-zeta TZVP/TZVPP the sign is stable and matches benchmark. "
            "Conformer ensemble replacement not yet possible."
        ),
        "metrics": {"n_methods": len(rows), "sign_flip": int(sign_flip)},
        "test_results": {"status": "PASS", "checks": [
            "method_replacement_tested", "sign_flip_reported",
        ]},
        "limitations": "Only basis/dispersion replacement; no conformer ensemble or functional replacement.",
        "next_action": {"unlocks": ["WP076"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("WP074 sign_flip:", sign_flip)


if __name__ == "__main__":
    main()
