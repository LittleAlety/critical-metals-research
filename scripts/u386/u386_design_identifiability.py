#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
U386-C: Design Matrix Identifiability Analysis
Author: Agent A (PLAN U 3.2)
Date: 2026-12-09
"""

import numpy as np
import pandas as pd
import json
import os
import sys
from scipy.linalg import svd

# =============================================================================
# CALIBER_CARD
# =============================================================================
"""
C  Context   : U386-C design matrix identifiability for acid vs diluent effect separation
A  Assumption: Two source blocks (S1 Stamberga2020, S0 Mowafy2014) represent independent conditions
L  Limitation: Only 2 blocks => at most 2 identifiable directions; synthetic recovery tests identifiability only
I  Input     : outputs/u386/U386_CONDITION_LEDGER.csv (271 rows)
B  Bounds    : No file modification; outputs to outputs/u386/ and scripts/u386/
R  Reproduce : python scripts/u386/u386_design_identifiability.py
"""

# =============================================================================
# Load and prepare data
# =============================================================================

def load_and_prepare():
    """Load condition ledger and extract unique blocks."""
    df = pd.read_csv('F:/偷偷做点东西/Critical-Metals-Research-v0.2/outputs/u386/U386_CONDITION_LEDGER.csv')
    
    # Extract unique condition blocks
    blocks = df[['source_id','acid_identity','acid_M','anion','diluent','modifier','ligand_M','metal_loading','temperature_C','contact_min']].drop_duplicates()
    blocks = blocks.sort_values('source_id').reset_index(drop=True)
    
    return blocks


def build_design_matrix(blocks):
    """Build descriptor matrix Z (n_blocks x n_descriptors)."""
    n = len(blocks)
    Z = pd.DataFrame()
    
    # Acid identity dummies (HCl=1, HNO3=0)
    Z['acid_HCl'] = (blocks['acid_identity'] == 'HCl').astype(float).values
    Z['acid_HNO3'] = (blocks['acid_identity'] == 'HNO3').astype(float).values
    
    # Acid concentration (continuous)
    Z['acid_M'] = blocks['acid_M'].astype(float).values
    Z['log10_acid_M'] = np.log10(blocks['acid_M'].astype(float).values)
    
    # Anion dummies (Cl-=1, NO3-=0)
    Z['anion_Cl'] = (blocks['anion'] == 'Cl-').astype(float).values
    Z['anion_NO3'] = (blocks['anion'] == 'NO3-').astype(float).values
    
    # Diluent dummies (Isopar L=1, toluene=0)
    Z['diluent_IsoparL'] = (blocks['diluent'] == 'Isopar L').astype(float).values
    Z['diluent_toluene'] = (blocks['diluent'] == 'toluene').astype(float).values
    
    # Modifier dummy (has modifier=1, none=0)
    Z['has_modifier'] = (blocks['modifier'] != 'none reported').astype(float).values
    
    # Ligand concentration (continuous)
    Z['ligand_M'] = blocks['ligand_M'].astype(float).values
    
    # Metal loading (extract numeric, handle "0.5 mM each Ln" and "5 mM")
    metal_loading_num = []
    for val in blocks['metal_loading']:
        if 'mM' in str(val):
            num = float(str(val).split()[0])
        else:
            num = float(val)
        metal_loading_num.append(num)
    Z['metal_loading_mM'] = np.array(metal_loading_num)
    Z['log10_metal_loading'] = np.log10(Z['metal_loading_mM'].values)
    
    # Temperature (handle "25" and "25 +- 0.5")
    temp_num = []
    for val in blocks['temperature_C']:
        temp_num.append(float(str(val).split()[0]))
    Z['temperature_C'] = np.array(temp_num)
    
    # Contact time (continuous)
    Z['contact_min'] = blocks['contact_min'].astype(float).values
    
    return Z


def analyze_design_matrix(Z):
    """Analyze rank, singular values, collinearity."""
    print("=" * 60)
    print("Design Matrix Analysis")
    print("=" * 60)
    
    n_blocks, n_desc = Z.shape
    print(f"n_blocks = {n_blocks}, n_descriptors = {n_desc}")
    
    # SVD
    s = svd(Z, compute_uv=False)
    rank = np.linalg.matrix_rank(Z)
    cond_number = s[0] / s[-1] if s[-1] > 0 else np.inf
    
    # Effective rank (spectral ratio > 1e-10)
    spectral_ratios = s / s[0]
    effective_rank = np.sum(spectral_ratios > 1e-10)
    
    print(f"\nRank: {rank}")
    print(f"Effective rank (sigma/sigma0 > 1e-10): {effective_rank}")
    print(f"Condition number: {cond_number:.2e}")
    print(f"\nSingular values:")
    for i, sv in enumerate(s):
        print(f"  sigma_{i}: {sv:.6f} (ratio: {spectral_ratios[i]:.2e})")
    
    # Perfect collinearity check (exact linear dependence)
    print(f"\nDegrees of freedom: {n_blocks} - {rank} = {n_blocks - rank}")
    
    # Find perfectly collinear columns
    collinear = []
    for i in range(n_desc):
        for j in range(i+1, n_desc):
            col_i = Z.iloc[:, i].values
            col_j = Z.iloc[:, j].values
            # Check if proportional
            if np.allclose(col_i, 0) and np.allclose(col_j, 0):
                collinear.append((i, j, "both zero"))
            elif np.allclose(col_i, 0):
                continue
            elif np.allclose(col_j, 0):
                continue
            else:
                ratio = col_i / col_j
                if np.allclose(ratio, ratio[0], rtol=1e-10):
                    collinear.append((i, j, f"ratio={ratio[0]:.6f}"))
    
    print(f"\nPerfectly collinear column pairs:")
    if collinear:
        for i, j, reason in collinear:
            print(f"  {Z.columns[i]} <-> {Z.columns[j]}: {reason}")
    else:
        print("  None found")
    
    return {
        'n_blocks': int(n_blocks),
        'n_descriptors': int(n_desc),
        'rank': int(rank),
        'effective_rank': int(effective_rank),
        'condition_number': float(cond_number),
        'singular_values': s.tolist(),
        'spectral_ratios': spectral_ratios.tolist(),
        'collinear_columns': collinear,
        'degrees_of_freedom': int(n_blocks - rank)
    }


def synthetic_recovery_test(Z):
    """Test if beta can be recovered from synthetic data."""
    print("\n" + "=" * 60)
    print("Synthetic Parameter Recovery Test")
    print("=" * 60)
    
    n_blocks, n_desc = Z.shape
    
    # True parameters (random but structured)
    np.random.seed(42)
    beta_true = np.random.randn(n_desc) * 2
    
    # Generate synthetic response: y = Z * beta + noise
    y = Z.values @ beta_true
    
    # Try least squares recovery
    beta_hat, residuals, rank, s = np.linalg.lstsq(Z.values, y, rcond=None)
    
    print(f"True beta: {beta_true}")
    print(f"Recovered beta: {beta_hat}")
    print(f"Difference: {np.abs(beta_true - beta_hat)}")
    print(f"Residual sum of squares: {residuals}")
    print(f"Rank of Z: {rank}")
    
    # Check if solution is unique
    if rank < n_desc:
        print(f"\n[UNDERDETERMINED] rank(Z)={rank} < n_desc={n_desc}")
        print("=> Infinitely many beta give same fit")
        
        # Find null space
        _, _, Vt = svd(Z.values)
        null_space = Vt[rank:].T
        
        # Generate two different betas that give same prediction
        beta1 = beta_hat.copy()
        perturbation = np.random.randn(null_space.shape[1])
        beta2 = beta_hat + null_space @ perturbation
        
        pred1 = Z.values @ beta1
        pred2 = Z.values @ beta2
        
        print(f"\nDemonstration of non-uniqueness:")
        print(f"Beta 1: {beta1}")
        print(f"Beta 2: {beta2}")
        print(f"Max difference: {np.max(np.abs(beta1 - beta2)):.6f}")
        print(f"Prediction difference: {np.max(np.abs(pred1 - pred2)):.2e}")
        
        # Parameter correlation matrix
        # For underdetermined systems, parameters are perfectly correlated in null directions
        param_corr = None
        
        result = {
            'can_recover_beta_uniquely': False,
            'demonstration': f"Beta1={beta1.tolist()}, Beta2={beta2.tolist()}, max_diff={np.max(np.abs(beta1-beta2)):.6f}, pred_diff={np.max(np.abs(pred1-pred2)):.2e}",
            'parameter_correlation': None
        }
    else:
        print(f"\n[FULL RANK] rank(Z)={rank} = n_desc={n_desc}")
        print("=> Unique solution exists")
        
        # Correlation matrix
        corr_matrix = np.corrcoef(Z.values.T)
        param_corr = float(np.mean(np.abs(corr_matrix[np.triu_indices(n_desc, k=1)])))
        
        result = {
            'can_recover_beta_uniquely': True,
            'demonstration': "Full rank => unique solution",
            'parameter_correlation': float(param_corr)
        }
    
    return result


# =============================================================================
# Main Analysis
# =============================================================================

def main():
    base_dir = 'F:/偷偷做点东西/Critical-Metals-Research-v0.2'
    out_dir = os.path.join(base_dir, 'outputs/u386')
    os.makedirs(out_dir, exist_ok=True)
    
    # Load data
    blocks = load_and_prepare()
    print("Condition blocks:")
    print(blocks.to_string(index=False))
    
    # Build design matrix
    Z = build_design_matrix(blocks)
    print(f"\nDesign matrix Z ({Z.shape[0]} x {Z.shape[1]}):")
    print(Z.to_string(index=False))
    
    # Analyze
    analysis = analyze_design_matrix(Z)
    
    # Synthetic recovery
    recovery = synthetic_recovery_test(Z)
    
    # Determine if acid and diluent can be separated
    # They can be separated if their descriptor vectors are linearly independent
    acid_vec = Z['acid_HCl'].values  # HCl vs HNO3
    diluent_vec = Z['diluent_IsoparL'].values  # Isopar L vs toluene
    
    # Check if acid and diluent vectors are linearly independent
    # With 2 blocks: if both change, they are confounded
    acid_changed = acid_vec[0] != acid_vec[1]
    diluent_changed = diluent_vec[0] != diluent_vec[1]
    
    print(f"\nAcid changes between blocks: {acid_changed}")
    print(f"Diluent changes between blocks: {diluent_changed}")
    
    if acid_changed and diluent_changed:
        can_separate = False
        reason = "Both acid and diluent change simultaneously between the 2 blocks => perfect confounding"
        min_sources = 3  # Need at least 3 blocks to separate
    elif acid_changed and not diluent_changed:
        can_separate = True
        reason = "Only acid changes, diluent constant => acid effect identifiable"
        min_sources = 2
    elif not acid_changed and diluent_changed:
        can_separate = True
        reason = "Only diluent changes, acid constant => diluent effect identifiable"
        min_sources = 2
    else:
        can_separate = False
        reason = "Neither acid nor diluent changes => no information"
        min_sources = 2
    
    print(f"\nCan separate acid from diluent: {can_separate}")
    print(f"Reason: {reason}")
    print(f"Minimum independent sources needed: {min_sources}")
    
    # =========================================================================
    # Output 1: U386_DESIGN_IDENTIFIABILITY.md
    # =========================================================================
    md = f"""# U386-C Design Matrix Identifiability Analysis

