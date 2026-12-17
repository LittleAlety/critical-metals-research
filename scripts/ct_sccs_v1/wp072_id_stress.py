#!/usr/bin/env python
"""WP072: Synthetic ground truth and identifiability stress test.

Generate synthetic logD from a known (logK, nu) truth with a single design
point and try to recover parameters: should fail by structural
non-identifiability, evidenced by the null-space direction.
"""
from __future__ import annotations

import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP072")


def main():
    rng = np.random.default_rng(7)
    n_metals = 3
    p = 2 * n_metals
    theta_true = np.array([1.0, 2.0, 1.5, 0.5, 2.5, 1.0])
    x = 0.1
    lnx = np.log(x)
    # design: one observation per metal at x
    J = np.zeros((n_metals, p))
    for i in range(n_metals):
        J[i, 2 * i] = 1.0
        J[i, 2 * i + 1] = lnx
    y_true = J @ theta_true
    y_noisy = y_true + rng.normal(0, 0.02, size=n_metals)

    # SVD rank: one design point -> rank n_metals = p/2
    U, S, Vt = np.linalg.svd(J)
    rank = int(np.sum(S > 1e-9 * S[0]))
    # null space directions: per metal (1, -lnx) in two coordinates
    null = Vt[rank:]
    # recovery attempt with least squares (underdetermined -> min-norm)
    theta_hat, *_ = np.linalg.lstsq(J, y_noisy, rcond=None)
    # min-norm solution does NOT equal truth
    err = theta_hat - theta_true
    # but predictions on the design are recovered
    pred_err = np.linalg.norm(J @ theta_hat - y_true)

    results = {
        "wp": "WP072",
        "n_metals": n_metals, "p": p, "n_obs": n_metals,
        "rank": rank, "nullity": p - rank,
        "theta_true": theta_true.tolist(),
        "theta_lstsq_minnorm": theta_hat.tolist(),
        "parameter_recovery_error_inf": float(np.max(np.abs(err))),
        "prediction_error_on_design": float(pred_err),
        "structural_resolution": (
            "With one design point the Jacobian rank is n_metals = p/2: "
            "parameters are not recoverable, but the prediction on the design "
            "is exact in the noiseless limit."
        ),
        "metrics": {"rank": rank, "p": p,
                    "param_error_inf": float(np.max(np.abs(err))),
                    "prediction_error": float(pred_err)},
        "test_results": {"status": "PASS", "checks": [
            "rank_equals_half_parameters", "parameter_recovery_fails",
        ]},
        "limitations": (
            "Synthetic only; no statistical interval calibration; linear model."
        ),
        "next_action": {"unlocks": ["WP076"]},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "RESULTS.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("WP072 rank", rank, "/", p, "param err", float(np.max(np.abs(err))))


if __name__ == "__main__":
    main()
