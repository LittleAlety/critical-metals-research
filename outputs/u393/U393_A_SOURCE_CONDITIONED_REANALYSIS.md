# U393-A — source-conditioned reanalysis

**Classification: SOURCE_STRATIFIED_DESCRIPTIVE_REANALYSIS.** This is a reproducible reanalysis of previously transcribed source rows, not a joint equilibrium fit.

## 1. Source and condition gate

The 27 Woodhead Series 4 rows and 29 Baldwin metal rows are preserved as separate datasets. They are not pooled: Woodhead uses TODGA/Exxsol D80 at ambient temperature and three initial nitric-acid levels; Baldwin uses 0.25 M TODGA/n-dodecane, initial 0.001 M HNO3, equilibrium nitrate 0.5 M and 21 °C. Their response variables and experimental designs differ.

The data export records the original transcription script blob SHA `06902c4ed69c3d6c1606bde3e88fc8dd4e512388`. Source PDF bytes themselves remain unarchived and un-hashed.

## 2. Acid result

At initial HNO3 5.872 M, all 9/9 rows have organic acid/TODGA ratios above 1. The minimum ratio after subtracting the source-estimated error once is 1.64304, still above one. This rejects sole 1:1 ligand-bearing HL accounting as a complete organic-acid inventory under the reported concentration basis and one-SD stress test. It does not identify the alternative species or establish a specific aggregate.

At 2.858 M, 3/9 point ratios exceed one, but none remain above one after the same one-SD stress test. This distinction is retained.

## 3. Water result and loading-overlap limitation

Baldwin's direct organic water and organic metal values are analyzed without using the SI's derived water-per-nitrate column. For each metal, the script reports an OLS slope with a free intercept, two through-blank slopes (0.046 and 0.047 M), leave-one-out slope sensitivity and Spearman rank correlation.

The common organic-metal loading overlap across all six metals is only **0.007–0.016 M**. Row counts in that window are La 1, Pr 1, Sm 2, Gd 2, Dy 2, Tm 4. Therefore the data do not support a balanced six-metal matched-loading slope comparison. The full-range slopes are descriptive and confounded by different loading ranges. OLS with a free intercept and slopes constrained through the water blank differ, so the slope depends on the blank/intercept assumption.

15/29 rows have rounded initial aqueous metal concentration equal to the reported organic metal concentration. Do not subtract these rounded values to manufacture precise aqueous equilibrium concentrations or absolute distribution ratios.

## 4. Reproduction

```sh
python scripts/u393/u393_conditioned_reanalysis.py
python -m unittest tests.test_u393_conditioned_reanalysis -v
```

Input: `outputs/u393/U393_CONDITIONED_LOADING_DATA.json`
Output: `outputs/u393/U393_CONDITIONED_LOADING_RESULTS.json`

The regression test file is committed. It has not yet been executed in a complete repository checkout in this session.

## 5. Remaining gates

- Raw source PDF bytes and SHA256 for both papers.
- Blind independent second transcription.
- Repository-wide semantic duplicate audit.
- A matched experimental design with free-ligand activity, acid loading, water loading and both metal distributions measured under the same conditions.
- Activity/equilibrium constraints before claiming a thermodynamic unified model.

No equilibrium constants, coordination numbers or cross-source universal parameters are estimated here.
