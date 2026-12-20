#!/usr/bin/env python
"""Record seed20 La_LII max-iteration non-convergence and prepare r3 restart inputs.

La_LII ended ORCA NORMALLY but WITHOUT HURRAY ("reached the maximum number of
iterations"); it must not be counted as converged. Its final geometry is very
close (RMS/MAX gradient YES; RMS step 0.0055 NO) and is used to restart in r3.
Lu_LII initial geometry is prepared for r3; Lu_LI will be added after job
5217027 ends (latest geometry fetched from HPC).
"""
from __future__ import annotations
import json, os, shutil, csv

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(REPO, 'outputs/ct_sccs_v1/WP030')
STRUCT = os.path.join(REPO, 'structures/ct_sccs_v1/WP030')
CALC = os.path.join(REPO, 'calculations/ct_sccs_v1/WP030')
E_LA_LII_FINAL = -2069.051123185181  # unconverged final (max iterations)

INP = ('! PBE def2-SVP def2/J RIJCOSX TightSCF Opt\n'
       '%pal nprocs 8 end\n%maxcore 1800\n%geom\n MaxIter 300\nend\n'
       '* xyzfile 0 1 {name}.xyz\n')


def main():
    # --- WP030 results
    p = os.path.join(OUT, 'RESULTS.json')
    d = json.load(open(p, encoding='utf-8'))
    d.setdefault('unconverged_final_energy_hartree', {})['seed_20261220_La_LII'] = E_LA_LII_FINAL
    d.setdefault('verified_convergence_flags', {})['seed_20261220_La_LII'] = False
    hb = d['hpc_batch']
    hb['converged_states'] = [s for s in hb.get('converged_states', []) if s != 'seed_20261220_La_LII']
    hb['unconverged_states'] = ['seed_20261220_La_LII']
    hb['in_progress_states'] = ['seed_20261220_Lu_LI']
    hb['not_started_states'] = ['seed_20261220_Lu_LII']
    d['metrics']['converged_states'] = len(hb['converged_states'])
    d['metrics']['unconverged_states'] = 1
    d['metrics']['in_progress_states'] = 1
    d['metrics']['not_started_states'] = 1
    d.setdefault('notes', {})['seed_20261220_La_LII'] = (
        'ORCA TERMINATED NORMALLY but HURRAY=0: reached maximum optimization cycles '
        '(252, 6h55m). Final gradients YES (RMS 3.45e-5, MAX 2.50e-4) but RMS step '
        '0.0055 NO and energy change -6.49e-6 NO. Not converged; restart from final '
        'geometry in r3.')
    json.dump(d, open(p, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)

    # --- r3 inputs: La_LII restart + Lu_LII from initial geometry
    r3 = {}
    la_src = os.path.join(STRUCT, 'seed_20261220_La_LII_unconverged.xyz')
    r3['r3_La_LII'] = la_src
    luii_src = os.path.join(STRUCT, 'seed_20261220', 'Lu_LII.xyz')
    r3['r3_Lu_LII'] = luii_src
    lu_li_unconv = os.path.join(STRUCT, 'seed_20261220_Lu_LI_unconverged.xyz')
    if os.path.exists(lu_li_unconv):
        r3['r3_Lu_LI'] = lu_li_unconv
    order = ['r3_La_LII', 'r3_Lu_LI', 'r3_Lu_LII']
    written = []
    for name in order:
        if name not in r3:
            continue
        shutil.copyfile(r3[name], os.path.join(CALC, name + '.xyz'))
        with open(os.path.join(CALC, name + '.inp'), 'w', encoding='utf-8') as f:
            f.write(INP.format(name=name))
        written.append(name)
    lines = ['#!/bin/bash', '#SBATCH --partition=hpxg',
             '#SBATCH --job-name=u405_mseed_r3', '#SBATCH --nodes=1',
             '#SBATCH --ntasks-per-node=8', '#SBATCH --time=24:00:00',
             '#SBATCH --output=%x-%j.out', 'module load openmpi/5.0',
             'source $HOME/project/soft/orca/env.sh',
             'cd "$HOME/project/u405_v9" || exit 1']
    for name in written:
        lines.append(
            f'"$ORCA_DIR/orca" /home/pengqihang/project/u405_v9/{name}.inp '
            f'> {name}.out 2>&1')
        lines.append(f'echo "{name} exit: $?"')
    with open(os.path.join(CALC, 'u405_mseed_r3.sbatch'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')

    # --- evidence ledger
    p = os.path.join(REPO, 'research_program/ct_sccs_v1/EVIDENCE_LEDGER.csv')
    rows = list(csv.reader(open(p, encoding='utf-8')))
    ids = {r[0] for r in rows[1:]}
    if 'E030' not in ids:
        rows.append([
            'E030', 'Seed20 La_LII ended ORCA NORMALLY but HURRAY=0 after reaching max optimization cycles; NOT converged; final gradients YES but RMS step 0.0055 NO; final E=-2069.051123185181 Eh; restart from final geometry planned (r3)',
            'WP030/HPC job 5217027', 'ORCA PBE/def2-SVP Opt', '252 cycles, 6h55m; energy change -6.49e-6 NO, RMS gradient 3.45e-5 YES, MAX gradient 2.50e-4 YES, RMS step 0.0055327 NO',
            'unconverged; restart needed', 'COMPUTED_PARTIAL', 'seed20 partial (La_LI converged only)',
            'not allowed to enter ensemble; must restart from final geometry', 'outputs/ct_sccs_v1/WP030/RESULTS.json', '2026-12-20'])
    with open(p, 'w', encoding='utf-8', newline='') as f:
        csv.writer(f).writerows(rows)
    print('WP030 updated; r3 inputs written:', written)
    print('r3 sbatch written:', os.path.join(CALC, 'u405_mseed_r3.sbatch'))


if __name__ == '__main__':
    main()
