# U394-A08 — Independent Nobley–Jensen 2025 source audit

Date: 2026-12-11
Branch: `research/u388-independent-parameters`

## Source and condition block

Nobley WS, Jensen MP. *The impact of phase modification on the equilibrium and kinetics of lanthanide(III) extraction from nitric acid media by TODGA*. RSC Advances 2025, 15, 43941–43954. DOI: 10.1039/d5ra06417a. Open access under CC BY-NC 3.0.

The study examines Nd(III) extraction by TODGA in n-dodecane with DHOA and TBP modifiers. The extraction experiments use O/A=1:1, initial Nd=4.90 mM, and 22 °C (approximately 295.15 K).

Two useful condition blocks:
- TODGA dependence: aqueous HNO3=0.50 M; TODGA=0.060–0.40 M; modifier=0/0.25/1.0 M.
- Acid dependence: aqueous HNO3=0.20–3.0 M; TODGA=0.10 M; modifier=0/0.25/1.0 M.

## Recovered published summary data

### DHOA: coordination order remains close to unmodified TODGA

Published Table 1 D-vs-TODGA slopes:
- Unmodified: 3.33 ± 0.05.
- 0.25 M DHOA: 3.23 ± 0.09.
- 1.0 M DHOA: 3.41 ± 0.14.

Differences relative to unmodified are −3.0% and +2.4%, respectively. The differences are less than one quadrature-combined reported ±2σ uncertainty. This is consistent with the authors' conclusion that DHOA behaves primarily as a cosolvent/outer-sphere modifier rather than displacing TODGA from the metal coordination sphere.

### TBP: a distinct coordination effect

Published Table 2 slopes against free TODGA:
- Unmodified: 3.25 ± 0.05.
- 0.25 M TBP: 2.86 ± 0.05 (−12.0%).
- 1.0 M TBP: 2.53 ± 0.08 (−22.2%).

The slope differences are approximately 5.5 and 7.6 quadrature-combined reported ±2σ units. The paper also reports the bulk exchange:

\[
\mathrm{Nd(TODGA)_3(NO_3)_3 + TBP}
\rightleftharpoons
\mathrm{Nd(TODGA)_2(TBP)(NO_3)_3 + TODGA}
\]

with (K=0.752\pm0.043). This is an independent mechanistic constraint that a phase modifier can enter the inner coordination sphere and change the TODGA stoichiometry.

## Acid dependence and data availability

The study varies aqueous HNO3 from 0.20 to 3.0 M and reports nonlinear D-versus-nitrate-activity curves for DHOA-modified phases. The authors explicitly state that more detailed fitting requires knowledge of the organic phase composition, including nitric-acid extraction and free-extractant concentration, which is unavailable for those modified systems.

The paper's data-availability statement says equilibrium D and rate data are in the SI. The SI PDF was not recovered in this pass; this audit therefore transcribes only main-article Table 1 and Table 2 summary slopes. It does not fabricate raw D points or digitize the acid curve.

## What this source contributes to U394

1. It is an independent experimental source for Nd acid/ligand/phase-modifier behaviour.
2. It supplies an external constraint on TODGA coordination order and modifier-specific coordination.
3. It supports separating DHOA-like cosolvent effects from TBP-like ligand-exchange effects.
4. It does **not** provide a directly measured organic water-loading series in the transcribed tables. It cannot independently validate the water term or the full acid-water-metal coupling.

Therefore, this source should enter U394 as an independent acid/ligand/modifier constraint, not be pooled with Baldwin's water-loading observations or used as a cross-source validation of water co-extraction.

## Reproducibility

Added:
- `data/transcribed/nobley2025_table1_slopes.csv`
- `data/transcribed/nobley2025_table2_slopes.csv`
- `scripts/u394/u394_a08_nobley2025_source_conditioned_slopes.mjs`
- `outputs/u394/U394_A08_NOBLEY2025_SOURCE_AUDIT.json`

GitHub Actions run `48822794779` completed successfully. The A08 audit is included in the full U393/U394 workflow.

## Classification

`U394_A08_INDEPENDENT_ACID_LIGAND_MODIFIER_CONSTRAINT_RECOVERED; RAW_SI_D_NOT_YET_RECOVERED; WATER_COEXTRACTION_CROSS_VALIDATION_OPEN`.
