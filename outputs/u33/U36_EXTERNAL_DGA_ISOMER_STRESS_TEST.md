# U3.6 External DGA Isomer Stress Test

**Status:** external qualitative stress test; not an independent replication or mechanistic verdict  
**Date:** 2026-12-09  
**Source:** Liu et al., *RSC Advances* (2022), DOI [10.1039/D1RA07020G](https://doi.org/10.1039/D1RA07020G), Table 1; open article: https://pmc.ncbi.nlm.nih.gov/articles/PMC8978646/

## 1. Why this source was selected

The paper compares two DGA positional isomers:
- L(I): N,N′-dimethyl-N,N′-dioctyl diglycolamide.
- L(II): N,N-dimethyl-N′,N′-dioctyl diglycolamide.

Both retain the DGA ether bridge, while the methyl/octyl substitution pattern across the two amide nitrogens differs. This makes the comparison useful for testing whether the ether-oxygen binary label alone can determine metal-dependent extraction response.

The article reports that L(I) extraction data were obtained in previous studies and that L(II) experiments are newly reported. Thus, despite a common comparison table and stated conditions, the two curves must not automatically be called a fully independent same-run pair.

## 2. Experimental envelope

The article describes the L(II) extraction experiments using 3 mM initial Ln(III), nitric acid solutions, 40/60 (v/v) n-octanol/kerosene, O:A = 1:1 and 30 min equilibration. Table 1 compares L(I) and L(II) at 3 M HNO3.

The paper reports 1:2 or 1:3 metal:ligand extracted complexes from slope analysis. It also states that the amide-O interactions in L(II) are less homogeneous than in L(I), and discusses this as a possible contributor to poorer extraction.

## 3. Recomputed contrast

Define:

`delta_M = log10(D_{M,L(I)}) - log10(D_{M,L(II)})`

Positive values mean L(I) has the larger distribution ratio.

| Metal | Δlog₁₀D |
|---|---:|
| La | −0.133 |
| Ce | −0.187 |
| Pr | +0.164 |
| Nd | +0.088 |
| Sm | +0.614 |
| Eu | +0.785 |
| Gd | +1.085 |
| Tb | +0.696 |
| Dy | +0.821 |
| Ho | +0.810 |
| Er | +0.959 |
| Tm | +0.980 |
| Yb | +0.759 |
| Lu | +0.844 |

Summary:
- 12/14 metals have positive contrast; La and Ce are negative.
- Sign crossover occurs between Ce and Pr.
- Maximum contrast occurs at Gd: Δlog₁₀D ≈ 1.085, corresponding to a ratio-of-distribution-ratios of about 12.17.
- Mean contrast is −0.0169 for La–Nd, +0.8279 for Sm–Gd and +0.8384 for Tb–Lu.
- Gd exceeds the midpoint of Eu and Tb by about 0.345 log units.

These are calculations from the published Table 1 values, not new experiments.

## 4. Implications for the unified response hypothesis

This result is consistent with the earlier observation that DGA metal–ligand interaction is not captured by a single metal-independent ligand offset. It also supplies a useful constraint on the ether hypothesis:

**Because both compared ligands contain the DGA ether bridge, the marked metal-dependent contrast cannot be attributed to the mere presence/absence of that ether oxygen.**

A plausible next explanation is that the distribution of substituents around the amide nitrogens changes donor geometry, conformational accessibility, or complex stability in a metal-dependent manner. The source's coordination analysis is compatible with this possibility, but does not prove that it explains the Mowafy Nd–Gd hotspot.

The comparison cannot be pooled into the Mowafy2014 matrix: ligand set, acidity, diluent, ligand concentration and provenance differ. It is an external qualitative stress test, not a second matched 10-ligand matrix.

## 5. Decision

**Decision:** `ETHER_PRESENCE_ALONE_INSUFFICIENT; LIGAND_GEOMETRY_CANDIDATE_SUPPORTED`.

This does not establish a universal DGA mechanism. It weakens the binary ether-presence explanation and motivates explicit local coordination descriptors and source-aware thermodynamic comparisons.

## 6. Limitations and next steps

1. Trace the original source of the L(I) curve and establish whether the two columns were measured under fully identical conditions and uncertainty protocols.
2. Retrieve the article's SI and verify the partial extraction/stripping data without redistributing third-party files.
3. Seek a second study with two or more DGA ligands measured in one experiment under a common condition grid.
4. Recompute paired logD contrasts and, where possible, propagate replicate-level uncertainty.
5. Only after these checks, compare response subspaces across sources; do not merge raw values with the Mowafy matrix prematurely.

## 7. Reproducibility

- Script: `outputs/u33/u36_isomer_external_check.cjs`
- Derived result: `outputs/u33/u36_isomer_external_check_result.json`
- Script input schema: local CSV columns `metal,LI_D,LI_err,LII_D,LII_err`.
- The raw article/SI is not copied into the repository.
- The script returns `BLOCKED_MISSING_INPUT` if the local transcribed table is absent.
