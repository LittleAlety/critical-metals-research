"""Numerical recovery from hashed ORCA outputs; all ensembles remain proxies."""
from pathlib import Path
import sys,json,csv,re,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
from ct_sccs.orca_audit import parse_orca,read_output
from ct_sccs.ensemble import HARTREE_TO_KJ
from ct_sccs.recovery import four_state,partition,missing_partition_interval,multispecies_response
OUT=ROOT/'outputs/ct_sccs_v1_1'
RAW=OUT/'raw_hpc'
STATES=['La_LI','La_LII','Lu_LI','Lu_LII']

def dump(name,v): (OUT/name).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def parse(name):
    p=RAW/(name+'.out'); text=read_output(p); r=parse_orca(text)
    r.update(path=p.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(text.encode('utf-8')).hexdigest())
    return r

def main():
    methods=[]
    for method in ['svp','svp_d3bj','tzvp','tzvp_d3bj','tzvpp','toluene','octanol','water']:
        rows={st:parse('sp_'+method+'_'+st) for st in STATES}
        assert all(r['normal_termination'] and r['scf_converged_last_marker'] for r in rows.values())
        dd=four_state({st:r['final_energy_Eh'] for st,r in rows.items()})*HARTREE_TO_KJ
        methods.append({'method':method,'ddE_kJ':dd,'raw_evidence':rows,'scope':'ML1 single geometry electronic energy, not extraction free energy'})
    dump('ENERGY_RECONCILIATION.json',methods)
    gas=[r['ddE_kJ'] for r in methods[:5]]
    dump('METHOD_SPREAD_RECOMPUTED.json',{'sign_convention':'A=Lu, B=La, I=LI, II=LII',
        'electronic_five_method_span_kJ':max(gas)-min(gas),'min':min(gas),'max':max(gas),
        'basis_only_span_kJ':max(gas[i] for i in (0,2,4))-min(gas[i] for i in (0,2,4)),
        'independent_method_qualification':'NOT_ESTABLISHED; span is sensitivity, not calibrated uncertainty'})
    thermal={st:parse('freq_'+st) for st in STATES}
    assert all(r['normal_termination'] and r['final_gibbs_Eh'] for r in thermal.values())
    dump('GAS_THERMOCHEMISTRY_RECONCILIATION.json',{'states':thermal,
        'ddG_kJ':four_state({st:float(r['final_gibbs_Eh']) for st,r in thermal.items()})*HARTREE_TO_KJ,
        'scope':'single-conformer ideal-gas harmonic Gibbs; not liquid extraction Gibbs'})
    energy={st:{} for st in STATES}; evidence={}
    for st in STATES:
        stem='La_LI_restart' if st=='La_LI' else st
        for seed,name in [(20261217,stem),(20261218,'seed_20261218_'+st),(20261219,'seed_20261219_'+st),
                          (20261220,'seed_20261220_La_LI' if st=='La_LI' else 'r3_'+st)]:
            r=parse(name)
            evidence[name]=r
            if r['normal_termination'] and r['geometry_converged'] and r['scf_converged_last_marker']:
                energy[st][seed]=r['final_energy_Eh']*HARTREE_TO_KJ
    complete=sorted(set.intersection(*(set(v) for v in energy.values())))
    paired={st:partition([energy[st][s] for s in complete])[0] for st in STATES}
    statewise={st:partition(list(energy[st].values()))[0] for st in STATES}
    seeddd={s:four_state({st:energy[st][s] for st in STATES}) for s in complete}
    full=four_state(statewise)
    leave=[]
    for st,rows in energy.items():
        if len(rows)<2: continue
        for seed in rows:
            alt=dict(statewise); alt[st]=partition([e for s,e in rows.items() if s!=seed])[0]
            leave.append({'state':st,'removed_seed':seed,'ddE_proxy_kJ':four_state(alt),'change_kJ':four_state(alt)-full})
    dump('ML1_ENSEMBLE_RECOVERY.json',{'sign_convention':'A=Lu, B=La',
        'energy_kJ':energy,'complete_seeds':complete,'single_seed_ddE_kJ':seeddd,
        'paired_ddE_proxy_kJ':four_state(paired),'statewise_ddE_proxy_kJ':full,
        'leave_one_state_candidate_out':leave,'raw_evidence':evidence,
        'status':'NOT_CONVERGED_NOT_PREDICTIVE',
        'limitations':['electronic energy only','no independently measured basin weights',
                      'symmetry duplicate basins not resolved','no thermal/solvation corrections',
                      'old outputs may contain overwritten restart lineage; provenance is current recovered file hash']})
    electronic=[]
    for name in ['r3_La_LII','r3_Lu_LI','r3_Lu_LII']:
        text=read_output(RAW/(name+'.out')); r=parse(name)
        core=re.findall(r'replacing (\d+) core electrons',text)
        metal='La' if 'La' in name else 'Lu'
        all_electrons=22*6+44+5*7+12*8+({'La':57,'Lu':71}[metal])
        electronic.append({'system':name,'metal':metal,'raw_version':re.findall(r'Program Version\s+(\S+)',text)[0],
             'all_electron_count_neutral':all_electrons,'ecp_core_electrons':int(core[-1]),
             'explicit_electrons_reported':int(r['n_electrons_reported']),
             'electron_count_matches':all_electrons-int(core[-1])==int(r['n_electrons_reported']),
             'multiplicity':int(r['multiplicity_reported']),'note':'electron bookkeeping passes; does not validate accuracy or SCF stability'})
    dump('LANTHANIDE_ELECTRONIC_STATE_AUDIT.json',electronic)
    # Published algebraic identities are explicitly labelled as such, not claimed novel.
    checks=[]
    for x in [-5.,0.,5.]:
        l,slope,curv=multispecies_response([0.,0.],[2,3],x)
        h=1e-4
        lp=multispecies_response([0.,0.],[2,3],x+h)[0]
        lm=multispecies_response([0.,0.],[2,3],x-h)[0]
        checks.append({'ln_activity':x,'slope':slope,'variance':curv,
                       'finite_difference_slope_error':abs(slope-(lp-lm)/(2*h)),
                       'slope_within_stoichiometry_hull':2<=slope<=3})
    dump('RESPONSE_BOUND_VALIDATION.json',checks)
    dump('MISSING_BASIN_CERTIFICATION.json',{'known_ddE_proxy':full,
        'conditional_example_ratio_bounds_all_1':missing_partition_interval(full,dict.fromkeys(STATES,1.)),
        'physical_ratio_bounds_available':False,'direction_certified':False,
        'warning':'ratio bound of one is a mathematical example, not supported for these structures'})
    print(json.dumps({'methods':[(r['method'],r['ddE_kJ']) for r in methods],
                      'complete_seeds':complete,'single_seed_ddE_kJ':seeddd,'statewise_proxy_kJ':full,
                      'max_leave_one_candidate_change_kJ':max(abs(r['change_kJ']) for r in leave),
                      'electronic_bookkeeping':electronic},indent=2))

if __name__=='__main__': main()
