# U393-A — source-stratified reanalysis and condition compatibility gate

**Status: EXPERIMENTAL_DESCRIPTIVE / NOT A JOINT EQUILIBRIUM FIT.**

## Purpose
The U391-B transcription combines two valuable datasets but they are not one equilibrium experiment. This stage exports the source rows into a machine-readable dataset, preserves experimental conditions, reanalyses each source separately, and makes pooling decisions explicit.

## Source-stratified data
- Woodhead 2019, DOI 10.1080/07366299.2019.1625201: 27 Series 4 rows, TODGA/Exxsol D80, ambient approximately 20–25 °C, A/O=1, three initial HNO3 levels. The source estimated error is treated only as a one-SD sensitivity stress test.
- Baldwin 2018, DOI 10.1021/acscentsci.8b00223: 29 metal rows plus two water blanks, 0.25 M TODGA/n-dodecane, initial aqueous HNO3 0.001 M, equilibrium nitrate 0.5 M, 21 °C, A/O=1. Direct organic metal and Karl-Fischer water values are retained. The source-derived water-per-nitrate quantity is excluded.

## Explicit no-pooling rule
The Woodhead and Baldwin rows are not pooled for a joint parameter fit: diluents, acid/nitrate regimes, ligand concentrations, and experimental response variables differ. They may constrain different parts of a future model only through condition-specific observation operators and shared parameters whose transferability is independently justified.

## Analysis
The reproducible script calculates:
- acid/TODGA ratio by Woodhead initial-acid group, including a one-SD downward sensitivity diagnostic;
- per-metal OLS water-versus-organic-metal slope with free intercept;
- through-baseline slopes for both reported blank values (0.046 and 0.047 M);
- leave-one-out slope ranges and rank correlations as descriptive sensitivity summaries;
- support counts in the common six-metal loading interval;
- rounded aqueous-metal equality counts to flag unsafe reconstruction of D.

## Main scientific restrictions
1. A Woodhead acid/TODGA ratio above one rejects a sole 1:1 ligand-bearing acid species as the complete organic-acid inventory under the reported concentration basis. It does not prove a particular higher adduct or aggregate.
2. Baldwin water slopes are net water uptake responses, not coordination numbers or water-binding constants.
3. Rounded initial and organic metal concentrations are not precise aqueous equilibrium measurements. Do not calculate absolute D from rounded subtraction.
4. The six metal loading ranges share only a narrow interval; sample support within it is unbalanced. Avoid a strong La-to-Tm quantitative slope ranking.
5. These two sources do not jointly identify free ligand activity, acid competition, water competition, and metal distribution constants.

## Reproduction
```sh
python scripts/u393/u393_conditioned_reanalysis.py
```
Input: `outputs/u393/U393_CONDITIONED_LOADING_DATA.json`
Output: `outputs/u393/U393_CONDITIONED_LOADING_RESULTS.json`

## Closure gates
Raw source PDF bytes and SHA256, blind second transcription, and repository-wide duplicate audit remain open. U393-A is a data-governance and source-stratified descriptive stage, not a fitted or validated unified extraction model.
