#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
analyze_fig3.py — Analyze Gergoric Fig.3 structure on page 7
"""
import pymupdf
import os
import json

PDF_PATH = r"F:\偷偷做点东西\scihub\chalmers520335_TODGA_SF.pdf"
OUT = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_U\december_sprint\outputs_auditor"

def main():
    doc = pymupdf.open(PDF_PATH)
    page = doc[6]  # Page 7 (0-indexed)
    
    print(f"Page 7: {page.rect.width}x{page.rect.height}")
    print(f"Drawings: {len(page.get_drawings())}")
    print(f"Images: {len(page.get_images(full=True))}")
    
    # Get text blocks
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
    
    # Find numeric text (potential tick labels)
    numeric = []
    for t, bb in spans:
        try:
            v = float(t)
            numeric.append((v, bb))
        except ValueError:
            pass
    
    print(f"\nNumeric text items: {len(numeric)}")
    for v, bb in numeric:
        print(f"  {v:6.2f} at bbox ({bb[0]:.1f}, {bb[1]:.1f}, {bb[2]:.1f}, {bb[3]:.1f})")
    
    # Find metal labels
    metals = ["La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu",
              "Nd", "Pr", "Dy"]  # Fig 3 has Nd, Pr, Dy
    metal_spans = []
    for t, bb in spans:
        if t in metals:
            metal_spans.append((t, bb))
    
    print(f"\nMetal labels: {len(metal_spans)}")
    for t, bb in metal_spans:
        print(f"  {t} at bbox ({bb[0]:.1f}, {bb[1]:.1f}, {bb[2]:.1f}, {bb[3]:.1f})")
    
    # Analyze drawings
    drawings = page.get_drawings()
    print(f"\nDrawings analysis:")
    
    # Group by color
    colors = {}
    for dr in drawings:
        c = dr.get('color')
        if c:
            key = tuple(round(x, 3) for x in c)
            colors[key] = colors.get(key, 0) + 1
    
    print(f"  Colors used: {len(colors)}")
    for c, count in colors.items():
        print(f"    {c}: {count} drawings")
    
    # Find filled rectangles (potential markers)
    filled = []
    for dr in drawings:
        if dr.get('fill') and dr.get('color'):
            r = dr['rect']
            filled.append({
                'x': r.x0 + r.width/2,
                'y': r.y0 + r.height/2,
                'w': r.width,
                'h': r.height,
                'color': dr.get('color')
            })
    
    print(f"\nFilled shapes: {len(filled)}")
    for f in filled[:20]:
        print(f"  ({f['x']:.1f}, {f['y']:.1f}) size={f['w']:.1f}x{f['h']:.1f} color={f['color']}")
    
    # Save analysis
    analysis = {
        'page_size': (page.rect.width, page.rect.height),
        'numeric_text': [(v, bb) for v, bb in numeric],
        'metal_labels': [(t, bb) for t, bb in metal_spans],
        'colors': {str(c): count for c, count in colors.items()},
        'filled_count': len(filled)
    }
    
    out_path = os.path.join(OUT, 'fig3_analysis.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(analysis, f, indent=2)
    print(f"\nSaved analysis to {out_path}")
    
    doc.close()

if __name__ == "__main__":
    main()
