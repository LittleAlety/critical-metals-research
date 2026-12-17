# CT-SCCS v1 — SESSION HANDOFF

Last updated: 2026-12-17 ~23:30 +08:00

## 1. Remote branch and commits

- Local repo: `F:/偷偷做点东西/Critical-Metals-Research-v0.2`
- Current branch: `research/u387-nonlinear-thermodynamic-response`
- Base before this session: `546ff31` (U405 non-compute items)
- Commits this session:
  - `1ec7dbd` restore u388/u404 working tree artifacts
  - `6b3644a` CT-SCCS v1 infrastructure + 24 executed WPs
  - `886cc20` additional WPs (WP012–WP029, WP040–041, WP045–073 subset)
  - `1e16259` WP023, WP040-042, WP053-054, WP066, WP071
  - `a2a40ab` WP055-056 + state refresh
- Remote: `origin/research/u387-nonlinear-thermodynamic-response` at `2ed24ea`
  (different lineage, parent 302ec9d5; not fetchable due to repeated
  "invalid index-pack output" / connection reset). **Do NOT force-push over it.**
- **Push done to new branch `research/ct-sccs-v1-longrun`** at `8cf7310`
  (verified via ls-remote). This branch holds this session's commits and is the
  CT-SCCS v1 long-run branch per protocol.
- Remote also has `research/u388-independent-parameters` at `052ccca`.

## 2. Work packages executed

48 of 80 marked EXECUTED_PASS. Completed:
WP001-011, WP012, WP013, WP014, WP015, WP016, WP017, WP018, WP019, WP020,
WP021, WP022, WP023, WP024, WP025, WP029, WP040, WP041, WP042, WP045, WP046,
WP047, WP048, WP051, WP052, WP053, WP054, WP055, WP056, WP057, WP058, WP063,
WP064, WP065, WP066, WP067, WP071, WP072, WP073.

Scientific status highlights:
- SUPPORTED: WP045, WP046, WP047, WP048, WP016, WP021, WP023, WP029, WP053,
  WP054, WP063, WP071, WP072.
- INCONCLUSIVE: WP024 (no geometry data), WP025 (gas-phase method gap),
  WP040, WP041, WP042.
- NOT_IDENTIFIABLE: WP065, WP066.
- PROSPECTIVE_BLOCKED: WP057, WP058.
- SUPPORTED_CONDITIONALLY: WP064, WP067, WP055, WP056.

## 3. Real commands run

- `python scripts/ct_sccs_v1/build_wp_specs.py` → 80 WP specs
- `python scripts/ct_sccs_v1/plan_next_batch.py`
- `python scripts/ct_sccs_v1/run_wp.py WPxxx --gate Gxx --status EXECUTED_PASS`
- `python scripts/ct_sccs_v1/set_wp_status.py WPxxx --eng ... --sci ...`
- `python scripts/ct_sccs_v1/build_status.py`
- per-WP scripts `scripts/ct_sccs_v1/wpNNN_*.py`
- `python -m pytest tests/ct_sccs/test_invariants.py` → 16 passed
- `python -m unittest discover -s tests -p "test_u388*"` → 2 passed
- Git commits (see §1)

## 4. Key scientific results

- WP045 cancellation theorem: max error 1.1e-13 over 2000 random cases.
- WP046: 1 design point → rank = p/2; 2 distinct points → full rank.
- WP048: estimable combination identifiable, individual logK not.
- WP047: response in [1, N], positive coefficients.
- WP025 method benchmark: gas-phase PBE/def2-SVP ddE(Lu/La, LI/LII) =
  +199.73 kJ/mol vs retrospective benchmark −5.57 kJ/mol; F_gas ≈ 1e-35;
  discrepancy 205 kJ/mol. This is the central method-gap finding.
- WP023: all four v8 single points SCF converged (ORCA NORMALLY).
- WP053: additive RMSE 0.305, additive+rank1 0.153 (log10 D).
- WP071: deletion tests robust (base 0.305, worst 0.315).
- WP055: residual q90 = 0.49 (in-sample, not calibrated).

## 5. HPC

- **5173006 `opt_La_LI` TERMINATED NORMALLY but NOT CONVERGED** (6h49m, 252
  cycles, "reached the maximum number of iterations"; last cycle RMS grad
  1.27e-4, MAX gradient 9.24e-4, MAX step 0.055 — near but not converged).
  Last geometry in `~/project/u405_v9/La_LI.xyz` (E -2069.049794990608).
- **5182892 `opt_La_LI_r2` SUBMITTED** (2026-12-18 00:58) restarting Opt from the
  last geometry with `%geom MaxIter 200`; sbatch+inp in
  `calculations/ct_sccs_v1/WP032/`. PENDING at last check.
- Completed: 5172808 u405_v8_sp (four single points).
- Bridge: `E:/软件/超算连接/hpc/hpc.ps1`.
- Background sleep job `j-r4c0vb` (3h) and HPC monitor `j-7m90oo` running.

## 5b. Latest HPC result (2026-12-18 02:17)

- **All four geometries converged** (HURRAY=1):
  La_LI -2069.050076126507, La_LII -2069.056809922623,
  Lu_LI -3273.976420466720, Lu_LII -3273.982504091456 Eh.
- Gas-phase optimized ddE(Lu/La x LI/LII) = -1.707 kJ/mol (F 1.991),
  vs +199.73 kJ/mol for unoptimized single points (relaxation ~201 kJ/mol).
  Retrospective benchmark -5.574 kJ/mol (F 9.474): discrepancy 3.87 kJ/mol.
- WP032 executed PASS (species preserved); WP036 preliminary NEEDS_REVIEW.
- Converged xyz in structures/ct_sccs_v1/WP019/*_opt.xyz.
- **5185227 u405_freq** submitted (PBE/def2-SVP Freq for 4 states) PENDING.

## 6. Blockers

- GitHub fetch/push: connection reset. Local work committed; push pending.
- Remote branch advanced (2ed24ea); need fetch+pull/rebase before push.
- Only WP026/WP027 READY and both need HPC electronic structure.
- 32 WPs PLANNED depend on results not yet available.

## 7. Next batch (after HPC)

When opt_La_LI finishes: collect optimized geometry, launch companion opt jobs
(La_LII, Lu_LI, Lu_LII), then WP026/WP027 and downstream WP030-036.

## 8. Read first next call

- research_program/ct_sccs_v1/CURRENT_STATE.json
- research_program/ct_sccs_v1/WP_REGISTRY.yaml
- research_program/ct_sccs_v1/SESSION_HANDOFF.md
- research_program/ct_sccs_v1/EVIDENCE_LEDGER.csv
