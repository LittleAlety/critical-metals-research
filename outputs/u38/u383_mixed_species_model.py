#!/usr/bin/env python3
"""U383 mixed-species DGA slope model.

CALIBER_CARD (7 fields)
question: Can coexistence of ML2 and ML3 explain a non-integer apparent ligand order?
data: Synthetic dimensionless activities only; no experimental data are fitted.
denominator: User-specified positive a_L grid; default 200 logarithmically spaced points.
unit: Dimensionless activities and dimensionless model D under a declared standard-state convention.
method: Evaluate D=K2*aL**2+K3*aL**3 and analytic first/second derivatives with respect to ln(aL).
exclusions: No acid adduct, water adduct, aggregation, ligand depletion, or activity-coefficient model; fixed nitrate activity is absorbed into K2/K3.
decision: Mathematical identifiability demonstration only; not experimental validation.
"""
from __future__ import annotations
import argparse
import json
import math
from pathlib import Path


def evaluate(a_l: float, k2: float, k3: float) -> dict[str, float]:
    if not all(math.isfinite(x) and x > 0 for x in (a_l, k2, k3)):
        raise ValueError("a_L, K2 and K3 must be finite and positive")
    d2 = k2 * a_l**2
    d3 = k3 * a_l**3
    d = d2 + d3
    x = d3 / d2
    n_eff = (2*d2 + 3*d3) / d
    curvature = x / (1+x)**2
    return {
        "a_L": a_l, "D2_contribution": d2, "D3_contribution": d3,
        "D_total": d, "fraction_ML3": d3/d,
        "n_eff": n_eff, "curvature_lnD_vs_ln_aL": curvature,
    }


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--k2", type=float, default=1.0)
    p.add_argument("--k3", type=float, default=1.0)
    p.add_argument("--amin", type=float, default=1e-3)
    p.add_argument("--amax", type=float, default=1e1)
    p.add_argument("--n", type=int, default=200)
    p.add_argument("--out", type=Path, default=Path("u383_synthetic_demo.json"))
    a = p.parse_args()
    if a.n < 3 or a.amin <= 0 or a.amax <= a.amin:
        raise ValueError("Require n>=3 and 0<amin<amax")
    grid = [a.amin * (a.amax/a.amin)**(i/(a.n-1)) for i in range(a.n)]
    rows = [evaluate(x, a.k2, a.k3) for x in grid]
    crossover = a.k2/a.k3
    result = {
        "status": "SYNTHETIC_MODEL_DEMONSTRATION_NOT_EXPERIMENTAL",
        "model": "D=K2*aL^2+K3*aL^3",
        "parameters": {"K2": a.k2, "K3": a.k3},
        "crossover_activity": crossover,
        "rows": rows,
        "analytic_bounds": {
            "n_eff_min": min(r["n_eff"] for r in rows),
            "n_eff_max": max(r["n_eff"] for r in rows),
            "curvature_max_theoretical": 0.25,
        },
        "limitations": [
            "Activities are dimensionless and standard-state dependent.",
            "Fixed nitrate activity and activity coefficients are absorbed into K2/K3.",
            "No free-ligand mass balance, acid adduct, water adduct, aggregation or kinetics.",
            "This synthetic calculation does not establish coexistence of ML2 and ML3 in any real system."
        ]
    }
    a.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
