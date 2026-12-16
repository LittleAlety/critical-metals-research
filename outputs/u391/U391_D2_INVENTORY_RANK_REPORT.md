# U391-D2 — stoichiometric inventory observability audit

Status: **DESIGN_RESULT / NOT_EXPERIMENTALLY_TESTED**.

## Question

Can bulk measurements of organic-phase acid, water, bound extractant and total metal uniquely recover the concentrations of candidate molecular species?

## Hypothetical candidate basis

For design analysis only, candidate columns are represented by the stoichiometric vector (HNO3, H2O, TODGA, metal):

- Acid-bearing: HL, H2L, HL2, H3L, H4L, H2L2.
- Water-bearing: LW, LW2.
- Metal-containing: ML2W, ML2W2, ML3W.

These are candidate stoichiometric patterns, not assertions that all these species exist in either source experiment. The linear inventory model is y=A c, where c is the vector of species concentrations.

## Result

The observation matrix rows are bulk H inventory, bulk W inventory, TODGA-bound ligand inventory, and total metal inventory.

| Bulk measurements included | Matrix rank | Candidate species | Nullity |
|---|---:|---:|---:|
| H inventory | 1 | 11 | 10 |
| H + W inventories | 2 | 11 | 9 |
| H + W + ligand inventory | 3 | 11 | 8 |
| H + W + ligand + metal inventories | 4 | 11 | 7 |

Even all four bulk inventory moments leave a seven-dimensional linear null space for this candidate species set. Therefore, measuring total acid and total water is valuable but does not, by itself, identify individual adducts or distinguish inner-/outer-sphere water.

The count of seven is specific to this explicitly enumerated hypothetical species basis. It is not a universal minimum for every chemical model. The rank calculation is a linear inventory observability result, not a complete thermodynamic identifiability theorem: equilibrium laws, activity coefficients, known initial totals, multiple independent conditions and species-selective measurements can add constraints.

## Experimental design consequence

A useful next experiment should not merely add another total loading number. It should combine:
1. independent acid and water inventories;
2. free TODGA or free-ligand activity;
3. metal mass balance with aqueous concentration measured directly rather than obtained by subtracting rounded concentrations;
4. at least one genuinely species-sensitive measurement (for example, validated vibrational/NMR/XAS/TRLFS signal with a defensible response model);
5. independently varied acid and water activities rather than co-varied conditions.

For each candidate sensor, add its calibrated response vector as a new observation row and recompute rank/conditioning before committing to a large experimental matrix.

## Reproduction

```sh
python scripts/u391/u391_d2_inventory_rank.py
python tests/test_u391_d2_inventory_rank.py -v
```

Machine-readable output: `outputs/u391/U391_D2_INVENTORY_RANK_RESULTS.json`.
