#!/usr/bin/env python
"""Record seed19 Lu_LII convergence so seed19 is a complete four-state seed."""
from __future__ import annotations
import json, os

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
E_LU_LII_19 = -3273.978866889691  # verified HURRAY=1, ORCA NORMALLY, 2026-12-20


def read(p):
    return json.load(open(p, encoding='utf-8'))


def write(p, d):
    json.dump(d, open(p, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)


def main():
    p = os.path.join(REPO, 'outputs/ct_sccs_v1/WP030/RESULTS.json')
    d = read(p)
    d.setdefault('verified_energy_hartree', {})['seed_20261219_Lu_LII'] = E_LU_LII_19
    d.setdefault('verified_convergence_flags', {})['seed_20261219_Lu_LII'] = True
    hb = d['hpc_batch']
    hb['converged_states'] = sorted(set(hb.get('converged_states', [])) | {'seed_20261219_Lu_LII'})
    hb['in_progress_states'] = ['seed_20261220_La_LI']
    hb['unconverged_states'] = []
    hb['not_started_states'] = ['seed_20261220_La_LII', 'seed_20261220_Lu_LI', 'seed_20261220_Lu_LII']
    hb['recovery_job'] = {'job_id': '5217027', 'name': 'u405_mseed_r2', 'state': 'RUNNING', 'node': 'n0348'}
    d['metrics']['converged_states'] = len(hb['converged_states'])
    d['metrics']['unconverged_states'] = 0
    d['metrics']['in_progress_states'] = 1
    d['metrics']['not_started_states'] = len(hb['not_started_states'])
    d['seed19_status'] = 'COMPLETE_FOUR_STATE_SEED (La_LI, La_LII, Lu_LI, Lu_LII all HURRAY=1)'
    write(p, d)

    p = os.path.join(REPO, 'outputs/ct_sccs_v1/WP034/seed_energies.json')
    e = read(p)
    e['energies'].setdefault('Lu_LII', {})['20261219'] = E_LU_LII_19
    meta = e.setdefault('meta', {})
    meta['20261219'] = {'all_four': True, 'converged': True}
    for k in ['20261219_La_LII', '20261219_La_LI', '20261219_Lu_LI']:
        meta.pop(k, None)
    meta['20261219_Lu_LII'] = {'converged': True}
    meta['seed_20261220'] = {'status': 'La_LI in progress (cycle 82 at 06:56); La_LII, Lu_LI, Lu_LII not started'}
    e['interpretation'] = ('Complete four-state seeds 20261217, 20261218, 20261219 enter the cross-state '
        'electronic-energy proxy. Energies are PBE/def2-SVP electronic single points; no thermal/solvation corrections.')
    write(p, e)
    print('recorded seed19 Lu_LII; complete seeds should be 20261217/18/19')


if __name__ == '__main__':
    main()
