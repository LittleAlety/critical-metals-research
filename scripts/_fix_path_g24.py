import glob
import os
import sys

p = 'scripts/pe_g24_composition_check.py'
target = glob.glob(os.path.join('PLAN_E', 'g12*',
                                'stamberga2020_table1_15_DGA.csv'))[0]
target = target.replace(os.sep, '/')
lines = open(p, encoding='utf-8').read().split('\n')
for i, l in enumerate(lines):
    if l.startswith('SRC = '):
        lines[i] = 'SRC = "%s"' % target
        print('replaced ->', target)
open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))
