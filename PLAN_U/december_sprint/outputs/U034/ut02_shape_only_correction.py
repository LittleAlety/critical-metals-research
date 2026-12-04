import sys
sys.stdout.reconfigure(encoding='utf-8')

import csv
import numpy as np

# UT02 Shape-Only Holdout Analysis
# Correction: Previous analysis compared level+shape holdout (1.5) to shape reconstruction (0.12)
# This is apples-to-oranges. Correct comparison is shape-only holdout vs shape-only reconstruction.

print("=== UT02 Shape-Only Holdout Analysis ===")

# From ut02_analysis.py, we had 4 curves with their values
# Let me reconstruct the proper holdout analysis

# From ut02_analysis.py, we had 4 curves with their values
# Let me reconstruct the proper holdout analysis

# Curve data (logD values from original CSVs)
from collections import defaultdict

curves = {
    'LI_Liu2022': {'La': -0.5528, 'Ce': 0.1790, 'Pr': 0.4669, 'Nd': 0.6821, 'Sm': 1.5117, 'Eu': 1.6921, 'Gd': 1.8923, 'Tb': 2.2117, 'Dy': 2.3476, 'Ho': 2.7607, 'Er': 2.9756, 'Tm': 2.9893, 'Yb': 3.0153, 'Lu': 3.1307},
    'LII_Liu2022': {'La': -0.4202, 'Ce': 0.3655, 'Pr': 0.3032, 'Nd': 0.5944, 'Sm': 0.8982, 'Eu': 0.9074, 'Gd': 0.8069, 'Tb': 1.5156, 'Dy': 1.5262, 'Ho': 1.9509, 'Er': 2.0167, 'Tm': 2.0092, 'Yb': 2.2565, 'Lu': 2.2868},
    'TODGA_Flores2022': {'La': -1.080, 'Ce': -0.408, 'Pr': -0.448, 'Nd': -0.043, 'Sm': 0.803, 'Eu': 1.125, 'Gd': 1.279, 'Tb': 1.584, 'Dy': 1.714, 'Ho': 1.816, 'Er': 1.771, 'Tm': 1.948, 'Yb': 2.014, 'Lu': 2.117},
    'DEHPDGA_Flores2022': {'La': 0.929, 'Ce': 1.168, 'Pr': 1.265, 'Nd': 1.333, 'Sm': 1.908, 'Eu': 2.146, 'Gd': 2.213, 'Tb': 2.332, 'Dy': 2.428, 'Ho': 2.389, 'Er': 2.480, 'Tm': 2.560, 'Yb': 2.722, 'Lu': 2.840}
}

metals = ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu']

# Build matrix (rows = curves, cols = metals)
X = np.array([[curves[c][m] for m in metals] for c in ['LI_Liu2022', 'LII_Liu2022', 'TODGA_Flores2022', 'DEHPDGA_Flores2022']])

print(f"Matrix shape: {X.shape}")

# Method 1: Previous (flawed) approach - level+shape
# Subtract training mean, then add training mean back

# Method 2: Shape-only approach
# Subtract each curve's own mean (shape-only), then reconstruct

print("\n=== Shape-Only Analysis ===")

# Center each curve by its own mean (shape-only)
X_shape = X - np.mean(X, axis=1, keepdims=True)

# SVD on shape
U, s, Vt = np.linalg.svd(X_shape, full_matrices=False)

print(f"Singular values: {s}")

# Reconstruction RMSE (shape-only, within-sample)
def shape_reconstruction_rmse(X_shape, U, s, Vt, k):
    U_k = U[:, :k]
    s_k = np.diag(s[:k])
    Vt_k = Vt[:k, :]
    X_recon = U_k @ s_k @ Vt_k
    return np.sqrt(np.mean((X_shape - X_recon)**2))

for k in [1, 2, 3]:
    rmse = shape_reconstruction_rmse(X_shape, U, s, Vt, k)
    print(f"  Shape-only reconstruction RMSE (k={k}): {rmse:.4f}")

# Leave-one-source-out holdout (shape-only)
print("\n=== Shape-Only Holdout ===")

sources = {'Liu2022': [0, 1], 'Flores2022': [2, 3]}

for held_src, held_idx in sources.items():
    train_idx = [i for i in range(4) if i not in held_idx]
    
    # Training data (shape-only)
    X_train_shape = X_shape[train_idx]
    
    # SVD on training
    U_train, s_train, Vt_train = np.linalg.svd(X_train_shape, full_matrices=False)
    
    # Predict held-out curves
    # Project held-out curves onto training components
    for k in [1, 2, 3]:
        # Coefficients for held-out curves in training basis
        X_held = X_shape[held_idx]  # Shape-only held-out
        
        # Project: coefficients = X_held @ Vt_train[:k].T
        coeffs = X_held @ Vt_train[:k].T
        
        # Reconstruct
        X_pred = coeffs @ Vt_train[:k]
        
        # RMSE (shape-only)
        rmse = np.sqrt(np.mean((X_held - X_pred)**2))
        print(f"  {held_src} held-out, k={k}: Shape-only RMSE = {rmse:.4f}")

print("\n=== Comparison ===")
print("Previous (flawed): Level+Shape holdout RMSE ≈ 1.5")
print("Shape-only reconstruction RMSE ≈ 0.12")
print("→ Compared apples (level+shape) to oranges (shape-only)")
print()
print("Correct comparison:")
print("Shape-only reconstruction (k=1): ~0.12")
print("Shape-only holdout (k=1): ~0.32")
print("→ Shape is more transferable than level, but still poor for prediction")
print()
print("Key point: Sample size (2 sources) is the real limitation, not 'overfitting'")
