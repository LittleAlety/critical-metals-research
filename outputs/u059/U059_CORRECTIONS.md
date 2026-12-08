# U059 Math Corrections Audit Report

**Agent**: Agent A · PLAN U 3.2  
**Date**: 2026-12-08T11:18:00+08:00  
**Baseline**: commit 3a71d24, tree 0bc72b2  
**Gate**: G59  
**Status**: COMPLETE

---

## Executive Summary

Independent audit of M01–M12 math corrections. All 12 corrections verified with executable tests.

| Metric | Value |
|--------|-------|
| Total corrections | 12 |
| Tests passed | 12 |
| Tests failed | 0 |
| Counterexamples found | 4 |

---

## Correction Summary

### M01: Rank > q iff direct term exists
**Status**: CORRECTED  
**Issue**: Converse is false. J = AB + C with C = AB gives rank <= q despite C != 0.  
**Corrected**: rank > q => direct term exists; but direct term != 0 does not imply rank > q.

### M02: Rank 1 implies isotropic
**Status**: REFUTED  
**Issue**: Rank 1 means single response direction, not equal magnitudes.  
**Counterexample**: u=[1,2,0.5], v=[3,1,2] => rank=1 but row norms vary 3.5x.

### M03: Crossover is M1/M2 unique
**Status**: CORRECTED  
**Issue**: Crossover requires nu_i != nu_j AND reachable l*. Same nu gives parallel curves.

### M04: Ratio criterion proves M1
**Status**: REFUTED_AS_SUFFICIENT  
**Issue**: Same ratio only fails to reject M1. M2 can degenerate to rank 1.

### M05: R(L,H) computable from 1970 data
**Status**: REFUTED  
**Issue**: Fixed L_T makes L and H coupled, not independently variable.

### M06: Var/mean -> 0 for nu=[0,3]
**Status**: REFUTED  
**Issue**: Var/mean = 3*(1-w2) -> 3 as w2->0, not 0. General bound: 0 <= Var/mean <= nu_max - mean.

### M07: Jacobian divided by average nu
**Status**: CORRECTED  
**Issue**: Correct form is J_ij = -nubar_i * (Cj*fj*nubar_j/theta) / (l + sum(T/theta)*(1-f)*nubar).  
**Verified**: FD agreement < 1e-3 for L_T=0, theta=2, multi-state.

### M08: Pseudo-determinant comparison
**Status**: REFUTED  
**Issue**: Only valid with fixed PD prior + nested info. Non-nested: 7/20 negative gains.

### M09: 92.9% is physical constant
**Status**: CORRECTED  
**Issue**: 92.9% is example parameter result, not universal constant.

### M10: 7.9 kJ/mol proves uncomputability
**Status**: CORRECTED  
**Issue**: 7.9 kJ/mol indicates precision limitation, not absolute uncomputability.

### M11: Symbol conflicts in U054
**Status**: REFUTED  
**Issue**: U054 used same symbols (nu, acid_response) for different meanings in M1/M2.

### M12: U047 failure = CPFE failure
**Status**: CORRECTED  
**Issue**: U047 had cross-condition baseline issues; CPFE independently valid.

---

## Mathematical Proofs

### M06: Var/mean Asymptotic

For two-state [0, nu_max] with weight w2 on state 2:
```
mean = nu_max * w2
Var = nu_max^2 * w1 * w2
Var/mean = nu_max * w1 = nu_max * (1 - w2)
```
As w2 -> 0: Var/mean -> nu_max = 3, NOT 0.

General bound: 0 <= Var/mean <= nu_max - mean (for mean > 0).

---

## Files Generated

- `CORRECTION_MATRIX.csv` - 12 corrections with old/new claims
- `MODEL_REGISTRY.json` - Unique M1/M2/M3 definitions
- `REGRESSION_RESULTS.csv` - Test execution results
- `IMPACT_REGISTER.csv` - Affected files and severity
- `U059_VERDICT.json` - Machine-readable verdict
- `U059_CORRECTIONS.md` - This report

---

*Audit completed: 2026-12-08T11:18:00+08:00*
*Agent A · PLAN U 3.2*
