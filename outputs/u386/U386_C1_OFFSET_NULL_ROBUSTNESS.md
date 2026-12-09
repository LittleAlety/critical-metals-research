# U386-C1 — Offset-null and contrast robustness audit

Input: U386_A_COMMON_PAIR_RECOMPUTATION.md, blob 762c1aef6392308bc9a9e169884caa921d7e7815. Computed from its rounded derived contrasts, not primary measurements.

For eight metals let x_m be the difference between source-specific ligand replacement responses in kJ/mol. A uniform medium offset predicts x_m constant. The identity sum_{m<n}(x_m-x_n)^2 = n sum_m(x_m-mean(x))^2 gives a centered RMS departure of 3.0992 kJ/mol from the uniform-offset null. This is a descriptive effect size, not a significance test.

## Contrast margin sensitivity

Both source contrasts must exceed the stated absolute margin (kJ/mol). Margins are sensitivity scenarios, not measured error bounds.

| Margin | Eligible | Opposite signs |
|---:|---:|---:|
| 0 | 28 | 19 |
| 0.1 | 24 | 16 |
| 0.25 | 22 | 15 |
| 0.5 | 20 | 13 |
| 1 | 9 | 7 |
| 2 | 1 | 1 |

## Delete one metal

| Deleted metal | Pairs | Flips | Centered RMS kJ/mol |
|---|---:|---:|---:|
| La | 21 | 14 | 3.1607 |
| Nd | 21 | 12 | 2.5822 |
| Sm | 21 | 12 | 2.9292 |
| Eu | 21 | 14 | 2.9796 |
| Gd | 21 | 16 | 3.2744 |
| Dy | 21 | 15 | 3.2551 |
| Er | 21 | 17 | 3.1138 |
| Lu | 21 | 14 | 3.1845 |

## Design identifiability

With two source blocks, intercept plus acid identity and diluent identity has rows [1,0,0] and [1,1,1]. Rank is 2; null vector [0,1,-1] means acid and diluent coefficients are exactly aliased. Adding a laboratory indicator identical to the source indicator adds another null direction. Repeated metal-ligand cells do not break this alias. A third independent source is not sufficient unless its condition vector breaks the alias. A crossed acid/diluent design is needed to estimate their interaction.

No uncertainty model, independent review, or primary image re-extraction was performed. No causal attribution or species assignment is justified. Status: DESCRIPTIVE_ONLY.
