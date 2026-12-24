# U3.2.1 ligand-response slope and acid-selectivity screen

Status EXPLORATORY; no G64 unlock. New supplementary analysis, not a blind validation. Prior branch baseline 901db8f1d121d20ed570d2d9f4e094387394ac72.

## Data and provenance

Mowafy et al., DOI https://doi.org/10.1080/07366299.2021.1925002, retrieved article text at https://www.researchgate.net/publication/351635628_Extraction_Behaviors_of_Critical_Rare_Earth_Elements_with_Novel_Structurally_Tailored_Unsymmetrical_Diglycolamides_from_Acidic_Media . Fig 8 section reports four numerical ligand-concentration slopes and printed +/- quantities; the meaning of the uncertainty and exact fixed HCl concentration were not verified. Table 3 contains three acid types at 2 M; exclude footnoted comparison values from other papers. Data embedded in script are numerical observations only. No PDF uploaded. Figure 8 raw points not retrieved. Zhao2025 slope input blob fa98a4202cff03db82a6da9aad7ea71532dbb4cd; axis/interval not reverified this round.

## Method

For fixed apparent slopes, delta log10 alpha_ij=(n_i-n_j) delta log10 L. Doubling gives alpha ratio 2^(n_i-n_j). The reported +/- values are propagated as a rectangular sensitivity box (not a CI), without claiming independence. Table 3 checks ratio closure in log10 units. No inference that the three acid media constitute a local perturbation, and no combining Table 3 with Fig 8 to compute a Jacobian.

|Pair|Delta n|2x L ratio|Sensitivity box|
|---|---:|---:|---:|
|Pr/La|0.070|1.050|0.889–1.240|
|Nd/La|0.040|1.028|0.865–1.223|
|Nd/Pr|-0.030|0.979|0.835–1.149|
|Dy/La|0.720|1.647|1.357–2.000|
|Dy/Pr|0.650|1.569|1.310–1.879|
|Dy/Nd|0.680|1.602|1.329–1.932|

Dy/Nd Table 3 reported alpha: HCl 3.1, HNO3 1.3, H2SO4 2.6 at 2 M. These are finite condition comparisons, not local derivatives. A same-metal constant-slope model predicts invariant selectivity with ligand loading only when slopes are equal. Difference in apparent slopes alone does not prove coordination numbers or multiple independent latent states.

## Remaining targets

Mowafy & Mohamed 2014 DOI https://doi.org/10.1016/j.seppur.2014.03.005 : Table 2 (reported slopes) and Figs 5–7 (raw La/Nd/Eu ligand scans at 1, 3, 5 M HNO3) need actual fulltext/plot access. Existing repository PLAN_E/g88_mowafy_audit/MOWAFY_AUDIT.md and PLAN_E/g89_mowafy_verify/MOWAFY_CONDITION_VERIFY.md confirm figure/table descriptions; publisher abstract confirms concentration and slope study. No numeric Mowafy2014 values invented. Candidate U062 evidence, not a gate pass.

Reproduce: node outputs/u32_ligand_response_screen/screen.cjs. Five input/identity/closure assertions passed in the execution that generated analysis.json. No HPC, DFT, MD, or historical file changes. Global ledger and manifest integration pending review.
