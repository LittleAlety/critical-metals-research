# CT-SCCS v1 — SCIENTIFIC CHARTER

## Principles

1. **Evidence first.** Every scientific conclusion must carry: claim, data
   source, method, actual result, uncertainty, evidence grade, domain of
   validity, counterexample/limitation, reproducible file path.
2. **Negative results are results.** Falsification, non-identifiability,
   insufficient data, method precision failure and failed independent prediction
   are valid outputs and must be recorded, not hidden.
3. **No speculation as computation.** A calculation not actually executed is
   marked `NOT_COMPUTED` / `NOT_APPLICABLE` / `BLOCKED`; never filled with a
   plausible number.
4. **Provenance.** Every datum has a traceable origin. Do not fabricate DOIs,
   titles, data or literature claims.
5. **Frozen protocols.** Pre-register acceptance gates; do not move them after
   seeing results. If a gate must change, state why in a new version and keep
   the original adjudication.
6. **No double counting.** Do not add a free-ligand abundance term to a node
   that already contains it (see U405 `double_count_guard`).
7. **Physical denominators.** Never present an MMFF-weighted Boltzmann weight
   as a thermodynamic population. Separate proposal, local minimum, basin,
   physical degeneracy and equilibrium probability.
8. **Units and states.** Track explicit charge, multiplicity, explicit electron
   count, ECP, relativistic treatment, solvent model, standard state.
9. **No goal leakage.** Features derived from the target distribution ratio or
   target selectivity are not independent predictors.
10. **Source independence.** A reprint is not an independent source. Same-group
    papers are not automatically independent.
11. **Honest independence.** Same model in same context changing roles is
    self-review, not independent replication.
12. **Do not lower a gate to unlock a work package.**

## Forbidden actions

- Overwriting or deleting historical frozen files.
- Writing credentials or secrets into the repository.
- Claiming a target is an independent prediction when it was already seen.
- Presenting `D_total` as free-ligand activity, crystal structure as
  solution major species, unknown temperature as 298.15 K, or unknown
  contact time as equilibrated.
- Reinterpreting a reported error of unknown meaning as a 95% CI.
- Treating a successful test run as proof that a scientific theory is true.
- Treating an execution failure as a scientific falsification.

## Evidence grades (used in EVIDENCE_LEDGER.csv)

- `PROVEN` — mathematical proof or exact algebraic identity.
- `COMPUTED` — real executed computation or data analysis.
- `DIRECT_OR_SOURCE_REPORTED` — reported in a primary source.
- `SOURCE_SPECIFIC_INFERRED` — inferred from source-specific assumptions.
- `MECHANISTIC_MODEL_NOT_EQUILIBRIUM_SPECIES` — mechanistic model only.
- `ASSUMPTION` — explicit modelling assumption.
- `REFERENCE` — external reference value.
- `DESCRIPTIVE_ONLY` — descriptive statistics, not causal/mechanistic.
- `NOT_COMPUTED` — not executed.
