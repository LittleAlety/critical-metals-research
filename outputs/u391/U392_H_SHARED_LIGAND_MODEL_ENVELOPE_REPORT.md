# U392-H — shared free-ligand balance and candidate-model envelope

**Evidence status: COMPUTATIONALLY_SUPPORTED / SYNTHETIC_ONLY.**

## Objective
Test whether a shared free-ligand inventory, combined with bulk organic acid and water observations, is sufficient to produce a finite two-metal loading/selectivity interval across alternative acid- and water-adduct candidate sets.

## Model
The stoichiometric basis has 17 hypothetical candidate species. The total TODGA row includes a separate free-ligand species `L_free`, so the common ligand balance is:
`L_total = L_free + sum_s(n_L,s c_s)`.
Four nested/alternative candidate sets are evaluated: core, acid-rich, water-rich, and combined. All include the same explicit free-ligand pool.

The bulk-only observation set contains organic H, organic water and total TODGA. A second set additionally includes measured organic metal-A and metal-B inventories.

## Results and interpretation
The LP audit finds that all four candidate sets can satisfy the synthetic H/W/L observations while allowing the metal-B organic loading to reach zero. Therefore the A/B loading ratio has no certified finite upper bound from H/W/L/TODGA inventories alone.

When both total organic metal inventories are directly observed, all four species models return the same loading-ratio interval. This is not a failure of the method: total metal loading is a linear inventory functional, independent of how that metal is partitioned among microscopic complexes. The information comes from the metal inventory observations, not species identification.

This establishes an important boundary: a finite total-metal inventory ratio is not, by itself, a mechanistic or thermodynamic prediction of the equilibrium separation factor. To predict separation without directly observing both organic metal inventories requires additional equilibrium laws, free-ligand activity, activity coefficients, and phase-partition constraints.

Machine-readable output: `outputs/u391/U392_H_SHARED_LIGAND_MODEL_ENVELOPE.json`.

## Tests
Four tests check explicit free ligand in every model, zero-denominator detection without metal observations, speciation-invariance with measured metal inventories, and evidence-scope labeling.

Run:
```sh
python -m unittest tests.test_u392_h_shared_ligand -v
python scripts/u391/u392_h_shared_ligand.py
```

## Limitations
- No Baldwin/Woodhead experimental rows are fitted in this stage.
- Free ligand is included in a shared inventory balance, but no activity law is imposed.
- No equilibrium constants or activity coefficients are estimated.
- The four candidate sets do not exhaust possible missing species.
- The next valid step is to recover matched condition-level metal distribution data and impose thermodynamic constraints without reusing target-derived quantities as predictors.
