# CT-SCCS v1 — SESSION HANDOFF

Last updated: 2026-12-17 ~22:25 +08:00

## 1. Remote branch and commits

- Local repo: `F:/偷偷做点东西/Critical-Metals-Research-v0.2`
- Current branch: `research/u387-nonlinear-thermodynamic-response`
- HEAD before this batch: `546ff31` (U405 non-compute items)
- This batch adds commits:
  - `1ec7dbd` chore(u388): restore u388/u404 working tree artifacts
- Remote `research/u388-independent-parameters` exists at `052ccca` (not yet
  merged locally; network fetches to github intermittently reset).

## 2. Work packages completed this batch

WP001, WP002, WP003, WP004, WP005, WP006, WP007, WP008, WP009, WP010, WP011,
WP013, WP014, WP015, WP016, WP021, WP022, WP045, WP046, WP047, WP048, WP051,
WP063, WP072.

All have standard output sets under `outputs/ct_sccs_v1/WPxxx/`.

## 3. Real commands run

- `python scripts/ct_sccs_v1/build_wp_specs.py` (80 WP specs + registry + graph)
- `python scripts/ct_sccs_v1/plan_next_batch.py`
- `python scripts/ct_sccs_v1/run_wp.py WPxxx --gate Gxx --status EXECUTED_PASS`
- `python scripts/ct_sccs_v1/set_wp_status.py WPxxx --eng ... --sci ...`
- `python scripts/ct_sccs_v1/build_status.py`
- each `wpNNN_*.py` script (deterministic)
- `python -m pytest tests/ct_sccs/test_invariants.py` → 16 passed
- `git add ... && git commit`

## 4. Real test results

- `tests/ct_sccs/test_invariants.py`: 16/16 passed (swap reciprocity, factor
  cancellation, common scaling invariance, ensemble order/offset invariance,
  degeneracy equivalence, negative D rejection, schema validation).
- u388 suite (restored): 2/2 passed.

## 5. Key scientific results

- WP045 cancellation theorem: 2000 random cases, max abs error 1.1e-13; swap
  products = 1.0.
- WP046 identifiability: 1 design point → rank = n_metals = p/2; 2 distinct
  design points → full rank.
- WP048: estimable combination identifiable, individual logK not.
- WP047 response boundary: response in [1, N] for positive coefficients.
- WP051 baseline: 6359 double ratios from Stamberga wide matrix; median F 1.39;
  38% with F>2.
- WP016 lanthanide registry: 15 trivalent lanthanides with charge 3,
  4f^n multiplicity.
- WP011: LI C22H44N2O3, LII C22H44N2O3, distinct InChIKeys (constitutional
  isomers).
- U405 HPC v8 four-state single points (PBE/def2-SVP) all NORMALLY;
  ddE(Lu/La, LI/LII) = +199.73 kJ/mol vs retrospective benchmark −5.57 kJ/mol
  (≈205 kJ/mol discrepancy; gas-phase single points, structure assumptions).

## 6. Failures and blockers

- GitHub fetch intermittently clears; retry needed.
- WP048 first run had a null-space shape bug and wrong estimable target; fixed.
- run_wp.py originally clobbered RESULTS.json when `--results` omitted; fixed
  (preserves existing RESULTS.json).
- `_u405_hpc` is outside the repo (`F:/偷偷做点东西/_u405_hpc`), not committed.
- HPC job 5173006 (opt_La_LI) still RUNNING (~4h) at last check.

## 7. Running HPC job

- WHU HPC bridge: `E:/软件/超算连接/hpc/hpc.ps1`
- Job 5173006 hpxg `opt_La_LI` RUNNING on n0334, elapsed ~4h.
- Also completed: 5172808 u405_v8_sp four-state single points.

## 8. Next batch ready work packages

WP012, WP018, WP023, WP052, WP057, WP064, WP065, WP067, WP073.

## 9. Scientific constraints to keep

- All four P6 states share one stoichiometry n.
- LI/LII known values are retrospective only.
- No MMFF weighting as thermodynamic population.
- No solution free energy from gas-phase single points without caveat.
- Gate thresholds frozen; do not lower to unlock.

## 10. Files next call should read first

- `research_program/ct_sccs_v1/CURRENT_STATE.json`
- `research_program/ct_sccs_v1/WP_REGISTRY.yaml`
- `research_program/ct_sccs_v1/SESSION_HANDOFF.md` (this file)
- `research_program/ct_sccs_v1/EVIDENCE_LEDGER.csv`

## 11. Lead / authorization

- No Lead escalation needed yet.
- No user authorization needed for ordinary work.
