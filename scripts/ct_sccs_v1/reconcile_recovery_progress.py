#!/usr/bin/env python
"""Reconcile WP030 recovery progress (2026-12-20).

State:
- converged: seed18 four states; seed19 La_LI, La_LII, Lu_LI (7 total)
- in progress: seed19 Lu_LII (recovery job 5217027 RUNNING)
- not started: seed20 four states
Ensure seed19 La_LII converged energy is present in the WP034 energy table, but
do not include seed19 in any cross-state ensemble until Lu_LII converges.
"""
from __future__ import annotations
import json, os

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

SEED19_LA_LII = -2069.052153972644  # verified HURRAY=1, final energy on HPC


def read(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def write(p, d):
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(d, f, indent=2, ensure_ascii=False)


def main():
    wp30 = os.path.join(REPO, 'outputs/ct_sccs_v1/WP030/RESULTS.json')
    d = read(wp30)
    d.setdefault('verified_energy_hartree', {})['seed_20261219_La_LII'] = SEED19_LA_LII
    d.setdefault('verified_convergence_flags', {})['seed_20261219_La_LII'] = True
    hb = d['hpc_batch']
    hb['converged_states'] = sorted(set(hb.get('converged_states', [])) | {
        'seed_20261218_La_LI', 'seed_20261218_La_LII', 'seed_20261218_Lu_LI',
        'seed_20261218_Lu_LII', 'seed_20261219_La_LI', 'seed_20261219_La_LII',
        'seed_20261219_Lu_LI'})
    hb['in_progress_states'] = ['seed_20261219_Lu_LII']
    hb['unconverged_states'] = []
    hb['not_started_states'] = ['seed_20261220_La_LI', 'seed_20261220_La_LII',
                                'seed_20261220_Lu_LI', 'seed_20261220_Lu_LII']
    hb['recovery_job'] = {'job_id': '5217027', 'name': 'u405_mseed_r2',
                          'state': 'RUNNING', 'node': 'n0348'}
    d['metrics']['converged_states'] = len(hb['converged_states'])
    d['metrics']['unconverged_states'] = 0
    d['metrics']['in_progress_states'] = 1
    d['metrics']['not_started_states'] = len(hb['not_started_states'])
    d['status'] = 'PARTIAL_RECOVERY_RUNNING'
    write(wp30, d)

    se = os.path.join(REPO, 'outputs/ct_sccs_v1/WP034/seed_energies.json')
    e = read(se)
    e['energies'].setdefault('La_LII', {})['20261219'] = SEED19_LA_LII
    meta = e.setdefault('meta', {})
    meta['20261219_La_LII'] = {'converged': True,
        'excluded_from_cross_state_ensemble': 'seed19 Lu_LII optimization still running (job 5217027)'}
    meta['20261219_La_LI'] = {'converged': True,
        'excluded_from_cross_state_ensemble': 'seed19 Lu_LII optimization still running (job 5217027)'}
    meta['20261219_Lu_LI'] = {'converged': True,
        'excluded_from_cross_state_ensemble': 'seed19 Lu_LII optimization still running (job 5217027)'}
    meta['seed_20261220'] = {'status': 'not_started; queued behind seed19 Lu_LII in job 5217027'}
    e['interpretation'] = ('Only complete four-state seeds (20261217, 20261218) enter the '
        'cross-state ensemble. Seed19 has 3/4 states converged; it enters only after '
        'Lu_LII convergence is verified. Energies are electronic single points; no '
        'thermal/solvation corrections.')
    write(se, e)
    print('reconciled: converged states =', len(hb['converged_states']),
          '; seed19 pending =', hb['in_progress_states'])


if __name__ == '__main__':
    main()
