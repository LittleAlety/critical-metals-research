# CT-SCCS v1 — SESSION HANDOFF

Last updated: 2026-12-20 13:05 +08:00

## 1. Branch and commits

- Local repo: `F:/偷偷做点东西/Critical-Metals-Research-v0.2`
- Branch: `research/u387-nonlinear-thermodynamic-response`
- Local and remote `research/ct-sccs-v1-longrun` were verified at `87c1de5`
  (seed20 La_LI archived, QC to 13 geometries, E029, handoff). Current status
  update is pushed after commit; verify with `git ls-remote`.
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
  2026-12-19 17:44; elapsed ~19.3h at 2026-12-20 13:02; walltime deadline
  2026-12-20 17:44). Do not duplicate it. Each r2 input has %geom MaxIter 200.
- Converged in recovery: seed19 La_LI / Lu_LI / Lu_LII, and **seed20 La_LI**
  (HURRAY=1, ORCA TERMINATED NORMALLY, E=-2069.045706788156 Eh). With seed19
  La_LII (-2069.052153972644 Eh), **seed19 is a complete four-state seed**;
  seed20 is partial (1/4).
- Now running: seed20 La_LII (cycle 180 at 13:02; RMS gradient 6.4e-5 YES
  but MAX gradient 8.7e-4 NO, RMS step 0.0107 NO, no HURRAY; may hit MaxIter
  200 unconverged). Not started: seed20 Lu_LI, Lu_LII — likely truncated at
  the 24h walltime; prepare an r3 continuation batch for them (and La_LII if
  it ends unconverged) after job 5217027 ends.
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
  - WP030 multi-seed: seed20 La_LI is archived; La_LII is optimizing (cycle 67 at
    10:00); Lu_LI and Lu_LII are queued in job 5217027. For each state archive
    only after HURRAY=1 and ORCA NORMALLY; then update WP030
    `verified_energy_hartree`, `seed_energies.json`, and rerun WP031/034/035.
  - WP034/WP035 partial electronic ensemble is NOT_CONVERGED; no thermal or
    solvation contributions; sign unstable across seeds.
  - WP039 explicit microsolvation WAITING_HPC (plan only).
  - WP057-WP062 PROSPECTIVE_BLOCKED (no unseen independent target).
  - WP036 NEEDS_REVIEW pending complete ensemble / solution contributions.
- Check job 5217027 periodically with pwsh7; when it ends (walltime 17:44 or
  earlier), collect each state only if HURRAY=1 + ORCA NORMALLY, then create an
  r3 batch (new input names, restart from last HXYZ for unconverged La_LII/Lu_LI,
  original input for unstarted Lu_LII) and submit a new job. Do not duplicate
  running job 5217027.

## 5b. WP030 recovery audit (updated 2026-12-20 10:01 +08)

- job 5194946 ended with 24h time limit; recovery 5217027 is RUNNING (~16.3h).
- seed19 Lu_LII converged after 5h29m; seed19 is a complete four-state seed.
- seed20 La_LI converged (HURRAY=1, E=-2069.045706788156 Eh, NORMALLY); seed20
  La_LII is optimizing at cycle 67; Lu_LI/Lu_LII not started.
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
