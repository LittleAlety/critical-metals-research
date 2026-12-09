#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
digitize_fig3_v2.py — Digitize Gergoric Fig.3 by panel
"""
import pymupdf
import csv
import os
import json
import numpy as np

PDF_PATH = r"F:\偷偷做点东西\scihub\chalmers520335_TODGA_SF.pdf"
OUT = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_U\december_sprint\outputs_auditor"

PAGE_NUM = 6

# Panel y ranges (approximate, based on metal labels)
PANELS = {
    'Nd': (60, 250),
    'Pr': (260, 460),
    'Dy': (480, 680)
}

# Y tick ranges (per panel, x < 250 for left axis)
Y_TICK_X = 200

SOLVENTS = ['Hexane', 'Solvent 70', 'Cyclohexanone', '1-Octanol', 'Toluene']

def main():
    doc = pymupdf.open(PDF_PATH)
    page = doc[PAGE_NUM]
    
    print(f"Page {PAGE_NUM + 1}: {page.rect.width}x{page.rect.height}")
    
    # Get text
    d = page.get_text('dict')
    
    # Find y-axis ticks per panel
    panel_y_ticks = {p: [] for p in PANELS}
    for blk in d['blocks']:
        if blk.get('type') != 0:
            continue
        for line in blk['lines']:
            for sp in line['spans']:
                t = sp['text'].strip()
                bbox = sp['bbox']
                try:
                    v = float(t)
                    if -3.0 <= v <= 5.0 and bbox[0] < Y_TICK_X:
                        y_center = (bbox[1] + bbox[3]) / 2
                        for panel, (y_min, y_max) in PANELS.items():
                            if y_min <= y_center <= y_max:
                                panel_y_ticks[panel].append((v, y_center))
                                break
                except ValueError:
                    pass
    
    # Sort and calibrate each panel
    calib = {}
    for panel, ticks in panel_y_ticks.items():
        ticks = sorted(set(ticks), key=lambda x: x[1])
        if len(ticks) >= 2:
            ys = [y for _, y in ticks]
            vs = [v for v, _ in ticks]
            coeffs = np.polyfit(ys, vs, 1)
            resid = max(abs(np.polyval(coeffs, ys) - vs))
            calib[panel] = {'a': coeffs[0], 'b': coeffs[1], 'resid': resid}
            print(f"\n{panel}: {len(ticks)} y-ticks")
            print(f"  Calib: logD = {coeffs[0]:.6f}*y + {coeffs[1]:.6f}, resid={resid:.6f}")
            print(f"  Ticks: {vs}")
    
    # Get markers from drawings
    drawings = page.get_drawings()
    markers = []
    for dr in drawings:
        if dr.get('fill') and dr.get('rect'):
            r = dr['rect']
            w, h = r.width, r.height
            if 5 <= w <= 15 and 5 <= h <= 15:
                fill = dr.get('fill')
                if fill:
                    brightness = sum(fill[:3]) / 3 if isinstance(fill, (list, tuple)) else 1.0
                    if brightness < 0.5:
                        markers.append({
                            'x': r.x0 + w/2,
                            'y': r.y0 + h/2,
                            'panel': None
                        })
    
    # Assign markers to panels
    for m in markers:
        for panel, (y_min, y_max) in PANELS.items():
            if y_min <= m['y'] <= y_max:
                m['panel'] = panel
                if panel in calib:
                    m['logD'] = calib[panel]['a'] * m['y'] + calib[panel]['b']
                break
    
    # Group by panel
    panel_markers = {p: [] for p in PANELS}
    for m in markers:
        if m['panel']:
            panel_markers[m['panel']].append(m)
    
    print(f"\nTotal markers: {len(markers)}")
    for panel, pts in panel_markers.items():
        print(f"  {panel}: {len(pts)} markers")
        if pts:
            xs = sorted(set([round(m['x'], 0) for m in pts]))
            print(f"    x positions: {xs}")
    
    # Save
    out_path = os.path.join(OUT, 'fig3_markers_by_panel.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump({p: [{'x': m['x'], 'y': m['y'], 'logD': m.get('logD')} 
                      for m in pts] for p, pts in panel_markers.items()}, 
                 f, indent=2)
    print(f"\nSaved to {out_path}")
    
    doc.close()

if __name__ == "__main__":
    main()
