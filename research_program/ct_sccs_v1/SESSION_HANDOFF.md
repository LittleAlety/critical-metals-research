# CT-SCCS v1 — SESSION HANDOFF

Last updated: 2026-12-20 15:10 +08:00

## 1. Branch and commits

- Local repo: `F:/偷偷做点东西/Critical-Metals-Research-v0.2`
- Branch: `research/u387-nonlinear-thermodynamic-response`
- Local and remote `research/ct-sccs-v1-longrun` were verified at `105d579`
  (La_LII max-iteration non-convergence recorded; r3 inputs prepared). This
  handoff refresh is pushed after commit; verify with `git ls-remote`.
- EVIDENCE_LEDGER.csv and RISK_REGISTER.csv were repaired into well-formed CSV
  (quoted internal commas; literal \n removed; missing uncertainty marked).
- `origin/research/u387-nonlinear-thermodynamic-response` at `2ed24ea` is a
  different lineage; do NOT force-push over it.
- `origin/research/u388-independent-parameters` at `052ccca`.

## 2. Work packages state (regenerated 2026-12-19)

- CURRENT_STATE was regenerated from WP_REGISTRY. The earlier manually written
  count was stale; use CURRENT_STATE.json as authoritative.
- WP030: batch 5194946 hit its 24-hour limit; recovery job 5217027 is RUNNING
  (7 converged states archived; seed19 Lu_LII in progress; seed20 not started).
- WP031/WP034/WP035: partial optimized results only (11/16 optimized geometries;
  complete four-state seeds = 2). Do not treat proposals as basins or partial
  seed19 coverage as a converged ensemble.
- WP036: NEEDS_REVIEW pending multi-seed ensemble.
- WP039: WAITING_HPC (explicit microsolvation plan only).
- WP057-WP062: PROSPECTIVE_BLOCKED (no unseen independent target).
- READY: 0 at last scheduler run; continuation depends on HPC recovery and/or
  independent-target data.

## 3. Key scientific results (new this continuation)

- All four P6 structures converged at PBE/def2-SVP (La_LI via restart 5182892).
- Gas-phase optimized ddE(SVP) = -1.71 kJ/mol; **TZVP -5.12**, TZVPP -4.94;
  gas Gibbs (SVP freq) -4.82 kJ/mol; retrospective benchmark -5.57 kJ/mol.
- WP026 basis/dispersion: spread -5.12 to +1.34 kJ/mol; **sign flip with D3BJ
  at SVP**; TZVP/TZVPP agree with benchmark within ~0.5 kJ/mol.
- WP038 CPCM implicit solvent: **gas -5.12, toluene -3.64, octanol -1.94,
  water -1.34 kJ/mol** — the gas-phase agreement does NOT survive solvation.
  This is a key caveat: continuum single-conformer solvent reduces ddE.
- WP045/046/047/048/049: cancellation theorem, rank=p/2 at one design point,
  estimable combinations, gauge invariance all PROVEN/computed.
- WP057/058/059/060/061/062: PROSPECTIVE_BLOCKED (no unseen independent target).

## 4. HPC

- WP030 job 5194946 `u405_mseed` was **CANCELLED_TIME_LIMIT** after 24h on
  2026-12-19 10:04 with 5 converged states (seed18 four states; seed19 La_LII).
- Recovery job **5217027** `u405_mseed_r2` is **RUNNING** on node n0348 (started
  2026-12-19 17:44; elapsed ~21.4h at 2026-12-20 15:06; walltime deadline
  2026-12-20 17:44). Do not duplicate it.
- Converged in recovery: seed19 La_LI / Lu_LI / Lu_LII, and **seed20 La_LI**
  (HURRAY=1, ORCA TERMINATED NORMALLY, E=-2069.045706788156 Eh). With seed19
  La_LII (-2069.052153972644 Eh), **seed19 is a complete four-state seed**;
  seed20 is partial (1/4).
- **seed20 La_LII NOT converged**: ORCA TERMINATED NORMALLY but HURRAY=0,
  reached max cycles (252, 6h55m). Final E = -2069.051123185181 Eh (stored as
  unconverged_final_energy_hartree). Last convergence: RMS gradient 3.45e-5
  YES, MAX gradient 2.50e-4 YES, RMS step 0.00553 NO, energy change -6.49e-6
  NO — close; restart from final geometry. Final XYZ archived at
  `structures/ct_sccs_v1/WP030/seed_20261220_La_LII_unconverged.xyz`.
- Now running: seed20 Lu_LI (cycle 10 at 15:06, no HURRAY). Not started: seed20
  Lu_LII (likely walltime-truncated at 17:44).
