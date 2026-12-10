# U393-B1 conditional inventory bounds

Input blob 522c139cffc782daff69fd8b43b053f38bba2248. Evidence: conditional mathematical bounds on existing experimental transcription, not new measurements.

Assume all organic acid is ligand-associated, total ligand inventory L is conserved on the reported concentration basis, and acid per ligand is bounded by q. If X is ligand inventory in species with acid/ligand >1, then H <= L+(q-1)X. Thus X/L >= max(0,(H/L-1)/(q-1)). Acid in those species is at least q(H-L)/(q-1) when H>L. These are sharp inventory inequalities under the stated assumptions, not equilibrium fractions. Ligand-free acid or a different phase-volume basis invalidates the interpretation. q=2,3,4 are sensitivity cases, not established species assignments.

For metal loading M and minimum p ligands per metal, free ligand <= L-pM. Negative upper bound means the assumed inventory is infeasible, not that free ligand is negative. Other ligand sinks can only lower this bound. No activity coefficient is inferred.

## Results

```json
{
  "closure_residual_range_M": [
    0.027000000000000024,
    0.17900000000000027
  ],
  "positive_closure_count": 27,
  "high_acid": [
    {
      "q": 2,
      "minimum_ligand_fraction": 0.6799999999999999,
      "minimum_stress_fraction": 0.6430400000000001,
      "minimum_acid_fraction": 0.8095238095238095
    },
    {
      "q": 3,
      "minimum_ligand_fraction": 0.33999999999999997,
      "minimum_stress_fraction": 0.32152000000000003,
      "minimum_acid_fraction": 0.6071428571428571
    },
    {
      "q": 4,
      "minimum_ligand_fraction": 0.22666666666666666,
      "minimum_stress_fraction": 0.21434666666666669,
      "minimum_acid_fraction": 0.5396825396825398
    }
  ],
  "water": [
    {
      "p": 2,
      "feasible_count": 29,
      "infeasible_ids": [],
      "minimum_feasible_free_ligand_upper_M": 0.096
    },
    {
      "p": 3,
      "feasible_count": 29,
      "infeasible_ids": [],
      "minimum_feasible_free_ligand_upper_M": 0.019000000000000017
    },
    {
      "p": 4,
      "feasible_count": 27,
      "infeasible_ids": [
        "1107La28",
        "1107Pr14"
      ],
      "minimum_feasible_free_ligand_upper_M": 0.017999999999999988
    }
  ]
}
```

All 27 Woodhead rows have positive nominal acid closure residual aq+H-initial under equal unchanged phase volumes. This is a diagnostic requiring source-table definitions, phase volumes and uncertainty/covariance review, not evidence of acid creation. Do not impose exact nominal concentration closure in fitting before resolving it. No correction is applied.

Reproduce: node scripts/u393/u393_b1_inventory_bounds.mjs. The same analysis function and five assertions were executed in the available JavaScript runtime; the committed Node entrypoint and full repository suite were not executed. Source PDF byte freezing and independent transcription remain open.
