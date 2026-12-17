# CT-SCCS v1 — MASTER PLAN

**Constraint Theory of Source-Conditioned Competitive Coordination Selectivity**

Status: ACTIVE. Long-run autonomous research program, WP001–WP080.
Protocol: `MASTER_PROMPT_DEEPSEEK_FLASH.md` (v1.0).
Scientific charter: `SCIENTIFIC_CHARTER.md`.

## 1. Scientific objective

Establish and test CT-SCCS: a constraint theory of source-conditioned competitive
coordination selectivity for rare-earth extraction, expressed as an explicit
thermodynamic model with identifiable parameters, partial-identification and
direction certificates, independent prediction, domain of validity,
falsifiability conditions, uncertainty propagation and reproducible software.

The goal is **not** to prove a unified theory correct. Falsification, limited
validity, partial support, non-identifiability and independent-prediction failure
are all valid outputs.

## 2. Core objects

For metals A/B and isomers I/II:

    F = (D_A,I * D_B,II) / (D_B,I * D_A,II)
    ddG = -RT ln F

A distribution ratio is modelled as `D_M,L = a_M * b_L * h_M,L`. In the 2x2
double ratio the pure metal factor `a_M` and pure ligand factor `b_L` cancel
exactly; the object of study is the non-separable metal-ligand interaction
`h_M,L`.

Known LI/LII benchmark (Liu, DOI 10.1039/d1ra07020g), already seen by the analyst:

| metal pair | F | ddG (kJ/mol) @ 298.15 K |
|---|---:|---:|
| Lu/La | 9.473636819886046 | -5.573966783563294 |
| Dy/Nd | 5.415526 | -4.187628 |
| Sm/Nd | 3.355990 | -3.001390 |
| Gd/Eu | 1.999020 | -1.717068 |

These are **retrospective** anchors, not independent prediction targets.

## 3. Work packages

Stage I   WP001-WP006   Research engineering foundation.
Stage II  WP007-WP014   Literature and experimental data.
Stage III WP015-WP020   Chemical structures and species.
Stage IV  WP021-WP028   Computational method validation.
Stage V   WP029-WP036   Joint conformer ensembles.
Stage VI  WP037-WP044   Liquid-phase thermodynamics.
Stage VII WP045-WP050   Unified theory.
Stage VIII WP051-WP056  Physics-constrained machine learning.
Stage IX  WP057-WP062   Independent prediction.
Stage X   WP063-WP070   Additional theoretical predictions.
Stage XI  WP071-WP076   Stress tests.
Stage XII WP077-WP080   Formal closure.

Detailed per-package specs live in `work_packages/WPxxx.md`.
Machine-readable registry: `WP_REGISTRY.yaml`. Dependency graph:
`DEPENDENCY_GRAPH.json`.

## 4. Key invariants (must hold in all implementations)

1. Swap metals A/B -> F becomes 1/F.
2. Swap ligands I/II -> F becomes 1/F.
3. Swap both -> F invariant.
4. Pure metal multiplicative factors cancel exactly.
5. Pure ligand multiplicative factors cancel exactly.
6. Common scaling of all D leaves F invariant.
7. Conformer ordering does not change the ensemble result.
8. Physical degeneracy handled correctly: duplicate representations do not
   change the result.
9. Common energy-reference shift leaves energy differences invariant.
10. Thermodynamic cycles close.
11. Negative activities and negative distribution ratios are rejected.
12. Element, charge and inventory conservation hold.

## 5. Non-negotiable constraints from history

- Do **not** keep spending compute on pure free-ligand MMFF energy weighting;
  the U404 preflight showed this does not resolve P6.
- `ETKDG` proposal counts are not equilibrium populations.
- Free-ligand preorganisation factor cancels exactly at equal coordination
  stoichiometry.
- All four P6 states MUST share one stoichiometry `n`; otherwise F measures a
  stoichiometry difference, not selectivity.
- La, Lu and open-shell lanthanides differ in electron structure; methods must
  be validated per element, not assumed.
- Historical frozen files are never silently rewritten; corrections are appended.
