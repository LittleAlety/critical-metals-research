#!/usr/bin/env python
"""Record seed20 La_LI convergence (HURRAY=1, ORCA NORMALLY, 2026-12-20)."""
from __future__ import annotations
import json, os

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
E_LA_LI_20 = -2069.045706788156


def main():
    p = os.path.join(REPO, 'outputs/ct_sccs_v1/WP030/RESULTS.json')
    d = json.load(open(p, encoding='utf-8'))
    d.setdefault('verified_energy_hartree', {})['seed_20261220_La_LI'] = E_LA_LI_20
    d.setdefault('verified_convergence_flags', {})['seed_20261220_La_LI'] = True
    hb = d['hpc_batch']
    hb['converged_states'] = sorted(set(hb.get('converged_states', [])) | {'seed_20261220_La_LI'})
    hb['in_progress_states'] = ['seed_20261220_La_LII']
    hb['not_started_states'] = ['seed_20261220_Lu_LI', 'seed_20261220_Lu_LII']
    d['metrics']['converged_states'] = len(hb['converged_states'])
    d['metrics']['in_progress_states'] = 1
    d['metrics']['not_started_states'] = 2
    d['seed20_status'] = 'La_LI converged; La_LII optimizing (cycle 67 at 10:00); Lu_LI, Lu_LII not started'
    json.dump(d, open(p, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)

    p = os.path.join(REPO, 'outputs/ct_sccs_v1/WP034/seed_energies.json')
    e = json.load(open(p, encoding='utf-8'))
    e['energies'].setdefault('La_LI', {})['20261220'] = E_LA_LI_20
    e.setdefault('meta', {})['20261220'] = {
        'La_LI': {'converged': True},
        'La_LII': {'status': 'in progress cycle 67 at 10:00'},
        'Lu_LI': {'status': 'not_started'},
        'Lu_LII': {'status': 'not_started'},
    }
    e['interpretation'] = ('Complete four-state seeds 20261217/20261218/20261219 enter '
        'the cross-state electronic-energy proxy. seed20 is partial (La_LI converged) and '
        'is excluded from cross-state ensembles until all four states converge. '
        'Energies are PBE/def2-SVP electronic single points; no thermal/solvation corrections.')
    json.dump(e, open(p, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
    print('recorded seed20 La_LI convergence')


if __name__ == '__main__':
    main()