- **r3 continuation INPUTS PREPARED (NOT submitted)**: `r3_La_LII` (restart from
  final geometry, MaxIter 300) and `r3_Lu_LII` (initial geometry, MaxIter 300)
  in `calculations/ct_sccs_v1/WP030/`, sbatch `u405_mseed_r3.sbatch`. After
  5217027 ends: download latest `seed_20261220_Lu_LI.xyz` to
  `structures/ct_sccs_v1/WP030/seed_20261220_Lu_LI_unconverged.xyz`, rerun
  `scripts/ct_sccs_v1/record_seed20_lalii_maxiter.py` (adds r3_Lu_LI + rebuilds
  sbatch), upload `r3_*` + sbatch to `~/project/u405_v9`, then submit as a new
  job. Do NOT submit while 5217027 is RUNNING.
- Archived optimized geometries: 13 files (seed17 four, seed18 four, seed19
  four, seed20 La_LI), all QC pass: 84 atoms, C22 N5 O12 H44 + one La/Lu.
- WP034 `MULTI_SEED_PRELIMINARY`: complete four-state seeds [20261217, 20261218,
  20261219]. Electronic-energy ensemble proxy ddE=-2.0219 kJ/mol (F=2.2606).
  Single-seed ddE: seed17 -1.707, seed18 -4.604, seed19 **+1.167** kJ/mol
  (sign flip across seeds; spread 5.771 kJ/mol). Electronic proxy only: NOT
  Gibbs free energy and NOT an extraction prediction.
- WP035 `NOT_CONVERGED` (3 complete seeds, electronic energies): leave-one-out
  deltas La_LI 3.53, La_LII 11.14, Lu_LI 3.88, Lu_LII 9.43 kJ/mol.
- WP031 `PARTIAL_OPTIMIZED`: 13 optimized geometry files of 16 expected;
  La_LI 4 clusters (seed20 La_LI is a distinct basin by 1.0 A heavy-atom RMSD),
  La_LII/Lu_LI/Lu_LII 3 clusters each; proposal XYZs excluded.
- WP034 complete-seed coverage excludes seed20 (1/4 states) until all four
  states converge.
- Other completed jobs: 5172808 four-state SP; 5173006 opt_La_LI max cycles;
  5182892 La_LI restart converged; 5185227/5186171 frequencies; 5190319 basis
  sensitivity; 5191579/5191886 CPCM solvent jobs.
- Bridge: `E:/软件/超算连接/hpc/hpc.ps1` invoked through
  `C:/Users/Little Alety/.local/pwsh7/pwsh.exe` (PowerShell 7 required).

## 5. Blockers / next

- READY: 0. Open items:
  - WP030 multi-seed: seed20 La_LI archived (converged). seed20 La_LII did NOT
    converge (max cycles; HURRAY=0); Lu_LI running; Lu_LII not started. Only
    states with HURRAY=1 + ORCA NORMALLY enter `verified_energy_hartree` and
    ensembles. Resume via prepared r3 batch after 5217027 ends.
  - WP034/WP035 partial electronic ensemble is NOT_CONVERGED; no thermal or
    solvation contributions; sign unstable across seeds.
  - WP039 explicit microsolvation WAITING_HPC (plan only).
  - WP057-WP062 PROSPECTIVE_BLOCKED (no unseen independent target).
  - WP036 NEEDS_REVIEW pending complete ensemble / solution contributions.
- Check job 5217027 ~17:45 (after walltime 17:44). When it ends, collect only
  HURRAY=1 + ORCA NORMALLY states; for Lu_LI if unconverged download its final
  XYZ and include it in r3; then upload and submit r3 (new JobID). Do not
  duplicate running job 5217027.

## 5b. WP030 recovery audit (updated 2026-12-20 15:10 +08)

- job 5194946 ended with 24h time limit; recovery 5217027 is RUNNING (~16.3h).
- seed19 Lu_LII converged after 5h29m; seed19 is a complete four-state seed.
- seed20 La_LI converged (HURRAY=1, E=-2069.045706788156 Eh, NORMALLY).
- seed20 La_LII did NOT converge: max cycles (252), HURRAY=0, E=-2069.051123185181
  Eh; gradients YES but RMS step 0.0055 NO. r3 restart from final geometry.
- seed20 Lu_LI optimizing (cycle 10 at 15:06); Lu_LII not started; r3_La_LII and
  r3_Lu_LII inputs prepared but NOT submitted.
- 13 optimized geometries archived, all composition QC pass.
- WP034 three-seed electronic proxy: ddE -2.0219 kJ/mol, F 2.2606; single-seed
  ddE spans -4.604 to +1.167 kJ/mol (sign flip) -> convergence/sensitivity only.
- WP035 LOO deltas 3.53-11.14 kJ/mol -> NOT_CONVERGED.
- Python 3.10 tests: CT-SCCS 16/16 and u388 2/2 pass (rerun after this batch).

## 6. Read first next call

- research_program/ct_sccs_v1/CURRENT_STATE.json
- research_program/ct_sccs_v1/SESSION_HANDOFF.md
- research_program/ct_sccs_v1/EVIDENCE_LEDGER.csv
- research_program/ct_sccs_v1/WP_REGISTRY.yaml
