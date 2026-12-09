# U3.5 Interaction-Rank Audit

**Status:** exploratory structural audit; not a physical-mechanism verdict  
**Branch:** `research/u33-unified-response-20261209`  
**Date:** 2026-12-09  
**Input:** `outputs/u33/u35_double_difference_result.json` (blob SHA `2d9a888085cbe307e3420172e8e8f74310c173d3`)

## 1. Question

Do the 28 metal-pair interaction patterns across the ten DGA ligands require many independent ligand-response directions, or can they be compressed into a small number of modes?

## 2. Reconstruction

For each metal pair `(M,N)`, the input contains all 45 ligand-pair double differences:

```
delta_ij(M,N) = [logD(M,Li)-logD(N,Li)]
              - [logD(M,Lj)-logD(N,Lj)]
```

For each ligand `i`, average its signed differences against the other nine ligands to recover the centered selectivity coordinate:

```
x_i(M,N) = (1/10) * sum_j delta_ij(M,N)
```

The seven La-referenced rows (Nd, Sm, Eu, Gd, Dy, Er, Lu) form a 7 x 10 matrix. Each row is centered over the ten ligands. The eigenvalues of the row Gram matrix give the squared singular-value energy fractions.

## 3. Results

| Retained modes | Cumulative centered interaction energy |
|---|---:|
| 1 | 48.83% |
| 2 | 77.63% |
| 3 | 92.13% |
| 4 | 95.97% |
| 5 | 99.71% |

Leave-one-ligand-out sensitivity:

- Two-mode cumulative energy: 74.55%–83.76%.
- Three-mode cumulative energy: 88.95%–93.67%.

Thus, the descriptive compression is not dependent on a single ligand. However, the first mode alone explains less than half of the centered interaction energy; a one-mode universal response is not an adequate summary of this matrix.

## 4. Algebraic consistency check

The reconstructed metal-pair vectors obey the expected metal-difference transitivity:

`(M-N)+(N-P)=(M-P)`

Across 560 checks (56 metal triplets x 10 ligands), maximum absolute discrepancy was `1.67e-16` and RMSE was `3.74e-17`.

This is an internal algebraic identity implied by reconstruction from the same double-difference table. It is **not** an independent validation of the source measurements, transcription, or chemical model.

## 5. Interpretation

The current single-source DGA matrix is compressible with approximately three empirical response modes. This is a useful model-reduction target, but it does not establish that the modes correspond to (i) lanthanide contraction, (ii) a Gd-centered coordination transition, or (iii) solvent/speciation effects.

A PCA basis can rotate or reorder under resampling, especially with only seven metal-response rows and ten ligands. The mode count must be re-tested using independent literature sources and replicate-level uncertainties before assigning chemical meaning.

The previous Nd–Gd hotspot remains a within-dataset observation. Its deletion robustness does not transform it into independent replication.

## 6. Decision and next work

**Decision:** `DESCRIPTIVELY_LOW_RANK; PHYSICAL_INTERPRETATION_UNRESOLVED`.

Next:
1. Recover a second independently sourced matched ligand x metal matrix.
2. Rebuild the same double-difference matrix under harmonized conditions and sign conventions.
3. Align subspaces (not raw PC signs) across sources and quantify principal-angle stability.
4. Compare rank-1/rank-2/rank-3 models by leave-one-ligand and leave-one-source-out prediction.
5. Only then test whether a mode aligns with radius, lanthanide position, coordination stoichiometry, or hydration descriptors.

## 7. Reproducibility

- Script: `outputs/u33/u35_interaction_rank_audit.cjs`
- Result: `outputs/u33/u35_interaction_rank_audit_result.json`
- The script explicitly returns `BLOCKED_MISSING_INPUT` if the derived input JSON is absent.
- Third-party raw data are not copied into the repository.
- The 1,260 double differences are dependent transformations of 80 source D values, not 1,260 independent observations.
- No uncertainty-aware significance test is possible from the current summary result alone.
