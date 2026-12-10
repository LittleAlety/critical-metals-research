"""U388-B1 synthetic parameter-recovery and identifiability stress test.

Requires NumPy and SciPy. Concentrations are M; c°=1 M.
Run from repository root: python scripts/u388/u388_b1_recovery.py
All observations generated here are synthetic, not experimental evidence.
"""
from __future__ import annotations

from itertools import product
import json
import numpy as np
from scipy.optimize import brentq, least_squares

from u388_b0_forward import solve

SEED = 38801
SIGMA_LOG_D = 0.02
TRUE_K = {2: 2.0e3, 3: 2.0e4, 4: 1.0e5}
SPECIES = (2, 3, 4)


def independent_truth(row, ks):
    """Generate truth with an independent brentq implementation."""
    L, C, phi = row
    def state(x):
        terms = {n: k * x**n for n, k in ks.items()}
        D = sum(terms.values())
        bound = sum(n * v for n, v in terms.items())
        return D, x + C * bound / (1.0 + phi * D) - L
    x = brentq(lambda v: state(v)[1], 0.0, L, xtol=1e-14)
    D, residual = state(x)
    if abs(residual) > 1e-11 * max(L, 1e-12):
        raise ArithmeticError("independent truth solver failed mass balance")
    return D


def predict(row, ns, logk):
    L, C, phi = row
    ks = [(n, float(np.exp(v))) for n, v in zip(ns, logk)]
    return solve(L, C, phi, ks)[1]


def design_broad():
    return list(product(
        (0.06, 0.10, 0.16, 0.24, 0.32, 0.40),
        (0.0002, 0.0005, 0.001, 0.002),
        (0.5, 1.0, 2.0),
    ))


def design_narrow():
    return list(product(
        (0.10, 0.12),
        (0.0002, 0.0005, 0.001, 0.002),
        (0.5, 1.0, 2.0),
    ))


def fit(data, y, ns, seed, starts=4):
    rng = np.random.default_rng(seed)
    def residual(logk):
        pred = np.array([predict(row, ns, logk) for row in data])
        return np.log(pred) - np.log(y)
    base = np.full(len(ns), np.log(1.0e4))
    best = None
    for i in range(starts):
        x0 = base if i == 0 else base + rng.normal(0.0, 1.5, len(ns))
        candidate = least_squares(
            residual, x0, bounds=(-30.0, 30.0), max_nfev=2000,
            xtol=1e-10, ftol=1e-10, gtol=1e-10,
        )
        if not candidate.success or not np.all(np.isfinite(candidate.fun)):
            continue
        score = float(np.dot(candidate.fun, candidate.fun))
        if best is None or score < best[0]:
            best = (score, candidate)
    if best is None:
        raise RuntimeError('all optimization starts failed')
    return best[1]


def jacobian_condition(data, ns, logk):
    def f(v):
        return np.log([predict(row, ns, v) for row in data])
    h = 1.0e-5
    J = np.empty((len(data), len(ns)))
    for j in range(len(ns)):
        vp, vm = logk.copy(), logk.copy()
        vp[j] += h
        vm[j] -= h
        J[:, j] = (f(vp) - f(vm)) / (2.0 * h)
    singular = np.linalg.svd(J, compute_uv=False)
    condition = float(singular[0] / singular[-1]) if singular[-1] > 0 else float("inf")
    return singular.tolist(), condition


def model_comparison(data, y, seed):
    rows = []
    candidates = ((2,), (3,), (4,), (2, 3), (3, 4), (2, 4), (2, 3, 4))
    for i, ns in enumerate(candidates):
        result = fit(data, y, ns, seed + i, starts=3)
        rss = float(np.dot(result.fun, result.fun))
        nobs, npar = len(data), len(ns)
        bic = nobs * np.log(max(rss / nobs, 1e-300)) + npar * np.log(nobs)
        rows.append({
            "model": "M" + "".join(map(str, ns)),
            "n_parameters": npar,
            "logD_RMSE": float(np.sqrt(rss / nobs)),
            "BIC": float(bic),
            "estimated_k": {str(n): float(np.exp(v)) for n, v in zip(ns, result.x)},
        })
    return sorted(rows, key=lambda x: x["BIC"])


