#!/usr/bin/env python
from __future__ import annotations
import json, os
REPO=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))

def replace_once(path, old, new):
    s=open(path,encoding='utf-8').read()
    if old in s:
        s=s.replace(old,new,1)
    elif new not in s:
        s=s.rstrip('\n')+'\n'+new+'\n'
    open(path,'w',encoding='utf-8',newline='').write(s)

def main():
    budget=os.path.join(REPO,'research_program','ct_sccs_v1','COMPUTE_BUDGET.yaml')
    replace_once(budget,
      '| 2026-12-19 | u405_mseed_r2 recovery | NOT_SUBMITTED | BLOCKED | Inputs prepared; bridge cannot run without PowerShell 7 in current session |',
      '| 2026-12-19 | u405_mseed_r2 recovery | 5217027 | SUBMITTED_PENDING | 7 remaining/interrupted WP030 optimizations; currently QOSMaxCpuPerUserLimit |')
    handoff=os.path.join(REPO,'research_program','ct_sccs_v1','SESSION_HANDOFF.md')
    s=open(handoff,encoding='utf-8').read()
    s=s.replace('Last updated: 2026-12-19 16:40 +08:00','Last updated: 2026-12-19 17:15 +08:00')
    old='''- Local and remote `research/ct-sccs-v1-longrun` both point to `c2e756d`,
  verified with `git ls-remote`. The partial WP030 archive, corrected ensemble
  semantics, current state, and handoff are present on the remote branch.'''
    s=s.replace(old,'''- Local and remote `research/ct-sccs-v1-longrun` both point to `fce80fc`,
  verified with `git ls-remote`. The partial WP030 archive, corrected ensemble
  semantics, current state, and handoff are present on the remote branch.''')
    s=s.replace('''- Recovery attempt for seven remaining/interrupted jobs was prepared locally,
  but not submitted: current session cannot find PowerShell 7 (`pwsh.exe`), and
  the HPC bridge refuses to run under Windows PowerShell 5.1. Do not claim
  these jobs are queued. The attempt failed at the bridge launcher before any
  new submission; next session must restore/locate pwsh, verify queue and remote
  inputs, then submit `calculations/ct_sccs_v1/WP030/u405_mseed_r2.sbatch`.''','''- PowerShell 7 was found at `C:/Users/Little Alety/.local/pwsh7/pwsh.exe`.
  Recovery job **5217027** was submitted using `hpc.ps1`; it is currently
  PENDING with `QOSMaxCpuPerUserLimit`. Do not duplicate this submission.
  The batch script is `calculations/ct_sccs_v1/WP030/u405_mseed_r2.sbatch`.''')
    open(handoff,'w',encoding='utf-8',newline='').write(s)
    log=os.path.join(REPO,'research_program','ct_sccs_v1','DECISION_LOG.jsonl')
    rec={'ts':'2026-12-19T17:15:00+08:00','decision':'WP030_recovery_submitted','detail':'Found PowerShell 7 at .local/pwsh7 and submitted recovery batch 5217027; Slurm reports PENDING/QOSMaxCpuPerUserLimit.','actor':'aiclub/gpt-6-luna'}
    with open(log,'a',encoding='utf-8') as f:f.write(json.dumps(rec,ensure_ascii=False)+'\n')
    print('recorded recovery submission')
if __name__=='__main__':main()
