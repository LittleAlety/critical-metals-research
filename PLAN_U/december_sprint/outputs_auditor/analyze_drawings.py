#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
analyze_drawings.py — Detailed analysis of page 7 drawings
"""
import pymupdf
import os
import json

PDF_PATH = r"F:\偷偷做点东西\scihub\chalmers520335_TODGA_SF.pdf"
OUT = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_U\december_sprint\outputs_auditor"

def main():
    doc = pymupdf.open(PDF_PATH)
    page = doc[6]  # Page 7
    
    drawings = page.get_drawings()
    print(f"Total drawings: {len(drawings)}")
    
    # Analyze by type and size
    types = {}
    sizes = []
    small_rects = []
    lines = []
    
    for i, dr in enumerate(drawings):
        # Type
        if 'rect' in dr:
            r = dr['rect']
            w = r.width
            h = r.height
            sizes.append((w, h))
            
            # Look for small rectangles (potential markers)
            if 3 <= w <= 15 and 3 <= h <= 15:
                small_rects.append({
                    'index': i,
                    'x': r.x0 + w/2,
                    'y': r.y0 + h/2,
                    'w': w,
                    'h': h,
                    'fill': dr.get('fill'),
                    'color': dr.get('color'),
                    'stroke': dr.get('color')
                })
            
            key = f"rect_{w:.1f}x{h:.1f}"
            types[key] = types.get(key, 0) + 1
        elif 'items' in dr:
            # Path items
            items = dr['items']
            if len(items) == 1 and items[0][0] == 'l':
                # Line segment
                p1, p2 = items[0][1], items[0][2]
                dx = p2.x - p1.x
                dy = p2.y - p1.y
                length = (dx**2 + dy**2)**0.5
                if length < 20:
                    lines.append({
                        'x1': p1.x, 'y1': p1.y,
                        'x2': p2.x, 'y2': p2.y,
                        'length': length
                    })
    
    print(f"\nSmall rectangles (3-15 px): {len(small_rects)}")
    for r in small_rects[:30]:
        print(f"  ({r['x']:.1f}, {r['y']:.1f}) size={r['w']:.1f}x{r['h']:.1f} "
              f"fill={r['fill']} color={r['color']}")
    
    print(f"\nShort line segments (<20 px): {len(lines)}")
    for l in lines[:10]:
        print(f"  ({l['x1']:.1f}, {l['y1']:.1f}) -> ({l['x2']:.1f}, {l['y2']:.1f}) len={l['length']:.1f}")
    
    print(f"\nDrawing type distribution:")
    for t, c in sorted(types.items(), key=lambda x: -x[1])[:20]:
        print(f"  {t}: {c}")
    
    # Save small rects
    out_path = os.path.join(OUT, 'fig3_small_rects.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(small_rects, f, indent=2)
    print(f"\nSaved {len(small_rects)} small rects to {out_path}")
    
    doc.close()

if __name__ == "__main__":
    main()
