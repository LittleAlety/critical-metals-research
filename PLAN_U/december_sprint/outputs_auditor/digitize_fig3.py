#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
digitize_fig3.py — Digitize Gergoric Fig.3 using vector drawings
"""
import pymupdf
import csv
import os
import json
import numpy as np

PDF_PATH = r"F:\偷偷做点东西\scihub\chalmers520335_TODGA_SF.pdf"
OUT = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_U\december_sprint\outputs_auditor"

# Page 7 (0-indexed: 6)
PAGE_NUM = 6

# Colors for solvents (to be determined from drawings)
# The figure has 5 solvents per metal panel

def main():
    doc = pymupdf.open(PDF_PATH)
    page = doc[PAGE_NUM]
    
    print(f"Page {PAGE_NUM + 1}: {page.rect.width}x{page.rect.height}")
    
    # Get text for calibration
    d = page.get_text('dict')
    spans = []
    for blk in d['blocks']:
        if blk.get('type') != 0:
            continue
        for line in blk['lines']:
            for sp in line['spans']:
                t = sp['text'].strip()
                if t:
                    spans.append((t, sp['bbox']))
    
    # Find y-axis tick labels (numeric values)
    y_ticks = []
    for t, bb in spans:
        try:
            v = float(t)
            if -3.0 <= v <= 5.0 and bb[0] < 250:  # Left side of page
                y_ticks.append((v, (bb[0]+bb[2])/2, (bb[1]+bb[3])/2))
        except ValueError:
            pass
    
    # Remove duplicates (same value, similar y)
    y_ticks.sort(key=lambda x: x[2])
    unique_y = []
    for v, x, y in y_ticks:
        if not unique_y or abs(v - unique_y[-1][0]) > 0.01:
            unique_y.append((v, x, y))
    
    print(f"\nY-axis ticks: {len(unique_y)}")
    for v, x, y in unique_y[:15]:
        print(f"  {v:5.2f} at y={y:.1f}")
    
    # Linear fit for y calibration
    if len(unique_y) >= 2:
        ys = [y for _, _, y in unique_y]
        vs = [v for v, _, _ in unique_y]
        coeffs = np.polyfit(ys, vs, 1)
        y_resid = max(abs(np.polyval(coeffs, ys) - vs))
        print(f"Y calibration: logD = {coeffs[0]:.6f}*y + {coeffs[1]:.6f}, resid={y_resid:.6f}")
    else:
        print("Not enough y ticks")
        return
    
    # Get all drawings
    drawings = page.get_drawings()
    print(f"\nTotal drawings: {len(drawings)}")
    
    # Find filled markers (dark squares)
    markers = []
    for dr in drawings:
        if dr.get('fill') and dr.get('rect'):
            r = dr['rect']
            w, h = r.width, r.height
            # Filter for marker-sized rectangles
            if 5 <= w <= 12 and 5 <= h <= 12:
                # Check if it's dark (not white/light)
                fill = dr.get('fill')
                if fill and isinstance(fill, (list, tuple)) and len(fill) >= 3:
                    brightness = sum(fill[:3]) / 3
                    if brightness < 0.5:  # Dark marker
                        markers.append({
                            'x': r.x0 + w/2,
                            'y': r.y0 + h/2,
                            'w': w,
                            'h': h,
                            'fill': fill
                        })
    
    print(f"Dark markers found: {len(markers)}")
    
    # Group by x position (data columns)
    markers.sort(key=lambda m: m['x'])
    x_cols = []
    if markers:
        col = [markers[0]]
        for m in markers[1:]:
            if m['x'] - col[-1]['x'] > 10:  # New column
                x_cols.append(col)
                col = [m]
            else:
                col.append(m)
        x_cols.append(col)
    
    print(f"\nData columns: {len(x_cols)}")
    for i, col in enumerate(x_cols):
        xs = [m['x'] for m in col]
        ys = [m['y'] for m in col]
        print(f"  Col {i}: x={min(xs):.1f}-{max(xs):.1f}, n={len(col)}, y={min(ys):.1f}-{max(ys):.1f}")
    
    # Save markers
    out_path = os.path.join(OUT, 'fig3_markers.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(markers, f, indent=2)
    print(f"\nSaved {len(markers)} markers to {out_path}")
    
    doc.close()

if __name__ == "__main__":
    main()
