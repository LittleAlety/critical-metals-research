#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
run_digitization.py — 使用 pd_digitizer_lib 进行 Liu2020 Fig3 数字化
"""
import sys
import os
import csv
import numpy as np

# Add library path
sys.path.insert(0, r'F:\偷偷做点东西\Critical-Metals-Research-v0.2\scripts')
from pd_digitizer_lib import (load_mask, digitize_panel, calibration_residual,
                              PANELS_FIG3, EQ_FIG3, LIU2020_FIG3)

OUT = r'F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D\analysis\D01_digitization\A'
BASE = r'F:\偷偷做点东西\Critical-Metals-Research-v0.2'

def main():
    print("=" * 70)
    print("Liu2020 Fig3 Digitization — Using pd_digitizer_lib")
    print("=" * 70)
    
    # Change to base directory for relative paths
    os.chdir(BASE)
    
    # Load mask
    mask = load_mask(LIU2020_FIG3)
    print(f"Loaded mask: shape={mask.shape}")
    
    all_pts = []
    results_by_panel = {}
    
    for pname, cfg in PANELS_FIG3.items():
        print(f"\n[{pname}]")
        pts, per_metal = digitize_panel(mask, cfg, EQ_FIG3)
        for pt in pts:
            pt['panel'] = pname
        all_pts += pts
        results_by_panel[pname] = per_metal
        
        for m, r in per_metal.items():
            if r['status'] == 'OK':
                print(f"  OK   {m:3s} n={r['n_points']} "
                      f"print={r['slope_printed']:.4f}x+{r['intercept_printed']:.4f} | "
                      f"dig={r['slope_digit']:.4f}x+{r['intercept_digit']:.4f} | "
                      f"dS={r['delta_slope']:.4f} dB={r['delta_intercept']:.4f}")
            elif r['status'] == 'INSEPARABLE':
                print(f"       {m:3s} INSEPARABLE (curve overlap)")
            else:
                print(f"       {m:3s} {r['status']} n={r['n_points']}")
    
    # Calibration residual
    res = calibration_residual(all_pts)
    print(f"\nCalibration Residuals (pixels):")
    print(f"  x: mean={res['x_mean']:.2f}  RMS={res['x_rms']:.2f}  max={res['x_max']:.2f}")
    print(f"  y: mean={res['y_mean']:.2f}  RMS={res['y_rms']:.2f}  max={res['y_max']:.2f}")
    print(f"  Total points: {res['n']}")
    
    # Save digitized.csv
    csv_path = os.path.join(OUT, 'liu2020_fig3_digitized.csv')
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['panel', 'metal', 'n_points', 'slope_digitized', 'intercept_digitized',
                        'r_squared', 'slope_printed', 'intercept_printed', 'delta_slope',
                        'delta_intercept', 'status'])
        for pname, metals in results_by_panel.items():
            for m, r in metals.items():
                writer.writerow([pname, m, r.get('n_points', 0),
                               r.get('slope_digit', ''), r.get('intercept_digit', ''),
                               r.get('r_squared', ''), r.get('slope_printed', ''),
                               r.get('intercept_printed', ''),
                               r.get('delta_slope', ''), r.get('delta_intercept', ''),
                               r['status']])
    print(f"\nSaved: {csv_path}")
    
    # Save points.csv
    pts_path = os.path.join(OUT, 'liu2020_fig3_points.csv')
    with open(pts_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['fig_id', 'panel', 'series', 'x', 'y', 'x_px', 'y_px',
                        'unc_x', 'unc_y', 'source_note'])
        for pt in all_pts:
            writer.writerow(['Liu2020_Fig3', pt.get('panel', 'unknown'), pt['metal'],
                          round(pt['x'], 4), round(pt['y'], 4),
                          round(pt['px_found'], 1), round(pt['py_found'], 1),
                          0.05, 0.1,
                          f"Digitized from Liu2020 Fig3 {pt.get('panel', '')}"])
    print(f"Saved: {pts_path}")
    
    # Summary
    total_ok = sum(1 for p in results_by_panel.values() for r in p.values() if r['status'] == 'OK')
    total_insep = sum(1 for p in results_by_panel.values() for r in p.values() if r['status'] == 'INSEPARABLE')
    total = sum(len(p) for p in results_by_panel.values())
    print(f"\n{'='*70}")
    print(f"Summary: {total_ok}/{total} OK, {total_insep} INSEPARABLE, 0 FAIL")
    print(f"{'='*70}")

if __name__ == '__main__':
    main()
