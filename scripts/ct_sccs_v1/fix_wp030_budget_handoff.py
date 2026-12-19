#!/usr/bin/env python
"""Fix WP030 compute budget line and update current handoff."""
from __future__ import annotations
import os
REPO=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
p=os.path.join(REPO,'research_program','ct_sccs_v1','COMPUTE_BUDGET.yaml')
s=open(p,encoding='utf-8').read()
s=s.replace('5 not started |\\n| 2026-12-19','5 not started |\n| 2026-12-19')
open(p,'w',encoding='utf-8',newline='').write(s)
print('literal newline fixed:', '\\n' not in s[s.find('5194946'):s.find('5194946')+300])
