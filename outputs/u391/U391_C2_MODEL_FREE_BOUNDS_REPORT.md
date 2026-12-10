# U391-C2 — source-conditioned inventory bounds and water secant diagnostics

**Decision: PARTIALLY_SUPPORTED / DESCRIPTIVE_ONLY.** No species equilibrium constants, coordination numbers, or standard-state free energies are fitted.

## 1. Source verification and scope

### Woodhead et al. 2019

David Woodhead et al., “Nitric Acid Extraction into a TODGA Solvent Modified with 1-Octanol,” *Solvent Extraction and Ion Exchange* 37(2), 173–190 (2019), DOI [10.1080/07366299.2019.1625201](https://doi.org/10.1080/07366299.2019.1625201). Public KIT postprint and SI: https://publikationen.bibliothek.kit.edu/1000096463/80255065

- Table SI 2 is in the combined postprint/SI, PDF pp. 25–26 (zero-based pages 25–26 in the browser PDF view), lines 894–987 in the extracted text.
- Series 4 is TODGA in Exxsol D80, A/O=1, ambient approximately 20–25 °C; the 27 observations comprise nine TODGA levels crossed with three initial aqueous acidities (0.969, 2.858, 5.872 M).
- The paper reports the “estimated error” as one standard deviation from a heteroscedastic gPROMS error model (SI note below Table SI 2). It is not a hard uncertainty bound or a joint confidence interval.
- The article's abstract and main text say that the preferred nitric-acid/TODGA model considered 4:1, 3:1, 2:1, 1:1 and 2:2 HNO3:TODGA adducts. The predicted speciation tables are model outputs, not direct spectroscopic species identification.

### Baldwin et al. 2018

Anna G. Baldwin et al., “Outer-Sphere Water Clusters Tune the Lanthanide Selectivity of Diglycolamides,” *ACS Central Science* 4(6), 739–747 (2018), DOI [10.1021/acscentsci.8b00223](https://doi.org/10.1021/acscentsci.8b00223). The 29 metal/water observations and two blanks are transcribed in U391-B from SI Tables S1/S4. The rows are source-rounded. The source-derived water/nitrate ratio assumes a three-ligand model and is not used as an independent species observation.

## 2. Acid inventory constraint

For a sole 1:1 ligand-bearing acid adduct HL, its concentration cannot exceed total TODGA:

`[HNO3]org = [HL] <= [TODGA]T`.

For Woodhead Series 4 at 5.872 M initial acid, the reported organic-acid/TODGA ratios range from 1.68 to 1.893; all nine exceed one. Applying the paper's reported one-standard-deviation error downward once still leaves a positive excess of total organic acid over TODGA.

Across the nine high-acid observations, the calculated one-sigma-stressed excess is approximately 0.0325–0.2572 M, or approximately 39–44% of the corresponding error-adjusted organic-acid inventory.

**Interpretation boundary:** this is a sensitivity stress test, not a formal lower confidence bound. The error is model-estimated and heteroscedastic; a one-sigma subtraction does not establish a guaranteed minimum. Conditional on the reported concentration basis, it falsifies the restricted accounting model in which *all* organic acid is present only as 1:1 ligand-bearing HL. It does not disprove that HL exists, nor distinguish free dissolved acid, higher acid/TODGA adducts, aggregates, or other acid-bearing forms.

An important independent consistency point is that Woodhead et al. themselves fit a broader acid/TODGA adduct family. That supports expanding the acid inventory model class for this solvent system, but does not make the fitted speciation a direct molecular observation or establish that the same adduct set applies to metal-loaded systems or other extractants.

## 3. Water-response finite differences

For each lanthanide, adjacent-point secant slopes were calculated directly from the rounded Baldwin values:

`s_j = (W_{j+1}-W_j)/(C_{org,j+1}-C_{org,j})`.

The secants are not uniformly non-increasing: discrete concavity violations occur for La, Sm, Gd, Dy and Tm; Pr has none. Because each element has only four to six points, and because values are rounded, this is a shape diagnostic only. It cautions against imposing a universal concave saturation curve, but it does not demonstrate a mechanistic breakpoint or a lanthanide-series transition.

## 4. Consequences for the unified response theory

Keep four quantities distinct:

1. Total organic acid inventory, (H_{org}).
2. Acid consumed in ligand-bearing species, (U_H=sum_s h_s c_s).
3. Total organic water inventory, (W_{org}).
4. Water-associated ligand consumption, (U_W=sum_s ell_s c_s).

Inventory moments and ligand-consumption moments are not interchangeable. A measured (H_{org}) or (W_{org}) does not by itself identify (U_H) or (U_W). Woodhead's model is a source-specific acid partition model; Baldwin's water data are a separate medium and do not provide a crossed acid/water design. Do not jointly fit them as one experiment.

## 5. Reproduction

```sh
node scripts/u391/u391_c2_model_free_bounds.mjs
python tests/test_u391_c2_model_free_bounds.py -v
```

Machine-readable result: `outputs/u391/U391_C2_MODEL_FREE_BOUNDS.json`.

## 6. Remaining provenance gates

The KIT postprint URL and SI table/page provenance are now explicit. Raw PDF bytes and SHA256 are still not frozen in the repository; this environment's direct binary download attempt failed. Baldwin SI raw bytes likewise still require a successful download and hash. The transcription should remain marked as source-transcribed, not raw-file-frozen, until those files are acquired and independently re-transcribed.