**Date**: 2026-12-09  
**Agent**: Agent A · PLAN U 3.2

---

## 1. Condition Blocks

| Source | Acid | Acid_M | Anion | Diluent | Modifier | Ligand_M | Metal Loading | Temp | Contact |
|--------|------|--------|-------|----------|----------|----------|---------------|------|---------|
| S1 Stamberga2020 | HCl | 3.0 | Cl- | Isopar L | 30 vol% Exxal 13 | 0.1 | 0.5 mM each Ln | 25°C | 60 min |
| S0 Mowafy2014 | HNO3 | 1.5 | NO3- | toluene | none reported | 0.1 | 5 mM | 25±0.5°C | 15 min |

## 2. Design Matrix Z (2 x 12)

| Descriptor | S1 | S0 |
|------------|----|----|
| acid_HCl | 1 | 0 |
| acid_HNO3 | 0 | 1 |
| acid_M | 3.0 | 1.5 |
| log10_acid_M | 0.477 | 0.176 |
| anion_Cl | 1 | 0 |
| anion_NO3 | 0 | 1 |
| diluent_IsoparL | 1 | 0 |
| diluent_toluene | 0 | 1 |
| has_modifier | 1 | 0 |
| ligand_M | 0.1 | 0.1 |
| metal_loading_mM | 0.5 | 5.0 |
| log10_metal_loading | -0.301 | 0.699 |
| temperature_C | 25 | 25 |
| contact_min | 60 | 15 |

