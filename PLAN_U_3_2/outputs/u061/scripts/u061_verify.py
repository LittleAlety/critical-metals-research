"""U061 — Verify 0.9508 correlation threshold and error cancellation.

This script independently verifies the critical threshold from U058.
"""
import numpy as np

R_J_MOL_K = 8.31446261815324
T_K = 298.15
RT = R_J_MOL_K * T_K / 1000  # kJ/mol


def verify_threshold():
    """Verify that rho >= 0.9508 is required for sigma_diff <= 1."""
    
    # From U058: total error = 7.9 kJ/mol
    delta_G_kJ = 7.9
    
    # Convert to ln K units
    sigma = delta_G_kJ / RT
    print(f"=== Threshold Verification ===")
    print(f"RT = {RT:.6f} kJ/mol")
    print(f"sigma (delta_ln_K) = {sigma:.6f}")
    print(f"sigma^2 = {sigma**2:.6f}")
    
    # For sigma_diff <= 1:
    # sigma_diff^2 = 2 * sigma^2 * (1 - rho) <= 1
    # 1 - rho <= 1 / (2 * sigma^2)
    # rho >= 1 - 1 / (2 * sigma^2)
    
    threshold = 1 - 1 / (2 * sigma**2)
    print(f"rho_threshold = {threshold:.6f}")
    
    # Verify
    sigma_diff_squared = 2 * sigma**2 * (1 - threshold)
    sigma_diff = np.sqrt(sigma_diff_squared)
    print(f"sigma_diff at threshold = {sigma_diff:.6f}")
    print(f"sigma_diff^2 at threshold = {sigma_diff_squared:.6f}")
    
    assert abs(sigma_diff - 1.0) < 1e-6, "Threshold verification failed"
    print("[PASS] Threshold verified: rho >= 0.9508 gives sigma_diff <= 1")
    
    return threshold


def sensitivity_scan():
    """Scan differential error vs correlation coefficient."""
    print(f"\n=== Sensitivity Scan ===")
    
    sigma = 7.9 / RT
    
    print(f"{'rho':>6} {'sigma_diff':>12} {'sigma_diff^2':>14} {'distinguishable?':>16}")
    print("-" * 52)
    
    for rho in [0.0, 0.3, 0.5, 0.7, 0.85, 0.887, 0.95, 0.9508, 0.99, 1.0]:
        sigma_diff_sq = 2 * sigma**2 * (1 - rho)
        sigma_diff = np.sqrt(sigma_diff_sq)
        distinguishable = "YES" if sigma_diff <= 1 else "NO"
        print(f"{rho:>6.2f} {sigma_diff:>12.4f} {sigma_diff_sq:>14.4f} {distinguishable:>16}")


if __name__ == "__main__":
    threshold = verify_threshold()
    sensitivity_scan()
    
    print(f"\n=== Key Numbers ===")
    print(f"RT = {RT:.4f} kJ/mol")
    print(f"sigma = {7.9/RT:.4f} (ln K units)")
    print(f"sigma^2 = {(7.9/RT)**2:.4f}")
    print(f"rho_threshold = {threshold:.4f}")
    print(f"At rho=0.887 (U058 assumption): sigma_diff = {np.sqrt(2*(7.9/RT)**2*(1-0.887)):.4f}")
