#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
liu2020_fig3_digitize_v6.py — D01-A 首图验收：Liu2020 Fig3 数字化 v6
方法：人工标定坐标轴 → 指定 x 数据列 → 聚类提取 y 坐标 → 按印制方程分配
"""
import os
import numpy as np
from PIL import Image
from scipy import stats
from scipy.ndimage import label

BASE = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D"
SRC = os.path.join(BASE, "raw", "figure_crops", "_panels")
OUT = os.path.join(BASE, "analysis", "D01_digitization", "A")

PANEL_FILES = {
    "p1": "Liu2020_Fig3_p1.png",
    "p2": "Liu2020_Fig3_p2.png",
    "p3": "Liu2020_Fig3_p3.png",
}

# Axis calibration from visual inspection
CALIB = {
    "p1": {
        "x": [(115, -2.0), (885, -1.0)],  # pixels → log[L]
        "y": [(1080, -1.0), (80, 3.5)],   # pixels → logD
    },
    "p2": {
        "x": [(125, -2.2), (1230, -0.8)],
        "y": [(1080, 0.0), (70, 4.5)],
    },
    "p3": {
        "x": [(125, -2.2), (1230, -0.8)],
        "y": [(1080, 0.5), (70, 4.5)],
    },
}

# Expected data x positions (from log[L] values)
X_DATA = {
    "p1": [-1.95, -1.6, -1.0],
    "p2": [-2.0, -1.6, -1.2, -1.0],
    "p3": [-2.0, -1.6, -1.2, -0.95],
}

# Printed equations (slope, intercept)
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


def data_to_px(x_data, y_data, panel):
    """Convert data coords to pixel coords."""
    cfg = CALIB[panel]
    x_pix = np.array([c[0] for c in cfg["x"]], dtype=float)
    x_val = np.array([c[1] for c in cfg["x"]], dtype=float)
    y_pix = np.array([c[1] for c in cfg["y"]], dtype=float)  # y goes up in data, down in pixels
    y_val = np.array([c[0] for c in cfg["y"]], dtype=float)
    
    px = float(np.interp(x_data, x_val, x_pix))
    py = float(np.interp(y_data, y_val, y_pix))
    return px, py


def px_to_data(px, py, panel):
    """Convert pixel coords to data coords."""
    cfg = CALIB[panel]
    x_pix = np.array([c[0] for c in cfg["x"]], dtype=float)
    x_val = np.array([c[1] for c in cfg["x"]], dtype=float)
    y_pix = np.array([c[1] for c in cfg["y"]], dtype=float)
    y_val = np.array([c[0] for c in cfg["y"]], dtype=float)
    
    x_data = float(np.interp(px, x_pix, x_val))
    y_data = float(np.interp(py, y_pix, y_val))
    return x_data, y_data


def find_markers_near_x(gray, x_target, x_tol=20, panel=None):
    """Find all marker centroids near target x position."""
    H, W = gray.shape
    x0 = max(0, int(x_target - x_tol))
    x1 = min(W, int(x_target + x_tol))
    
    # Extract strip
    strip = gray[:, x0:x1].copy()
    
    # Look in the upper 85% of the image (exclude x-axis)
    strip = strip[:int(H*0.85), :]
    
    # Exclude legend/equation areas
    if panel == "p1":
        strip[:200, :200] = 255
        strip[:300, -400:] = 255
    elif panel == "p2":
        strip[:200, :200] = 255
        strip[:350, -400:] = 255
    elif panel == "p3":
        strip[:200, :250] = 255
        strip[:400, -400:] = 255
    
    dark = strip < 128
    
    # Find connected components
    structure = [[1,1,1],[1,1,1],[1,1,1]]
    labeled, num = label(dark, structure)
    
    markers = []
    for i in range(1, num + 1):
        ys, xs = np.where(labeled == i)
        if len(ys) < 3 or len(ys) > 400:
            continue
        h = ys.max() - ys.min() + 1
        w = xs.max() - xs.min() + 1
        # Marker shapes: roughly square, small
        if h > 35 or w > 25:
            continue
        if h < 4 or w < 4:
            continue
        # Aspect ratio check
        if h / w > 6 or w / h > 6:
            continue
        
        cx = xs.mean() + x0
        cy = ys.mean()
        markers.append((cx, cy))
    
    return markers


def assign_markers(markers, panel):
    """Assign markers to metals using printed equations."""
    metals = list(PRINTED_EQ[panel].keys())
    assignments = {m: [] for m in metals}
    
    for px, py in markers:
        x, y = px_to_data(px, py, panel)
        best_m = None
        best_d = float('inf')
        
        for m in metals:
            slope, intercept = PRINTED_EQ[panel][m]
            y_pred = slope * x + intercept
            d = abs(y - y_pred)
            if d < best_d:
                best_d = d
                best_m = m
        
        if best_m is not None and best_d < 1.5:
            assignments[best_m].append((x, y, px, py))
    
    return assignments


def fit_curve(pts, panel, metal):
    if len(pts) < 3:
        return None
    
    x = np.array([p[0] for p in pts])
    y = np.array([p[1] for p in pts])
    
    # Check if x varies
    if x.max() - x.min() < 0.05:
        return None
    
    slope, intercept, r, pval, se = stats.linregress(x, y)
    r2 = r ** 2
    
    ps, pb = PRINTED_EQ[panel][metal]
    ds = abs(slope - ps)
    db = abs(intercept - pb)
    
    status = "OK" if ds < 0.15 and db < 0.35 else "CHECK"
    
    return {
        "metal": metal,
        "n_points": len(pts),
        "slope": slope,
        "intercept": intercept,
        "r2": r2,
        "slope_printed": ps,
        "intercept_printed": pb,
        "delta_slope": ds,
        "delta_intercept": db,
        "status": status,
    }


def main():
    print("Liu2020 Fig3 Digitization v6")
    print("=" * 60)
    
    all_results = {}
    all_points = []
    
    for panel in ["p1", "p2", "p3"]:
        print(f"\n{'='*60}")
        print(f"Panel {panel}")
        print(f"{'='*60}")
        
        img_path = os.path.join(SRC, PANEL_FILES[panel])
        img = Image.open(img_path).convert('L')
        gray = np.array(img)
        H, W = gray.shape
        print(f"Image: {gray.shape}")
        
        # Convert x data positions to pixels
        x_px_targets = []
        for x_data in X_DATA[panel]:
            px, _ = data_to_px(x_data, 0, panel)  # y doesn't matter for x conversion
            x_px_targets.append(px)
        print(f"  Data columns (pixel): {[int(x) for x in x_px_targets]}")
        
        # Find markers at each column
        all_markers = []
        for i, (x_data, x_px) in enumerate(zip(X_DATA[panel], x_px_targets)):
            markers = find_markers_near_x(gray, x_px, x_tol=15, panel=panel)
            all_markers.extend(markers)
            print(f"  col {i+1} (x_data={x_data:.2f}, px={int(x_px)}): {len(markers)} markers")
        
        # Assign to metals
        assignments = assign_markers(all_markers, panel)
        
        # Fit and compare
        results = []
        metals = PRINTED_EQ[panel].keys()
        for metal in metals:
            pts = assignments[metal]
            print(f"  {metal}: {len(pts)} assigned points")
            if len(pts) < 3:
                results.append({
                    "metal": metal,
                    "n_points": len(pts),
                    "slope": None,
                    "intercept": None,
                    "r2": None,
                    "slope_printed": PRINTED_EQ[panel][metal][0],
                    "intercept_printed": PRINTED_EQ[panel][metal][1],
                    "delta_slope": None,
                    "delta_intercept": None,
                    "status": "INSUFFICIENT",
                })
            else:
                res = fit_curve(pts, panel, metal)
                if res:
                    print(f"    dig={res['slope']:.4f}x+{res['intercept']:.4f} | "
                          f"print={res['slope_printed']:.4f}x+{res['intercept_printed']:.4f} | "
                          f"dS={res['delta_slope']:.4f} dB={res['delta_intercept']:.4f} R2={res['r2']:.4f} [{res['status']}]")
                    results.append(res)
                    
                    for x, y, px, py in pts:
                        all_points.append({
                            "fig_id": "Liu2020_Fig3",
                            "panel": panel,
                            "series": metal,
                            "x": round(x, 4),
                            "y": round(y, 4),
                            "x_px": round(px, 1),
                            "y_px": round(py, 1),
                            "unc_x": 0.05,
                            "unc_y": 0.1,
                            "source_note": f"Digitized from Liu2020 Fig3 {panel}"
                        })
        
        all_results[panel] = results
    
    # Summary
    print(f"\n{'='*60}")
    print("Summary:")
    total_ok = 0
    total = 0
    for panel, results in all_results.items():
        ok = sum(1 for r in results if r["status"] == "OK")
        n = len(results)
        total_ok += ok
        total += n
        print(f"  {panel}: {ok}/{n} metals OK")
    print(f"Total: {total_ok}/{total} metals OK")
    
    # Save CSV
    import csv
    csv_path = os.path.join(OUT, "liu2020_fig3_digitized.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "panel", "metal", "n_points", "slope_digitized", "intercept_digitized",
            "r_squared", "slope_printed", "intercept_printed", "delta_slope",
            "delta_intercept", "status"
        ])
        writer.writeheader()
        for panel, results in all_results.items():
            for r in results:
                writer.writerow({
                    "panel": panel,
                    "metal": r["metal"],
                    "n_points": r["n_points"],
                    "slope_digitized": r["slope"] if r["slope"] is not None else "",
                    "intercept_digitized": r["intercept"] if r["intercept"] is not None else "",
                    "r_squared": r["r2"] if r["r2"] is not None else "",
                    "slope_printed": r["slope_printed"],
                    "intercept_printed": r["intercept_printed"],
                    "delta_slope": r["delta_slope"] if r["delta_slope"] is not None else "",
                    "delta_intercept": r["delta_intercept"] if r["delta_intercept"] is not None else "",
                    "status": r["status"],
                })
    print(f"\nSaved: {csv_path}")
    
    # Save points CSV
    pts_path = os.path.join(OUT, "liu2020_fig3_points.csv")
    with open(pts_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "fig_id", "panel", "series", "x", "y", "x_px", "y_px",
            "unc_x", "unc_y", "source_note"
        ])
        writer.writeheader()
        for pt in all_points:
            writer.writerow(pt)
    print(f"Saved: {pts_path}")


if __name__ == "__main__":
    main()
