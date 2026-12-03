#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
run_simple.py -- minimal script using pd_digitizer_lib
"""
import sys
import csv
import os

sys.path.insert(0, r'F:\偷偷做点东西\Critical-Metals-Research-v0.2\scripts')
from pd_digitizer_lib import (load_mask, digitize_panel, calibration_residual,
                              PANELS_FIG3, EQ_FIG3, LIU2020_FIG3)

OUT = r'F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D\analysis\D01_digitization\A'

# Run digitization
os.chdir(r'F:\偷偷做点东西\Critical-Metals-Research-v0.2')
mask = load_mask(LIU2020_FIG3)

all_pts = []
rows = []
for pname, cfg in PANELS_FIG3.items():
    pts, per_metal = digitize_panel(mask, cfg, EQ_FIG3)
    for pt in pts:
        pt['panel'] = pname
    all_pts += pts
    for m in cfg['metals']:
        r = per_metal[m]
        rows.append(dict(panel=pname, metal=m, **r))

# Calibration residual
res = calibration_residual(all_pts)
print(f"Calibration Residuals:")
print(f"  x: mean={res['x_mean']:.2f}, RMS={res['x_rms']:.2f}, max={res['x_max']:.2f}")
print(f"  y: mean={res['y_mean']:.2f}, RMS={res['y_rms']:.2f}, max={res['y_max']:.2f}")
print(f"  Total points: {res['n']}")

# Save CSV
csv_path = os.path.join(OUT, 'result.csv')
with open(csv_path, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print(f"Saved: {csv_path}")

# Summary
total_ok = sum(1 for r in rows if r.get('status') == 'OK')
total_insuff = sum(1 for r in rows if r.get('status') != 'OK')
print(f"\nSummary: {total_ok}/{len(rows)} OK, {total_insuff} insufficient")
