# U387-0 — Baseline and correction record

## Frozen parent

- U386 final commit: `302ec9d5dc46a839bbf5ca0ad95cc7b73ee02de0`
- Parent verdict: `PARTIALLY_SUPPORTED`
- U386 scientific boundary: thermodynamic constraints transfer; conditional parameter values do not automatically transfer.

## Corrections carried into U387

1. Rank4 is not reliably supported; its CI includes zero, but this alone does not prove overfitting.
2. Acid and diluent effects require non-collinear condition blocks; “three sources” is not sufficient by itself.
3. A constant apparent slope cannot by itself falsify ML2/ML3 unless the crossover range is covered.
4. A sign flip under fixed diluent / changed acid would support acid sufficiency, not exclude acid.
5. Conditional K' and standard-state K° must remain separate.

## U387 immediate scope

- build a self-consistent finite-loading solver;
- test whether nonlinear mass balance can generate higher apparent rank;
- derive loading and speciation contributions to the interaction double difference;
- keep all conclusions synthetic until real condition vectors are recovered.

## Workflow note

U386 work was pushed to main despite the original plan requiring a research branch. U387 is created on a dedicated branch and will not modify main directly.
