#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
liu2020_fig3_digitize_v3.py — D01-A 首图验收：Liu2020 Fig3 数字化 v3
使用改进的面密度检测 +  stricter 过滤
"""
import os
import numpy as np
from PIL import Image
from scipy import stats

SRC = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D\raw\figure_crops\_extracted"
OUT = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D\analysis\D01_digitization\A"
IMG_FILE = "LIU2020_obj221_2032x598.png"

PANELS = {
    "p1": {"x0": 45, "x1": 640, "y0": 35, "y1": 520},
    "p2": {"x0": 720, "x1": 1315, "y0": 35, "y1": 520},
    "p3": {"x0": 1395, "x1": 1990, "y0": 35, "y1": 520},
}

CALIB = {
    "p1": {
        "x": [(108, -2.0), (508, -0.8)],
        "y": [(520, -1.0), (35, 3.5)],
        "metals": ["La", "Ce", "Pr", "Nd"],
        "x_range": (-2.0, -0.8),
        "y_range": (-1.0, 3.5),
    },
    "p2": {
        "x": [(783, -2.2), (1183, -0.8)],
        "y": [(520, 0.0), (35, 4.5)],
        "metals": ["Sm", "Eu", "Gd", "Tb", "Dy"],
        "x_range": (-2.2, -0.8),
        "y_range": (0.0, 4.5),
    },
    "p3": {
        "x": [(1458, -2.2), (1858, -0.8)],
        "y": [(520, 0.5), (35, 4.5)],
        "metals": ["Ho", "Er", "Tm", "Yb", "Lu"],
        "x_range": (-2.2, -0.8),
        "y_range": (0.5, 4.5),
    },
}

PRINTED_EQ = {
    "p1": {
        "La": (2.0339, 3.2965),
        "Ce": (2.1590, 3.6938),
        "Pr": (2.1132, 3.8445),
        "Nd": (3.0950, 5.7359),
    },
    "p2": {
        "Sm": (2.8473, 6.2325),
        "Eu": (2.9400, 6.3700),
        "Gd": (3.0270, 6.2837),
        "Tb": (2.8560, 6.2711),
        "Dy": (2.9494, 6.7932),
    },
    "p3": {
        "Ho": (3.0372, 7.2277),
        "Er": (2.9722, 7.0110),
        "Tm": (3.0353, 7.2181),
        "Yb": (2.9071, 6.8410),
        "Lu": (3.0621, 7.0424),
    },
}

DARK_THRESH = 128


def load_gray(path):
    img = Image.open(path).convert('L')
    return np.array(img)


def pixel_to_data(px, py, panel):
    cfg = CALIB[panel]
    x_pix = np.array([p[0] for p in cfg["x"]])
    x_val = np.array([p[1] for p in cfg["x"]])
    y_pix = np.array([p[0] for p in cfg["y"]])
    y_val = np.array([p[1] for p in cfg["y"]])
    x_data = np.interp(px, x_pix, x_val)
    y_data = np.interp(py, y_pix, y_val)
    return x_data, y_data


def detect_markers_v3(img_gray, panel):
    cfg = PANELS[panel]
    x0, x1, y0, y1 = cfg["x0"], cfg["x1"], cfg["y0"], cfg["y1"]
    panel_img = img_gray[y0:y1, x0:x1]
    H, W = panel_img.shape
    
    dark = panel_img < DARK_THRESH
    
    # Exclude equation zones
    EXCLUDE = {
        "p1": [(400, 80, 630, 280)],
        "p2": [(850, 50, 1300, 300)],
        "p3": [(1520, 50, 1970, 350)],
    }
    for (ex0, ey0, ex1, ey1) in EXCLUDE.get(panel, []):
        ex0 = max(0, ex0 - x0)
        ex1 = min(W, ex1 - x0)
        ey0 = max(0, ey0 - y0)
        ey1 = min(H, ey1 - y0)
        dark[ey0:ey1, ex0:ex1] = False
    
    # Exclude frame
    dark[:20, :] = False
    dark[-20:, :] = False
    dark[:, :20] = False
    dark[:, -20:] = False
    
    # Compute density map with r=3
    r = 3
    dark_f = dark.astype(np.float64)
    pad = np.zeros((H + 1, W + 1), dtype=np.float64)
    pad[1:, 1:] = dark_f.cumsum(axis=0).cumsum(axis=1)
    
    y_coords = np.arange(H)
    x_coords = np.arange(W)
    y0w = np.clip(y_coords - r, 0, H)[:, None]
    y1w = np.clip(y_coords + r + 1, 0, H)[:, None]
    x0w = np.clip(x_coords - r, 0, W)[None, :]
    x1w = np.clip(x_coords + r + 1, 0, W)[None, :]
    
    window_sum = (pad[y1w, x1w] - pad[y0w, x1w] - 
                  pad[y1w, x0w] + pad[y0w, x0w])
    area = (2 * r + 1) ** 2
    density = window_sum / area
    
    # Find local maxima in density
    # Threshold: density > 0.25
    thr = 0.25
    candidates = density > thr
    
    # Non-maximum suppression
    from scipy.ndimage import maximum_filter
    local_max = (density == maximum_filter(density, size=7)) & candidates
    
    ys, xs = np.nonzero(local_max)
    scores = density[ys, xs]
    
    # Sort by score descending
    order = np.argsort(-scores)
    peaks = []
    min_dist = 10  # pixels
    
    taken = np.zeros((H, W), dtype=bool)
    for idx in order:
        y, x = int(ys[idx]), int(xs[idx])
        if taken[y, x]:
            continue
        peaks.append((x + x0, y + y0))
        y0m = max(0, y - min_dist)
        y1m = min(H, y + min_dist + 1)
        x0m = max(0, x - min_dist)
        x1m = min(W, x + min_dist + 1)
        taken[y0m:y1m, x0m:x1m] = True
    
    return peaks


def cluster_by_printed_lines(markers, panel):
    cfg = CALIB[panel]
    metals = cfg["metals"]
    
    # Convert all to data coords
    pts = []
    for px, py in markers:
        x, y = pixel_to_data(px, py, panel)
        pts.append((x, y, px, py))
    
    # For each metal, find points within threshold of printed line
    result = {m: [] for m in metals}
    
    for x, y, px, py in pts:
        best_m = None
        best_d = float('inf')
        
        for m in metals:
            slope, intercept = PRINTED_EQ[panel][m]
            y_line = slope * x + intercept
            d = abs(y - y_line)
            
            # Also check x range
            xr = cfg["x_range"]
            yr = cfg["y_range"]
            
            if d < best_d and d < 1.0 and xr[0] <= x <= xr[1] and yr[0] <= y <= yr[1]:
                best_d = d
                best_m = m
        
        if best_m:
            result[best_m].append((x, y))
    
    return result


def fit_and_compare(results, panel):
    cfg = CALIB[panel]
    print(f"\n{panel}:")
    
    summary = []
    for metal in cfg["metals"]:
        pts = results.get(metal, [])
        if len(pts) < 3:
            print(f"  {metal}: {len(pts)} points")
            summary.append((metal, 0, None, None, None, None, None))
            continue
        
        x = [p[0] for p in pts]
        y = [p[1] for p in pts]
        
        slope, intercept, r, pval, se = stats.linregress(x, y)
        r2 = r ** 2
        
        ps, pb = PRINTED_EQ[panel][metal]
        ds = abs(slope - ps)
        db = abs(intercept - pb)
        
        status = "OK" if ds < 0.05 and db < 0.5 else "CHECK"
        
        print(f"  {metal}: n={len(pts)} dig={slope:.4f}x+{intercept:.4f} | "
              f"print={ps:.4f}x+{pb:.4f} | dS={ds:.4f} dB={db:.4f} R2={r2:.4f} [{status}]")
        
        summary.append((metal, len(pts), slope, intercept, ps, pb, ds, db, r2, status))
    
    return summary


def main():
    print("Liu2020 Fig3 Digitization v3")
    print("=" * 60)
    
    img_path = os.path.join(SRC, IMG_FILE)
    img_gray = load_gray(img_path)
    img_rgb = np.array(Image.open(img_path).convert('RGB'))
    
    print(f"Image: {img_gray.shape}")
    
    all_summaries = {}
    for panel in ["p1", "p2", "p3"]:
        markers = detect_markers_v3(img_gray, panel)
        print(f"\n{panel}: detected {len(markers)} markers")
        
        clustered = cluster_by_printed_lines(markers, panel)
        summary = fit_and_compare(clustered, panel)
        all_summaries[panel] = summary
    
    print("\n" + "=" * 60)
    print("Summary:")
    for panel, s in all_summaries.items():
        ok = sum(1 for x in s if x[9] == "OK")
        print(f"  {panel}: {ok}/{len(s)} metals OK")
    print("=" * 60)


if __name__ == "__main__":
    main()
