# CT-SCCS v1 — SESSION HANDOFF

Last updated: 2026-12-18 ~09:00 +08:00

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

## 2. Work packages state (latest CURRENT_STATE)

- EXECUTED_PASS: most WPs (about 76)
- WAITING_HPC: WP026 done actually (see below), WP030 (conformer plan),
  WP039 (explicit microsolvation plan)
- NEEDS_REVIEW: WP036 (preliminary retrospective benchmark — WP034 conformer
  ensemble not done)
- PROSPECTIVE_BLOCKED: WP057, WP058, WP059, WP060, WP061
- READY: 0 (all unblocked work done; remaining depend on HPC explicit solvent
  / conformer search / unseen target)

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

- All jobs completed; queue empty at last check:
  - 5172808 four-state SP; 5173006 opt_La_LI (max cycles); 5182892 La_LI restart (converged)
  - 5185227 La_LI freq; 5186171 La_LII/Lu_LI/Lu_LII freq (all 0 imaginary)
  - 5190319 20 basis/dispersion SP (WP026)
  - 5191579 solvent SP (water partial, toluene done, octanol keyword fail)
  - 5191886 solvent resubmit (octanol 4 + water La_LII) completed
- Bridge: `E:/软件/超算连接/hpc/hpc.ps1`
- Background: monitor job j-kna9fh (watch 5191886, job done — can kill);
  sleep job j-d0l3jr (3h, started ~05:31, fires ~08:31).

## 5. Blockers / next

- Remaining READY: none. Open items:
  - WP039 explicit microsolvation (needs heavy HPC; plan written)
  - WP030 multi-seed conformer search (plan written, WAITING_HPC)
  - WP060-062 independent prediction: PROSPECTIVE_BLOCKED (no unseen target)
  - WP036 NEEDS_REVIEW (conformer ensemble WP034 not done)
- GitHub push intermittently fails; retry.

## 6. Read first next call

- research_program/ct_sccs_v1/CURRENT_STATE.json
- research_program/ct_sccs_v1/SESSION_HANDOFF.md
- research_program/ct_sccs_v1/EVIDENCE_LEDGER.csv
- research_program/ct_sccs_v1/WP_REGISTRY.yaml
