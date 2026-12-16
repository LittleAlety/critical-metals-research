# U399 — conditional selectivity transfer and held-corner low-rank audit
Date 2026-12-15. Research-only branch. Inputs: frozen Stamberga 2020 wide digitization (DOI 10.1021/acs.inorgchem.0c02861), Mowafy 2014 table transcription (DOI 10.1016/j.seppur.2014.03.005), U398 Kajan 2021 summary table (DOI 10.1039/D1RA07534A). No new raw D, water activity or transfer free energy data; inherited digitization is not revalidated. Old Baldwin D remains quarantined. This is a new analysis, not an independent replication of those measurements.

## 1. All-common-element contrasts and conditional transfer
Define g_i=RT ln(D_DMDODGA/D_TODGA) with common T=298.15 K. g_i-g_j reproduces U386 sign convention. All 8 shared elements (La,Nd,Sm,Eu,Gd,Dy,Er,Lu), two matched ligands, 28 unordered pairs; 19 sign flips and 9 same direction. Pairs share elements and are NOT independent. Stamberga conditions 3 M HCl/Isopar L + Exxal 13 versus Mowafy 1.5 M HNO3/toluene; acid and diluent effects cannot be separated. Absolute g_i is an apparent contrast, not a standard-state reaction free energy. Pearson centered shape correlation -0.441367; deleting each one of 8 elements yields correlations -0.587571 to -0.125048, all negative.
Illustrative cell-wise log10 D error bounds e=0.005,0.01,0.025,0.05,0.1: 16,15,12,6,1 flips survive a worst-case 4e error on both four-cell contrasts, respectively. These are sensitivity scenarios, not calibrated uncertainty or confidence intervals. No measurement error estimate inferred from these thresholds.
Centered raw two-source column singular values 7.69676,1.86472 kJ/mol; column-normalized values 1.20057,0.74742. The second mode accounts for about 5.54% of raw energy versus 27.93% after column normalization; rank-one approximation depends strongly on scale. Two columns cannot establish general physical rank or number of species.
Train-only leave-one-element calibration of Mowafy g using Stamberga g (eight target-source samples, one held per fold): target training mean RMSE 0.846185 kJ/mol; unit slope with fitted intercept 3.541847; nonnegative affine 0.846185; signed affine 0.890230. Thus no improvement from these cross-source linear maps relative to training target mean. This is conditional cross-source feature calibration with seven target observations per fold, NOT zero-shot source prediction. Neither sign-flip rate nor regression tests identify a mechanism or rule out all nonlinear maps.

## 2. Actual held-corner bicross validation
Stamberga complete-case 14 elements x 10 ligands (140 log10 D cells); partial columns excluded, no imputation. For held rows I and columns J, train on their complement A. The held row strips and held column strips remain observed; the intersection cells are hidden. Center training core on its own row/column means, decompose B by eigendecomposition of B^T B. For held row residual r and column residual c, predict interaction r^T V_k diag(1/s_k^2) V_k^T B^T c plus additive row/column baseline, using only training strips and core. Every corner predicted once per design. Compare fixed ranks 0–4 (rank counts interaction, not full matrix). Single-cell and disjoint adjacent 2x2 held-block designs; no rank selection on hidden target, but model comparisons are exploratory. Adjacent rows/cols follow frozen order, not random splits.

| Interaction rank | Single corner RMSE log10D | 2x2 block RMSE log10D |
|---|---:|---:|
| 0 | 0.369517 | 0.403270 |
| 1 | 0.176842 | 0.208247 |
| 2 | 0.165912 | 0.185893 |
| 3 | 0.149327 | 0.140903 |
| 4 | 0.136492 | 0.122007 |

Nonadditive latent interaction has clear conditional predictive benefit in these designs. Rank4 has lower RMSE than rank3 in these particular designs; earlier concern about rank4 overfitting is not a universal rejection, but this is not evidence of four microscopic states or independently validated optimal rank. Single-corner maximum error rises across some ranks. Calibration strips contain information on held entities; this is matrix completion, not prediction of an unseen ligand, element or source. Complete-case restriction may bias results; no measurement-level resampling or calibrated uncertainty. For a future rank decision use repeated or nested blocked CV with uncertainty and independent sources.

## 3. Kajan concentration-window confounding control
The original paper Table 1 has three total ligand concentrations per diluent class, polar 5/20/40 mM and alkane 1/2/5 mM. Comparing just the 18 polar diluents avoids the polar-vs-alkane nominal concentration window difference. Intersection of all Eu-Am slope arithmetic error rectangles still empty [0.50,0.35]. Matched primary-secondary alcohol contrasts from same carbon count have 4/6 positive margins (recomputed from U398). Regression uncertainty rectangles not simultaneous CIs; common equilibrium activities, regression weights and phase composition not assured. This is a more focused inconsistency with a common constant concentration response, not a rejection of common activity-space nonlinear theory. A centered two-metal by medium matrix has rank <=1 by construction, so Kajan cannot be counted as independent evidence for a single physical mode.
Source HTML and PubMed confirmed Kajan nominal windows; Turanov original HTML sections 3.2–3.5 and S2–S10 descriptions confirm previous contrasts and separate ion-exchange mechanism. Official Turanov supplementary link was retried but inaccessible; no raw tables recovered. No PDF analysis performed.

## 4. Evidence decision
- Conditional relative-response model: tested on frozen independent literature matrices; additive and simple cross-source scalar mapping insufficient for observed data.
- Source-internal low-rank interactions: useful for calibrated matrix completion, not zero-shot transfer; rank count not physical species count.
- Cross-medium physical calibration: BLOCKED (no matched activity perturbations or independent transfer constants); overall PARTIALLY_SUPPORTED.
- Priority: independent multimetal x multimedium raw matrices, independently calibrated activity mapping, and rank selection on truly held source/condition. No wet lab or procurement; no main merge.

Reproduce: node scripts/u399/u399_selectivity_transfer.mjs
Results: outputs/u399/U399_SELECTIVITY_TRANSFER.json (input blob SHAs included).