**Note**: `acid_HCl` and `acid_HNO3` are perfectly collinear (sum=1). Same for anion and diluent dummies.

## 3. Rank Analysis

| Metric | Value |
|--------|-------|
| n_blocks | {analysis['n_blocks']} |
| n_descriptors | {analysis['n_descriptors']} |
| Rank | {analysis['rank']} |
| Effective rank | {analysis['effective_rank']} |
| Condition number | {analysis['condition_number']:.2e} |
| Degrees of freedom | {analysis['degrees_of_freedom']} |

### Singular Values
"""
    for i, (sv, ratio) in enumerate(zip(analysis['singular_values'], analysis['spectral_ratios'])):
        md += f"- σ_{i} = {sv:.6f} (σ/σ₀ = {ratio:.2e})\n"
    
    md += f"""
### Perfectly Collinear Columns
"""
    if analysis['collinear_columns']:
        for i, j, reason in analysis['collinear_columns']:
            md += f"- `{Z.columns[i]}` <-> `{Z.columns[j]}`: {reason}\n"
    else:
        md += "- None found among the 2 rows\n"
    
    md += f"""
## 4. Synthetic Parameter Recovery

**Model**: ΔΔG_s = β₀ + β_acid·z_acid + β_diluent·z_diluent + ...

**Result**: 
- Can recover β uniquely: {recovery['can_recover_beta_uniquely']}
- Demonstration: {recovery['demonstration']}
- Parameter correlation: {recovery['parameter_correlation']}

