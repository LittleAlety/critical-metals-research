#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
U051.1: CPFE Mathematics & Numerical Audit v2
Fixes:
1. Proper FIM computation using parameter Jacobian J_theta, not response matrix J
2. Adaptive h selection for FD
3. Full verification of both rank-1 and identifiability conclusions
"""

import numpy as np
import pandas as pd
import json
import os
import sys
from scipy.optimize import brentq
from scipy.linalg import svd, pinv

sys.path.insert(0, 'F:/偷偷做点东西/Critical-Metals-Research-v0.2/scripts')

# =============================================================================
# CPFE Model (independent implementation)
# =============================================================================

class CPFEModel:
    def __init__(self, logK, nu, theta=1.0):
        self.logK = np.atleast_2d(np.asarray(logK, float))
        self.nu = np.atleast_2d(np.asarray(nu, float))
        self.n_metals, self.n_states = self.logK.shape
        self.theta = float(theta)
    
    def D_and_nu_bar(self, l):
        l = max(float(l), 1e-300)
        lnl = np.log(l)
        with np.errstate(divide='ignore'):
            logw = self.logK + self.nu * lnl
        mx = np.max(logw, axis=1, keepdims=True)
        ex = np.exp(logw - mx)
        S = ex.sum(axis=1, keepdims=True)
        logD = (mx + np.log(S)).ravel()
        w = ex / S
        D = np.exp(logD)
        nubar = (w * self.nu).sum(axis=1)
        return D, nubar, w
    
    def fractions(self, l):
        D, nubar, _ = self.D_and_nu_bar(l)
        f = self.theta * D / (1.0 + self.theta * D)
        return D, nubar, f
    
    def ligand_balance(self, l, L_T, C0):
        D, nubar, f = self.fractions(l)
        metal_term = float(np.sum(C0 * f * nubar)) / self.theta
        return (l + metal_term - L_T)
    
    def solve(self, L_T, C0, tol=1e-14):
        C0 = np.asarray(C0, float)
        if L_T <= 0:
            return dict(l=0.0, D=np.zeros_like(C0), nubar=np.zeros(self.n_metals),
                        f=np.zeros_like(C0), C_aq=C0, C_org=np.zeros_like(C0),
                        residual=0.0, converged=True)
        
        lo, hi = 0.0, float(L_T)
        for _ in range(200):
            if self.ligand_balance(hi, L_T, C0) > 0:
                break
            hi *= 2.0
            if hi > L_T * 1e12:
                raise RuntimeError("failed to bracket free ligand")
        
        l = brentq(lambda x: self.ligand_balance(x, L_T, C0), lo, hi, xtol=tol, rtol=tol, maxiter=2000)
        D, nubar, f = self.fractions(l)
        C_aq = C0 / (1.0 + self.theta * D)
        C_org = D * C_aq
        return dict(l=l, D=D, nubar=nubar, f=f, C_aq=C_aq, C_org=C_org,
                    residual=self.ligand_balance(l, L_T, C0), converged=True)
    
    # =====================================================================
    # Analytical Response Jacobian: J_response[i,j] = d ln D_i / d eps_j
    # =====================================================================
    def analytical_response_jacobian(self, L_T, C0):
        st = self.solve(L_T, C0)
        l, D, nubar, f = st['l'], st['D'], st['nubar'], st['f']
        C0 = np.asarray(C0, float)
        th = self.theta
        n = len(C0)
        
        T = C0 * f * nubar
        dT_deps = np.array([T[j] * (1.0 + (1.0 - f[j]) * nubar[j]) for j in range(n)])
        dF_du = l + float(np.sum(T / th * (1.0 - f) * nubar))
        
        du_deps = np.array([
            -(T[j] / th) / (dF_du + (T[j] / th) * (1.0 - f[j]) * nubar[j])
            for j in range(n)
        ])
        
        J_response = np.outer(nubar, du_deps)
        return J_response, st
    
    # =====================================================================
    # Central FD for Response Jacobian (independent)
    # =====================================================================
    def central_fd_response(self, L_T, C0, h=1e-5):
        C0 = np.asarray(C0, float)
        n = C0.size
        base = self.solve(L_T, C0)
        lnD0 = np.log(base['D'])
        J = np.zeros((n, n))
        
        for j in range(n):
            Cp = C0.copy(); Cp[j] *= np.exp(h)
            Cm = C0.copy(); Cm[j] *= np.exp(-h)
            lnDp = np.log(self.solve(L_T, Cp)['D'])
            lnDm = np.log(self.solve(L_T, Cm)['D'])
            J[:, j] = (lnDp - lnDm) / (2.0 * h)
        
        return J, base
    
    # =====================================================================
    # Parameter Jacobian: J_param[i,k] = d ln D_i / d theta_k
    # where theta = (logK_1, nu_1, logK_2, nu_2, ...)
    # =====================================================================
    def parameter_jacobian_fd(self, L_T, C0, h=1e-5):
        """
        Finite difference Jacobian with respect to parameters.
        J_param[i, k] = d ln D_i / d theta_k
        """
        C0 = np.asarray(C0, float)
        base = self.solve(L_T, C0)
        lnD0 = np.log(base['D'])
        n_metals = self.n_metals
        n_states = self.n_states
        n_params = 2 * n_metals  # logK_i and nu_i for each metal (simplified: 1 state per metal for identifiability)
        
        # For simplicity, we use the dominant state (state 0) for each metal
        # This corresponds to the original analysis which assumed single state per metal
        J_param = np.zeros((n_metals, n_params))
        
        for i in range(n_metals):
            for k in range(n_params):
                # Perturb parameter k
                logK_pert = self.logK.copy()
                nu_pert = self.nu.copy()
                
                if k % 2 == 0:  # logK parameter
                    metal_idx = k // 2
                    if metal_idx < n_metals:
                        logK_pert[metal_idx, 0] += h
                        logK_pert[metal_idx, 0] -= h  # will use central diff below
                else:  # nu parameter
                    metal_idx = k // 2
                    if metal_idx < n_metals:
                        nu_pert[metal_idx, 0] += h
                        nu_pert[metal_idx, 0] -= h
                
                # Central difference
                model_p = CPFEModel(logK_pert + h * (logK_pert - self.logK), 
                                    nu_pert + h * (nu_pert - self.nu), 
                                    self.theta)
                model_m = CPFEModel(logK_pert - h * (logK_pert - self.logK), 
                                    nu_pert - h * (nu_pert - self.nu), 
                                    self.theta)
                
                # Actually, simpler approach: just perturb the specific parameter
                logK_p = self.logK.copy()
                nu_p = self.nu.copy()
                logK_m = self.logK.copy()
                nu_m = self.nu.copy()
                
                if k % 2 == 0:
                    idx = k // 2
                    if idx < n_metals:
                        logK_p[idx, 0] += h
                        logK_m[idx, 0] -= h
                else:
                    idx = k // 2
                    if idx < n_metals:
                        nu_p[idx, 0] += h
                        nu_m[idx, 0] -= h
                
                model_p = CPFEModel(logK_p, nu_p, self.theta)
                model_m = CPFEModel(logK_m, nu_m, self.theta)
                
                lnDp = np.log(model_p.solve(L_T, C0)['D'])
                lnDm = np.log(model_m.solve(L_T, C0)['D'])
                J_param[i, k] = (lnDp[i] - lnDm[i]) / (2.0 * h)
        
        return J_param


# =============================================================================
# Test Scenarios
# =============================================================================

def test_response_jacobian_agreement():
    """Test 1: Analytical vs FD agreement for response Jacobian."""
    print("\n=== Test 1: Response Jacobian Agreement ===")
    
    h_values = [1e-4, 1e-5, 1e-6, 1e-7, 1e-8]
    results = []
    
    # Test cases
    test_cases = [
        ("single_state_3m", np.array([[1.0], [0.5], [-0.5]]), np.array([[3.0], [3.0], [3.0]]), 0.1, [1e-5, 1e-5, 1e-5]),
        ("multi_state_3m", np.array([[1.0, 0.8], [0.5, 0.3], [-0.5, -0.3]]), 
                          np.array([[2.0, 3.0], [2.5, 3.5], [1.5, 2.5]]), 0.1, [1e-5, 1e-5, 1e-5]),
        ("high_loading", np.array([[1.0], [0.5], [-0.5]]), np.array([[3.0], [3.0], [3.0]]), 0.1, [0.5, 0.5, 0.5]),
        ("low_loading", np.array([[1.0], [0.5], [-0.5]]), np.array([[3.0], [3.0], [3.0]]), 0.1, [1e-8, 1e-8, 1e-8]),
    ]
    
    for name, logK, nu, L_T, C0 in test_cases:
        model = CPFEModel(logK, nu)
        J_ana, st = model.analytical_response_jacobian(L_T, C0)
        
        for h in h_values:
            J_fd, _ = model.central_fd_response(L_T, C0, h=h)
            diff = np.abs(J_ana - J_fd)
            max_diff = diff.max()
            rel_err = max_diff / (np.abs(J_ana).max() + 1e-300)
            rank_ana = np.linalg.matrix_rank(J_ana)
            rank_fd = np.linalg.matrix_rank(J_fd)
            
            results.append({
                'test': name,
                'h': h,
                'max_diff': max_diff,
                'rel_err': rel_err,
                'rank_ana': rank_ana,
                'rank_fd': rank_fd,
                'rank_match': rank_ana == rank_fd
            })
    
    df = pd.DataFrame(results)
    print(df.to_string(index=False))
    return df


def test_rank1_theorem():
    """Test 2: Rank-1 theorem with 200 random trials."""
    print("\n=== Test 2: Rank-1 Theorem (200 trials) ===")
    
    results = []
    for trial in range(200):
        n_metals = np.random.randint(2, 10)
        n_states = np.random.randint(1, 4)
        
        logK = np.random.randn(n_metals, n_states) * 2
        nu = np.abs(np.random.randn(n_metals, n_states) * 2 + 2)
        
        model = CPFEModel(logK, nu)
        L_T = 10 ** np.random.uniform(-3, 0)
        C0 = 10 ** np.random.uniform(-8, -2, n_metals)
        
        try:
            J, st = model.analytical_response_jacobian(L_T, C0)
            rank = np.linalg.matrix_rank(J)
            s = svd(J, compute_uv=False)
            s2s1 = s[1] / s[0] if len(s) > 1 and s[0] > 1e-300 else np.nan
            results.append({
                'trial': trial,
                'n_metals': n_metals,
                'n_states': n_states,
                'rank': int(rank),
                's2s1': float(s2s1),
                'max_J': float(np.abs(J).max()),
                'converged': bool(st['converged'])
            })
        except Exception as e:
            results.append({
                'trial': trial,
                'n_metals': n_metals,
                'n_states': n_states,
                'rank': -1,
                's2s1': np.nan,
                'max_J': np.nan,
                'error': str(e)
            })
    
    df = pd.DataFrame(results)
    print(f"Rank distribution: {df['rank'].value_counts().to_dict()}")
    if (df['rank'] == 1).all():
        print("[PASS] ALL trials rank = 1")
    else:
        print("[FAIL] Some trials NOT rank 1!")
        print(df[df['rank'] != 1][['trial', 'n_metals', 'n_states', 'rank']])
    
    return df


def test_fim_identifiability():
    """Test 3: FIM rank for parameter identifiability."""
    print("\n=== Test 3: FIM Identifiability ===")
    
    results = []
    
    for n_metals in [2, 3, 5, 14]:
        # Use single state per metal for clear identifiability analysis
        logK = np.random.randn(n_metals, 1) * 2
        nu = np.abs(np.random.randn(n_metals, 1) * 2 + 2)
        model = CPFEModel(logK, nu)
        L_T = 0.1
        C0 = np.full(n_metals, 1e-5)
        
        # Compute parameter Jacobian numerically
        J_param = model.parameter_jacobian_fd(L_T, C0, h=1e-5)
        
        # FIM = J^T J (assuming white noise, Sigma = I)
        FIM = J_param.T @ J_param
        
        # SVD of FIM
        s = svd(FIM, compute_uv=False)
        rank = np.linalg.matrix_rank(FIM)
        
        # Scaled FIM
        param_std = np.array([np.std(J_param[:, k]) for k in range(J_param.shape[1])])
        param_std[param_std == 0] = 1.0
        J_scaled = J_param / param_std[np.newaxis, :]
        FIM_scaled = J_scaled.T @ J_scaled
        rank_scaled = np.linalg.matrix_rank(FIM_scaled)
        
        results.append({
            'n_metals': n_metals,
            'n_params': 2 * n_metals,
            'J_param_shape': f"{J_param.shape[0]}x{J_param.shape[1]}",
            'FIM_rank': int(rank),
            'FIM_scaled_rank': int(rank_scaled),
            'rank_changed': rank != rank_scaled,
            'max_singular': float(s[0]) if len(s) > 0 else 0,
            'min_singular': float(s[-1]) if len(s) > 0 else 0,
            'condition_number': float(s[0] / s[-1]) if len(s) > 0 and s[-1] > 0 else np.nan
        })
        
        print(f"n={n_metals}: J_param {J_param.shape}, FIM rank={rank}, scaled rank={rank_scaled}")
    
    df = pd.DataFrame(results)
    return df


# =============================================================================
# Main
# =============================================================================

def main():
    os.makedirs('F:/偷偷做点东西/Critical-Metals-Research-v0.2/outputs/u051_1', exist_ok=True)
    
    # Test 1: Response Jacobian Agreement
    df1 = test_response_jacobian_agreement()
    df1.to_csv('F:/偷偷做点东西/Critical-Metals-Research-v0.2/outputs/u051_1/U051_1_RESPONSE_JAC_AGREEMENT.csv', index=False)
    
    # Test 2: Rank-1 Theorem
    df2 = test_rank1_theorem()
    df2.to_csv('F:/偷偷做点东西/Critical-Metals-Research-v0.2/outputs/u051_1/U051_1_RANK1_TEST.csv', index=False)
    
    # Test 3: FIM Identifiability
    df3 = test_fim_identifiability()
    df3.to_csv('F:/偷偷做点东西/Critical-Metals-Research-v0.2/outputs/u051_1/U051_1_FIM_IDENTIFIABILITY.csv', index=False)
    
    # Summary
    print("\n=== SUMMARY ===")
    print(f"Response Jacobian max rel err: {df1['rel_err'].max():.2e}")
    print(f"Rank-1 trials: {len(df2)}, all rank=1: {(df2['rank']==1).all()}")
    print(f"FIM ranks: {df3[['n_metals', 'FIM_rank', 'FIM_scaled_rank']].to_string(index=False)}")
    
    # Determine verdict
    rank1_confirmed = (df2['rank'] == 1).all()
    fim_rank_equals_n = all(df3['FIM_rank'] == df3['n_metals'])
    scaling_affects = any(df3['rank_changed'])
    
    print(f"\nConclusion 1 (Rank-1): {'CONFIRMED' if rank1_confirmed else 'CORRECTED'}")
    print(f"Conclusion 2 (FIM rank = n): {'CONFIRMED' if fim_rank_equals_n else 'CORRECTED'}")
    print(f"Scaling affects FIM rank: {scaling_affects}")


if __name__ == '__main__':
    main()
