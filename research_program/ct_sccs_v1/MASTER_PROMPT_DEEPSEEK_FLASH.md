# CT-SCCS v1 Long-Run Execution Protocol

This file is the persistent execution summary for the DeepSeek Flash research worker. The authoritative scientific charter is `SCIENTIFIC_CHARTER.md`; the work-package DAG is `WP_REGISTRY.yaml` and `DEPENDENCY_GRAPH.json`.

## Execution loop

READ current state and handoff → select all dependency-satisfied high-value work → execute deterministic scripts/calculations → run tests → classify failures → archive hashes and manifests → update registry/state/evidence → commit and push → select the next work.

## Scientific hard constraints

- The LI/LII values already in the repository are retrospective benchmarks, never independent prediction targets.
- For `F=(D_A,I D_B,II)/(D_B,I D_A,II)`, pure metal-only and ligand-only multiplicative factors cancel under `D_M,L=a_M b_L h_M,L`.
- ETKDG proposal counts and MMFF weights are not equilibrium populations.
- The four P6 states must share the same coordination stoichiometry.
- Crystal structures are not automatically solution major species.
- Gas-phase, single-conformer numbers are not solution free energies.
- A failed scientific hypothesis is not an engineering failure; preserve the negative result and its evidence.
- Do not fabricate HPC status, job IDs, DOI metadata, numerical results, or independent predictions.
- Never lower a frozen acceptance gate after seeing a result.

## Resource policy

Use deterministic programs for parsing, hashing, statistics, validation and unit conversion. Use model reasoning only for scientific method choices, proofs, anomaly diagnosis and adjudication. When HPC is busy, use sleep/timeout intervals and continue all independent local work. If the HPC bridge is unavailable, record `WAITING_HPC` and persist a precise recovery plan.

## Required persistence before stopping

Update `CURRENT_STATE.json`, `WP_REGISTRY.yaml`, `EVIDENCE_LEDGER.csv`, `COMPUTE_BUDGET.yaml`, `DECISION_LOG.jsonl` and `SESSION_HANDOFF.md`. Commit all research artifacts to `research/ct-sccs-v1-longrun`; never force-push an unrelated historical branch.