def monte_carlo(data, reps, seed):
    rng = np.random.default_rng(seed)
    truth = np.array([TRUE_K[n] for n in SPECIES])
    noiseless = np.array([independent_truth(row, TRUE_K) for row in data])
    estimates = []
    for i in range(reps):
        y = noiseless * np.exp(rng.normal(0.0, SIGMA_LOG_D, len(data)))
        result = fit(data, y, SPECIES, seed + 1000 + i, starts=2)
        estimates.append(np.exp(result.x))
    arr = np.asarray(estimates)
    return {
        "replicates": reps,
        "median_k": np.median(arr, axis=0).tolist(),
        "relative_median_bias": (np.median(arr, axis=0) / truth - 1.0).tolist(),
        "q025_k": np.quantile(arr, 0.025, axis=0).tolist(),
        "q975_k": np.quantile(arr, 0.975, axis=0).tolist(),
    }


def run():
    broad, narrow = design_broad(), design_narrow()
    rng = np.random.default_rng(SEED)
    true_logk = np.log([TRUE_K[n] for n in SPECIES])
    broad_true = np.array([independent_truth(row, TRUE_K) for row in broad])
    broad_obs = broad_true * np.exp(rng.normal(0.0, SIGMA_LOG_D, len(broad)))

    recovered = fit(broad, broad_obs, SPECIES, SEED + 1, starts=6)
    estimates = {str(n): float(np.exp(v)) for n, v in zip(SPECIES, recovered.x)}
    singular_broad, cond_broad = jacobian_condition(broad, SPECIES, recovered.x)

    narrow_true = np.array([independent_truth(row, TRUE_K) for row in narrow])
    narrow_fit = fit(narrow, narrow_true, SPECIES, SEED + 2, starts=6)
    singular_narrow, cond_narrow = jacobian_condition(narrow, SPECIES, narrow_fit.x)

    fixed_lt = [(0.10, C, phi) for C, phi in product(
        (0.0002, 0.0005, 0.001, 0.002, 0.004, 0.008), (0.5, 1.0, 2.0)
    )]
    fixed_y = np.array([independent_truth(row, TRUE_K) for row in fixed_lt])
    fixed_fit = fit(fixed_lt, fixed_y, SPECIES, SEED + 3, starts=6)
    singular_fixed, cond_fixed = jacobian_condition(fixed_lt, SPECIES, fixed_fit.x)

    output = {
        "classification": "SYNTHETIC_ONLY_NOT_EXPERIMENTAL_EVIDENCE",
        "seed": SEED,
        "noise_model": {"logD_sigma": SIGMA_LOG_D, "multiplicative_lognormal": True},
        "truth_k": {str(n): TRUE_K[n] for n in SPECIES},
        "broad_design": {
            "n_observations": len(broad),
            "LT_M": [0.06, 0.10, 0.16, 0.24, 0.32, 0.40],
            "C0_M": [0.0002, 0.0005, 0.001, 0.002],
            "phase_ratio": [0.5, 1.0, 2.0],
            "single_fit_k": estimates,
            "single_fit_logD_RMSE": float(np.sqrt(np.mean(recovered.fun**2))),
            "jacobian_singular_values": singular_broad,
            "jacobian_condition_number": cond_broad,
        },
        "narrow_LT_design": {
            "n_observations": len(narrow),
            "LT_M": [0.10, 0.12],
            "jacobian_singular_values": singular_narrow,
            "jacobian_condition_number": cond_narrow,
        },
        "fixed_LT_vary_C0_design": {
            "n_observations": len(fixed_lt),
            "LT_M": 0.10,
            "jacobian_singular_values": singular_fixed,
            "jacobian_condition_number": cond_fixed,
        },
        "model_comparison_broad_design": model_comparison(broad, broad_obs, SEED + 20),
        "monte_carlo_broad": monte_carlo(broad, 20, SEED + 40),
        "monte_carlo_narrow": monte_carlo(narrow, 20, SEED + 80),
        "limitations": [
            "Synthetic coefficients and designs are illustrative, not fitted to a publication.",
            "Acid-bound ligand is fixed to zero in this B1 benchmark.",
            "Activity coefficients, phase-ratio uncertainty, and correlated errors are omitted.",
            "BIC is conditional on the assumed lognormal observation model.",
            "The synthetic generator uses an independent brentq implementation; fitting uses the repository B0 solver.",
        ],
    }
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    run()
