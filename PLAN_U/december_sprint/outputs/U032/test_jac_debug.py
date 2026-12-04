"""Debug script: reproduce user's identifiability check with independent implementation.
"""
import numpy as np
from scipy.optimize import brentq
from scipy.special import logsumexp
from scipy.linalg import svd

LN10 = np.log(10.0)


class M1SolverV2:
    """M1 solver with per-metal logK (shape (n_metals, n_states))."""

    def __init__(self, stoich, logK, theta=1.0):
        self.n = np.asarray(stoich, float)
        self.logK = np.asarray(logK, float)
        self.theta = float(theta)

    def state(self, l, n_metals):
        l = max(float(l), 0.0)
        if l == 0.0 and np.all(self.n > 0):
            return np.zeros(n_metals), np.zeros(n_metals), np.zeros(n_metals)
        l = max(l, 1e-300)
        if self.logK.ndim == 1:
            log_w = self.logK[None, :] + self.n[None, :] * np.log(l)
        else:
            log_w = self.logK + self.n[None, :] * np.log(l)
        logD = logsumexp(log_w, axis=1)
        w = np.exp(log_w - logD[:, None])
        D = np.exp(logD)
        nbar = np.sum(w * self.n[None, :], axis=1)
        frac = self.theta * D / (1.0 + self.theta * D)
        return D, nbar, frac

    def balance(self, l, L_T):
        D, nbar, frac = self.state(l, n_metals=D.shape[0] if hasattr(D, 'shape') else 1)
        metal_term = np.sum(frac * nbar) / self.theta
        return l + metal_term - L_T

    def solve(self, L_T, feed):
        feed = np.asarray(feed, float)
        n_metals = feed.shape[0]

        def state_wrapper(l):
            return self.state(l, n_metals)

        def bal(l):
            D, nbar, frac = state_wrapper(l)
            return l + np.sum(frac * nbar) / self.theta - L_T

        if L_T == 0:
            D, nbar, frac = state_wrapper(0.0)
            return 0.0, D, frac, 0.0

        lo, hi = 0.0, L_T
        for _ in range(200):
            if bal(hi) > 0:
                break
            hi *= 2.0
        root = brentq(bal, lo, hi, xtol=1e-13, rtol=1e-12)
        D, nbar, frac = state_wrapper(root)
        return root, D, frac, bal(root)

    def jacobian(self, L_T, feed, eps=1e-8):
        feed = np.asarray(feed, float)
        n_metals = feed.shape[0]
        base_l, base_D, base_frac, _ = self.solve(L_T, feed)
        base_logD = np.log10(base_D)
        n_states = self.n.size
        J = np.zeros((n_metals, n_states))
        for j in range(n_states):
            if self.logK.ndim == 1:
                dK = self.logK.copy()
                dK[j] += eps
            else:
                dK = self.logK.copy()
                dK[:, j] += eps
            solver = M1SolverV2(self.n, dK, self.theta)
            _, pert_D, _, _ = solver.solve(L_T, feed)
            pert_logD = np.log10(pert_D)
            J[:, j] = (pert_logD - base_logD) / eps
        return J


def main():
    print("=== Debug Jacobian ===")
    theta = 1.0
    feed = np.array([0.01, 0.02, 0.015])
    L_T = 0.05
    logK_base = np.array([2.0, 1.0, 1.5, 0.8])
    eps = 1e-7

    for n_states in ([2], [2, 3], [2, 3, 4]):
        n = len(n_states)
        stoich = np.array(n_states, float)
        # Per-metal logK
        logK = np.tile(logK_base[:n], (3, 1))
        solver = M1SolverV2(stoich, logK, theta)
        J = solver.jacobian(L_T, feed, eps=eps)
        s = np.linalg.svd(J, compute_uv=False)
        cond = float(s[0] / s[-1]) if s[-1] > 0 else np.inf
        print(f"\nn_states={n_states}")
        print(f"  J shape: {J.shape}")
        print(f"  J:\n{J}")
        print(f"  singular values: {s}")
        print(f"  min_sv: {s[-1]:.6e}, cond: {cond:.2f}")


if __name__ == "__main__":
    main()
