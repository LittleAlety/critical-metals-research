#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
analyze_columns.py — Find data point columns by clustering small rects
"""
import json
import os
from collections import defaultdict

JSON_PATH = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_U\december_sprint\outputs_auditor\fig3_small_rects.json"
OUT = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_U\december_sprint\outputs_auditor"

def main():
    with open(JSON_PATH, 'r') as f:
        rects = json.load(f)
    
    print(f"Total small rects: {len(rects)}")
    
    # Filter to dark filled markers only (the 7.7x7.7 ones)
    markers = [r for r in rects if r['w'] >= 7.0 and r['h'] >= 7.0]
    print(f"Dark markers (>=7x7): {len(markers)}")
    
    # Group by x position (cluster within 5 px)
    markers.sort(key=lambda r: r['x'])
    x_clusters = []
    if markers:
        cluster = [markers[0]]
        for r in markers[1:]:
            if r['x'] - cluster[-1]['x'] > 5:
                x_clusters.append(cluster)
                cluster = [r]
            else:
                cluster.append(r)
        x_clusters.append(cluster)
    
    print(f"\nX clusters: {len(x_clusters)}")
    for i, cl in enumerate(x_clusters):
        xs = [r['x'] for r in cl]
        ys = [r['y'] for r in cl]
        print(f"  Cluster {i}: x={min(xs):.1f}-{max(xs):.1f}, n={len(cl)}")
        print(f"    y range: {min(ys):.1f}-{max(ys):.1f}")
        print(f"    y sorted: {sorted(ys)[:10]}")
    
    # Group by panel (y ranges)
    # Based on metal label positions:
    # Nd: y~65, Pr: y~276, Dy: y~494
    # Panels roughly: Nd 50-250, Pr 260-460, Dy 480-680
    
    panels = {
        'Nd': (50, 250),
        'Pr': (260, 460),
        'Dy': (480, 680)
    }
    
    panel_markers = {p: [] for p in panels}
    for r in markers:
        for panel, (y_min, y_max) in panels.items():
            if y_min <= r['y'] <= y_max:
                panel_markers[panel].append(r)
                break
    
    print("\nMarkers per panel:")
    for panel, pts in panel_markers.items():
        print(f"  {panel}: {len(pts)} markers")
        if pts:
            xs = sorted(set([round(r['x'], 0) for r in pts]))
            print(f"    x positions: {xs}")
    
    # Save analysis
    result = {
        'total_markers': len(markers),
        'x_clusters': [[round(r['x'], 1) for r in cl] for cl in x_clusters],
        'panel_markers': {
            p: [{'x': round(r['x'], 1), 'y': round(r['y'], 1)} for r in pts]
            for p, pts in panel_markers.items()
        }
    }
    
    out_path = os.path.join(OUT, 'fig3_column_analysis.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2)
    print(f"\nSaved to {out_path}")

if __name__ == "__main__":
    main()
