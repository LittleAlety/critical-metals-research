# CT-SCCS v1 — SESSION HANDOFF

Last updated: 2026-12-19 17:15 +08:00

## 1. Branch and commits

- Local repo: `F:/偷偷做点东西/Critical-Metals-Research-v0.2`
- Branch: `research/u387-nonlinear-thermodynamic-response`
- Local branch currently contains `37ab0bb` (seed19 La_LI recovery result and
  handoff update). The remote tracking ref was last verified at `fce80fc`; newer
  local commits are not yet confirmed remote because GitHub HTTPS resets continue.
- `origin/research/u387-nonlinear-thermodynamic-response` at `2ed24ea` is a
  different lineage; do NOT force-push over it.
- `origin/research/u388-independent-parameters` at `052ccca`.

## 2. Work packages state (regenerated 2026-12-19)

- CURRENT_STATE was regenerated from WP_REGISTRY. The earlier manually written
  count was stale; use CURRENT_STATE.json as authoritative.
- WP030: WAITING_HPC after batch 5194946 hit 24-hour time limit.
- WP031/WP034/WP035: NEEDS_REVIEW / INCONCLUSIVE partial analysis only; do not
  treat raw proposals as optimized basins or partial seed coverage as converged.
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

- WP030 job 5194946 `u405_mseed` **CANCELLED_TIME_LIMIT** at 24h on
  2026-12-19 10:04. Five states converged (seed18 four states and seed19
  La_LII); seed19 La_LI/Lu_LI did not converge, and the remaining five were not
  started in that batch.
- Recovery job 5217027 is **RUNNING** on node n0348 (submitted 2026-12-19
  17:11; started 17:44; elapsed ~8.6h at 2026-12-20 02:19). Converged so far
  (7 states): seed18 La_LI/La_LII/Lu_LI/Lu_LII; seed19 La_LI (HURRAY=1,
  E=-2069.045085836080 Eh), seed19 La_LII (HURRAY=1, E=-2069.052153972644 Eh),
  seed19 Lu_LI (HURRAY=1, E=-3273.971354272864 Eh). Seed19 Lu_LII is optimizing
  (cycle 104 at 02:19, RMS gradient ~8.4e-4, no HURRAY yet); seed20 four states
  not started. Do not duplicate job 5217027.
- Energies (Eh): seed18 La_LI -2069.051167782639, La_LII -2069.051620422219,
  Lu_LI -3273.977680560220, Lu_LII -3273.976379665778; seed19 La_LII
  -2069.052153972644. Unconverged final energies are excluded from ensembles.
- WP034 `MULTI_SEED_PRELIMINARY` uses only complete four-state seeds
  [20261217, 20261218]; seed19 (3/4 states converged) is excluded until Lu_LII
  converges. Electronic-energy ensemble proxy ddE=-2.0567 kJ/mol (F=2.293); this
  is NOT Gibbs free energy and NOT a predictive result.
- WP035 (fixed to filter complete seeds only; partial seed19 excluded):
  leave-one-out deltas La_LI 3.54, La_LII 13.64, Lu_LI 3.89, Lu_LII 16.08 kJ/mol
  -> NOT_CONVERGED.
- WP031 clusters optimized geometries only: 11 optimized geometry files across
  4 states (La_LI 3 clusters, La_LII 3, Lu_LI 3, Lu_LII 2); status
  PARTIAL_OPTIMIZED (11 of 16 expected). Raw proposal XYZs are excluded.
- Preliminary seed17/seed18 complete-set double difference: seed18 alone
  -4.6039 kJ/mol (F=6.406); two-seed Boltzmann cross ratio from energies
  -2.0567 kJ/mol (F=2.293), with WP035 leave-one-out sensitivity 3.54-16.08
  kJ/mol -> explicitly NOT_CONVERGED / INCONCLUSIVE.
- PowerShell 7 is available at `C:/Users/Little Alety/.local/pwsh7/pwsh.exe`.
  Recovery job 5217027 is running; keep checking queue/output until it ends.
  Batch: `calculations/ct_sccs_v1/WP030/u405_mseed_r2.sbatch`.
- Other completed jobs: 5172808 four-state SP; 5173006 opt_La_LI max cycles;
  5182892 La_LI restart converged; 5185227/5186171 frequencies;
  5190319 basis sensitivity; 5191579/5191886 CPCM solvent jobs.
- Bridge path: `E:/软件/超算连接/hpc/hpc.ps1`; once pwsh is available, upload
  `calculations/ct_sccs_v1/WP030/` recovery files and submit
  `u405_mseed_r2.sbatch`.
- No active queue known; last usable query was before the PowerShell 7 lookup.

## 5. Blockers / next

- Remaining READY: none. Open items:
  - WP030 multi-seed: five converged geometries archived; seven states need
    restart/initial optimization. Recovery input builder is
    `scripts/ct_sccs_v1/wp030_prepare_resume.py`; output sbatch is
    `calculations/ct_sccs_v1/WP030/u405_mseed_r2.sbatch`.
  - WP031 cluster only optimized geometries; the earlier proposal clustering
    result was corrected. Current WP031 is INCONCLUSIVE with five optimized
    geometries and four distinct seeds (not a complete four-state seed set).
  - WP034/WP035 partial 2-seed ensemble is NOT_CONVERGED. Current energies are
    electronic energies, not thermal Gibbs; use only as preliminary sensitivity.
  - WP039 explicit microsolvation (heavy HPC; plan written).
  - WP057-WP062 independent prediction: PROSPECTIVE_BLOCKED (no unseen target).
  - WP036 NEEDS_REVIEW pending complete ensemble / solution contributions.
- HPC recovery is active in job 5217027; continue checking status and archive
  only states with HURRAY=1. Remaining seed19/20 work may still hit time limit.
- GitHub pushes have succeeded intermittently; verify `git ls-remote` after each
  push before claiming the remote is current.

## 5b. WP030 continuation audit (2026-12-19 21:45 +08)

- Job 5194946 was CANCELLED_TIME_LIMIT after 24h. Recovery job 5217027 has now
  been submitted and is RUNNING on node n0348.
- Seed19 La_LI converged in recovery (HURRAY=1, E=-2069.045085836080 Eh) and its
  optimized XYZ is archived locally. Seed19 Lu_LI was at cycle 128 without
  HURRAY at 21:43; do not include it until convergence is confirmed.
- Seed18 four-state electronic double difference: -4.60390294 kJ/mol (formal
  F=6.4057). This is electronic energy only, not Gibbs and not a converged
  conformer ensemble.
- WP034 `MULTI_SEED_PRELIMINARY` uses only complete seeds 20261217/20261218;
  electronic cross-ratio -2.0567 kJ/mol is a sensitivity proxy only. WP035
  leave-one-out deltas 3.53-16.08 kJ/mol -> `NOT_CONVERGED`.
- WP031 clusters optimized XYZ files only: 9 observed optimized files out of 16
  expected; `PARTIAL_OPTIMIZED`. Raw proposal geometries are excluded.
- Recovery sbatch: `calculations/ct_sccs_v1/WP030/u405_mseed_r2.sbatch`.
- Python 3.10 tests: CT-SCCS 16/16 and u388 2/2 pass.
- HPC bridge works via `C:/Users/Little Alety/.local/pwsh7/pwsh.exe`.

## 6. Read first next call

- research_program/ct_sccs_v1/CURRENT_STATE.json
- research_program/ct_sccs_v1/SESSION_HANDOFF.md
- research_program/ct_sccs_v1/EVIDENCE_LEDGER.csv
- research_program/ct_sccs_v1/WP_REGISTRY.yaml
