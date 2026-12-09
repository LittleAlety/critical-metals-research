# U384 — Identifiability and minimum-observable analysis

## Status

This is a model-structure audit. It does not fit experimental data.

## Core result

For the simplified two-species model

`D=K2 aL^2 + K3 aL^3`

the ratio `K3/K2` controls the crossover activity, while an overall multiplicative scale controls the magnitude of `D`.

With only one ligand concentration point, K2 and K3 are not separately identifiable.

With several concentration points spanning a narrow range, K2 and K3 can be strongly correlated; an apparent slope can be estimated, but the crossover may remain outside the observed range and therefore be weakly identified.

With total ligand instead of free-ligand activity, the fitted K2/K3 ratio is conditional on the assumed ligand-balance model. Acid adduct, water adduct, aggregation and metal loading can all shift the apparent crossover.

## Minimum observables by hypothesis

| Question | Minimum additional observable |
|---|---|
| ML2 vs ML3 coexistence | at least 5–7 ligand concentrations over a range wide enough to show curvature, at fixed acid and metal |
| Free ligand vs total ligand | equilibrium free-ligand activity or a validated organic-phase activity model |
| Acid-adduct confounding | equilibrium acid loading in the organic phase at each condition |
| Water-loading confounding | equilibrium water content or an independent organic-phase hydration measurement |
| Aggregation confounding | concentration-dependent spectroscopy/scattering or an independently validated aggregation model |
| Equilibrium vs kinetic D | time-course plateau plus reproducibility from both mixing directions |
| Direct stoichiometry | spectroscopy or mass spectrometry that can distinguish candidate species |
| Cross-source thermodynamic comparison | identical standard-state and activity conventions, or direct matched-condition comparisons |

## Identifiability verdict

The present repository evidence is sufficient to motivate the mixed-species model and to derive predictions, but not sufficient to identify K2, K3, free-ligand activity and acid loading simultaneously.

**Status:** `PARTIALLY_IDENTIFIABLE_ONLY_WITH_ADDITIONAL_OBSERVABLES`.
