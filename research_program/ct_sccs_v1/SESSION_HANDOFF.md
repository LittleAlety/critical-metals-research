# CT-SCCS v1 — SESSION HANDOFF

Last updated: 2026-12-19 15:25 +08:00

## 1. Branch and commits

- Local repo: `F:/偷偷做点东西/Critical-Metals-Research-v0.2`
- Branch: `research/u387-nonlinear-thermodynamic-response`
- **Pushed to `research/ct-sccs-v1-longrun`** (verified remote-tracking).
  Latest pushed commit: `47ac884`. There are a few local commits after that
  (WP038 complete / WP039 plan) that failed to push due to GitHub connection
  reset — retry push when network recovers.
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
  2026-12-19 10:04. Six shell commands were attempted. Five geometries converged:
  seed18 four states and seed19 La_LII. Seed19 La_LI and Lu_LI did not HURRAY;
  seed19 Lu_LII and seed20 four states were not started.
- Energies (Eh): seed18 La_LI -2069.051167782639, La_LII -2069.051620422219,
  Lu_LI -3273.977680560220, Lu_LII -3273.976379665778; seed19 La_LII
  -2069.052153972644. Seed19 unconverged final energies are excluded from ensembles.
- Existing seed17 plus complete seed18 electronic-energy ensemble proxy gives
  ddE=-2.0567 kJ/mol (F=2.293), explicitly NOT Gibbs / NOT predictive.
  WP035 leave-one-out changes 3.54-16.08 kJ/mol -> NOT_CONVERGED.
- WP031 now clusters optimized geometries only: 9 optimized geometry files
  across 4 states, five in one complete new seed + four baseline seed17; status
  PARTIAL_OPTIMIZED; raw proposals are excluded.
- Preliminary seed17/seed18 complete-set double difference: seed18 alone
  -4.6039 kJ/mol (F=6.406); two-seed Boltzmann cross ratio from energies
  -2.0567 kJ/mol (F=2.293), with WP035 leave-one-out sensitivity 3.54-16.08
  kJ/mol -> explicitly NOT_CONVERGED / INCONCLUSIVE.
- Recovery attempt for seven remaining/interrupted jobs was prepared locally,
  but not submitted: current session cannot find PowerShell 7 (`pwsh.exe`), and
  the HPC bridge refuses to run under Windows PowerShell 5.1. Do not claim
  these jobs are queued. The attempt failed at the bridge launcher before any
  new submission; next session must restore/locate pwsh, verify queue and remote
  inputs, then submit `calculations/ct_sccs_v1/WP030/u405_mseed_r2.sbatch`.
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
- HPC recovery is blocked until a PowerShell 7 executable is restored in this
  session; the bridge will not run under Windows PowerShell 5.1.
- GitHub push intermittently fails; latest local commits should be pushed when
  network permits.

## 6. Read first next call

- research_program/ct_sccs_v1/CURRENT_STATE.json
- research_program/ct_sccs_v1/SESSION_HANDOFF.md
- research_program/ct_sccs_v1/EVIDENCE_LEDGER.csv
- research_program/ct_sccs_v1/WP_REGISTRY.yaml
