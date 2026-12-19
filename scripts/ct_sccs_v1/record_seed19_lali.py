#!/usr/bin/env python
"""Record verified seed19 La_LI convergence and current ensemble exclusion."""
from __future__ import annotations
import json, os
REPO=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))

def main():
    p=os.path.join(REPO,'research_program','ct_sccs_v1','EVIDENCE_LEDGER.csv')
    s=open(p,encoding='utf-8').read()
    row='E022,Seed19 La_LI optimization converged at -2069.045085836080 Eh in recovery job 5217027,WP030,HPC ORCA PBE/def2-SVP Opt,HURRAY=1 but seed19 Lu_LI not yet converged so seed19 excluded from complete four-state ensemble,COMPUTED_PARTIAL,one state only,not ensemble-complete,outputs/ct_sccs_v1/WP030/RESULTS.json,2026-12-19'
    if 'E022,' not in s:
        with open(p,'a',encoding='utf-8',newline='') as f:f.write(row+'\n')
    p=os.path.join(REPO,'research_program','ct_sccs_v1','COMPUTE_BUDGET.yaml')
    s=open(p,encoding='utf-8').read()
    line='| 2026-12-19 | u405_mseed_r2 | 5217027 | RUNNING/PENDING resources | seed19 La_LI converged (-2069.045085836080 Eh); seed19 Lu_LI cycle 123 at last check |'
    if '5217027 | RUNNING/PENDING resources' not in s:
        with open(p,'a',encoding='utf-8',newline='') as f:f.write(line+'\n')
    print('recorded seed19 La_LI')
if __name__=='__main__':main()
