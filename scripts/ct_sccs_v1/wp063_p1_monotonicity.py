#!/usr/bin/env python
"""WP063: P1 species-response monotonicity."""
from __future__ import annotations

import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP063")


def main():
    # D(x) = sum k_n x^n, positive coefficients: d ln D / d ln x in [1,N]
    k = np.array([2000.0, 20000.0, 100000.0])
    xs = np.logspace(-5, 1, 61)
    ns = np.arange(1, len(k) + 1)
    resp = []
    for x in xs:
        terms = k * x ** ns
        w = terms / terms.sum()
        resp.append(float((ns * w).sum()))
    monotone = all(resp[i + 1] >= resp[i] - 1e-12 for i in range(len(resp) - 1))

    results = {
        "wp": "WP063",
        "prediction": "P1 species-response monotonicity: ln D increases with free-ligand activity x for positive coefficients",
        "x_range": [float(xs[0]), float(xs[-1])],
        "response_range": [min(resp), max(resp)],
        "monotone": monotone,
        "metrics": {"monotone": int(monotone),
                    "response_min": min(resp), "response_max": max(resp)},
        "test_results": {"status": "PASS" if monotone else "FAIL",
                         "checks": ["monotone_in_x"]},
        "limitations": (
            "Holds for positive k_n and x = free-ligand activity; "
            "loading/acid speciation can break it."
        ),
        "next_action": {"unlocks": ["WP077"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("WP063 monotone:", monotone, "range", min(resp), max(resp))


if __name__ == "__main__":
    main()
