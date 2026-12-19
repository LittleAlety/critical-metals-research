#!/usr/bin/env python
from __future__ import annotations
import json,os
REPO=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
def main():
 p=os.path.join(REPO,'research_program','ct_sccs_v1','EVIDENCE_LEDGER.csv')
 row='E023,Seed19 Lu_LI optimization converged at -3273.971354272864 Eh in recovery job 5217027,WP030,HPC ORCA PBE/def2-SVP Opt,HURRAY=1; seed19 La_LII and Lu_LII still needed for complete seed19 four-state set,COMPUTED_PARTIAL,one state only,not yet ensemble-complete,outputs/ct_sccs_v1/WP030/RESULTS.json,2026-12-20'
 s=open(p,encoding='utf-8').read()
 if 'E023,' not in s:
  with open(p,'a',encoding='utf-8') as f:f.write(row+'\n')
 p=os.path.join(REPO,'research_program','ct_sccs_v1','COMPUTE_BUDGET.yaml')
 s=open(p,encoding='utf-8').read()
 old='seed19 Lu_LI at cycle 137, no HURRAY at 22:00'
 new='seed19 Lu_LI converged HURRAY=1 (-3273.971354272864 Eh); seed19 Lu_LII not yet converged'
 s=s.replace(old,new)
 with open(p,'w',encoding='utf-8',newline='') as f:f.write(s)
 print('recorded')
if __name__=='__main__':main()
