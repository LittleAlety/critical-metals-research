#!/usr/bin/env python
"""Append current-session WP030 recovery note to SESSION_HANDOFF."""
from __future__ import annotations
import os
REPO=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
p=os.path.join(REPO,'research_program','ct_sccs_v1','SESSION_HANDOFF.md')
s=open(p,encoding='utf-8').read()
marker='## 6. Read first next call'
block='''## 5b. WP030 continuation audit (2026-12-19 15:25 +08)

- Reconfirmed job 5194946 was CANCELLED_TIME_LIMIT after 24h; no active HPC
  queue could be queried because the bridge launcher now reports `pwsh.exe`
  missing. The earlier recovery attempt did not submit a job.
- Verified converged structures downloaded locally: seed18 four states and
  seed19 La_LII. Seed19 La_LI and Lu_LI lack HURRAY; other five states were not
  started. They remain excluded from cross-state energy ensembles.
- Seed18 four-state electronic double difference: -4.60390294 kJ/mol (formal
  F=6.4057). This is electronic energy only, not Gibbs and not a converged
  conformer ensemble.
- WP034 output is now explicitly labeled `MULTI_SEED_PRELIMINARY` and uses only
  the complete seeds 20261217 and 20261218; its -2.0567 kJ/mol electronic
  cross-ratio is a sensitivity proxy only. WP035 leave-one-out deltas are
  3.54-16.08 kJ/mol and status `NOT_CONVERGED`.
- WP031 now clusters optimized XYZ files only: 9 optimized structures across
  states; status `PARTIAL_OPTIMIZED`, not a complete ensemble. Proposal XYZs
  are not included in that clustering result.
- Recovery files: `scripts/ct_sccs_v1/wp030_prepare_resume.py` and
  `calculations/ct_sccs_v1/WP030/u405_mseed_r2.sbatch`; the sbatch contains
  restart work for seed19 La_LI/Lu_LI and fresh optimizations for seed19 Lu_LII
  plus seed20 four states. It is prepared locally but NOT submitted.
- Python 3.10 + pytest regression: 16 CT-SCCS invariants passed; u388 tests 2/2.
- `MASTER_PROMPT_DEEPSEEK_FLASH.md` now exists. HPC resubmission is blocked only
  because PowerShell 7 is absent from the current runtime; do not state that
  recovery jobs are queued.

'''
if '## 5b. WP030 continuation audit' not in s:
    s=s.replace(marker,block+marker)
open(p,'w',encoding='utf-8',newline='').write(s)
print('handoff updated')