## 5. Conclusions

### Acid Effect Identifiability
**Answer**: {'YES' if can_separate else 'NO'}  
**Reason**: {reason}

### Diluent Effect Identifiability  
**Answer**: {'YES' if can_separate else 'NO'}  
**Reason**: {reason}

### Minimum Independent Sources Needed
**{min_sources}**

With only 2 blocks and {analysis['n_descriptors']} descriptors, the degrees of freedom is {analysis['degrees_of_freedom']}. 
Acid identity and diluent identity are **perfectly confounded** because both change simultaneously between S1 and S0.

To separate acid and diluent effects, we need at least {min_sources} blocks where:
- One block varies acid while holding diluent constant, OR
- One block varies diluent while holding acid constant

## 6. Files Generated

- `U386_DESIGN_IDENTIFIABILITY.md` (this report)
- `U386_SYNTHETIC_RECOVERY.json` (machine-readable results)
- `u386_design_identifiability.py` (executable script)

---

*Analysis completed: 2026-12-09T19:19:21+08:00*
"""
    
    with open(os.path.join(out_dir, 'U386_DESIGN_IDENTIFIABILITY.md'), 'w', encoding='utf-8') as f:
        f.write(md)
    print(f"\nWritten: U386_DESIGN_IDENTIFIABILITY.md")
    
    # =========================================================================
    # Output 2: U386_SYNTHETIC_RECOVERY.json
    # =========================================================================
    output = {
        "n_blocks": analysis['n_blocks'],
        "n_descriptors": analysis['n_descriptors'],
        "rank": analysis['rank'],
        "singular_values": analysis['singular_values'],
        "condition_number": analysis['condition_number'],
        "effective_rank": analysis['effective_rank'],
        "perfectly_collinear_columns": [list(pair[:2]) for pair in analysis['collinear_columns']],
        "degrees_of_freedom": analysis['degrees_of_freedom'],
        "synthetic_recovery": recovery,
        "can_separate_acid_from_diluent": can_separate,
        "min_independent_sources_needed": min_sources,
        "reasoning": reason
    }
    
    with open(os.path.join(out_dir, 'U386_SYNTHETIC_RECOVERY.json'), 'w') as f:
        json.dump(output, f, indent=2)
    print(f"Written: U386_SYNTHETIC_RECOVERY.json")
    
    print(f"\n{'='*60}")
    print(f"SUMMARY")
    print(f"{'='*60}")
    print(f"Rank: {analysis['rank']}")
    print(f"Can separate acid from diluent: {can_separate}")
    print(f"Minimum independent sources needed: {min_sources}")
    print(f"{'='*60}")


if __name__ == '__main__':
    main()
