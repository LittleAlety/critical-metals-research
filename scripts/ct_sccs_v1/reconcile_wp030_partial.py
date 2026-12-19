#!/usr/bin/env python
"""Reconcile verified partial WP030 energies, evidence, budget and JSON validity."""
from __future__ import annotations
import json, os
REPO=os.path.abspath(os.path.join(os.path.dirname(__file__), '..','..'))

def readj(rel):
    p=os.path.join(REPO,rel)
    with open(p,encoding='utf-8') as f:return json.load(f)
def writej(rel,d):
    p=os.path.join(REPO,rel)
    with open(p,'w',encoding='utf-8') as f:json.dump(d,f,indent=2,ensure_ascii=False)

def main():
    rel='outputs/ct_sccs_v1/WP030/RESULTS.json'; d=readj(rel)
    d['verified_energy_hartree']={
      'seed_20261218_La_LI':-2069.051167782639,
      'seed_20261218_La_LII':-2069.051620422219,
      'seed_20261218_Lu_LI':-3273.977680560220,
      'seed_20261218_Lu_LII':-3273.976379665778,
      'seed_20261219_La_LII':-2069.052153972644,
      'seed_20261219_La_LI_unconverged':-2069.045085540703,
      'seed_20261219_Lu_LI_unconverged':-3273.966918410623,
    }
    d['verified_convergence_flags']={'seed_20261218_all_four':True,'seed_20261219_La_LII':True,'seed_20261219_La_LI':False,'seed_20261219_Lu_LI':False}
    d['seed18_ddE_electronic_kJ']=-4.603902942839844
    d['seed18_F_formal']=6.405733985652952
    d['seed18_note']='Electronic energies from one complete optimized seed only; not Gibbs or a converged ensemble.'
    writej(rel,d)
    rel='outputs/ct_sccs_v1/WP034/seed_energies.json'; e=readj(rel)
    e['interpretation']='Only complete seeds 20261217 and 20261218 enter cross-state ensemble. Energies are electronic single-point values; no thermal/solvation corrections. Seed19 partial/unconverged entries excluded.'
    writej(rel,e)
    p=os.path.join(REPO,'research_program','ct_sccs_v1','EVIDENCE_LEDGER.csv')
    with open(p,encoding='utf-8') as f:s=f.read()
    rows=[
      'E019,WP030 seed18 four-state optimized electronic energies give ddE=-4.604 kJ/mol (F formal 6.406),WP030/HPC job 5194946,ORCA Opt PBE/def2-SVP,all four seed18 states HURRAY=1; electronic energy cross-ratio only,COMPUTED_PARTIAL,one complete alternative seed,not Gibbs and not a converged ensemble,outputs/ct_sccs_v1/WP030/RESULTS.json,2026-12-19',
      'E020,WP030 seed19 La_LII converged but seed19 La_LI and Lu_LI did not; remaining seed19 Lu_LII and seed20 were not started,HPC job 5194946,Slurm log and ORCA outputs,24h time limit cancellation; incomplete matched seed coverage,COMPUTED_PARTIAL,WP030 tested seeds,partial seed states excluded from ensemble,outputs/ct_sccs_v1/WP030/RESULTS.json,2026-12-19'
    ]
    for line in rows:
        eid=line.split(',',1)[0]
        if eid+',' not in s:s=s.rstrip('\n')+'\n'+line+'\n'
    with open(p,'w',encoding='utf-8',newline='') as f:f.write(s)
    p=os.path.join(REPO,'research_program','ct_sccs_v1','COMPUTE_BUDGET.yaml')
    with open(p,encoding='utf-8') as f:s=f.read()
    s=s.replace('| 2026-12-18 | u405_mseed (12 opt) | 5194946 | SUBMITTED RUNNING | 3 new ETKDG seeds x 4 states PBE/def2-SVP Opt |',
      '| 2026-12-18/19 | u405_mseed (12 opt) | 5194946 | CANCELLED_TIME_LIMIT | 5 converged, 2 unconverged, 5 not started after 24h |\n| 2026-12-19 | u405_mseed_r2 recovery | NOT_SUBMITTED | BLOCKED | Inputs prepared; bridge cannot run without PowerShell 7 in current session |')
    with open(p,'w',encoding='utf-8',newline='') as f:f.write(s)
    n=0
    for root,_,files in os.walk(os.path.join(REPO,'outputs','ct_sccs_v1')):
        for fn in files:
            if fn.endswith('.json'):
                with open(os.path.join(root,fn),encoding='utf-8') as f:json.load(f)
                n+=1
    p=os.path.join(REPO,'research_program','ct_sccs_v1','DECISION_LOG.jsonl')
    with open(p,encoding='utf-8') as f:lines=f.readlines()
    for i,line in enumerate(lines,1):json.loads(line)
    print('updated; validated',n,'JSON files and',len(lines),'JSONL records')
if __name__=='__main__':main()
