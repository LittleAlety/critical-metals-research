#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
liu2020_fig3_digitize_v4.py — D01-A 首图验收：Liu2020 Fig3 数字化 v4
方法：固定 x 列 → 检测全部 y 标记 → 按印制方程分配归属
"""
import os
import numpy as np
from PIL import Image
from scipy import stats
from scipy.ndimage import label, center_of_mass

BASE = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D"
SRC = os.path.join(BASE, "raw", "figure_crops", "_panels")
OUT = os.path.join(BASE, "analysis", "D01_digitization", "A")

# Panel source files (panel crops)
PANEL_FILES = {
    "p1": "Liu2020_Fig3_p1.png",
    "p2": "Liu2020_Fig3_p2.png",
    "p3": "Liu2020_Fig3_p3.png",
}

# Expected x-data positions in panel-crop pixel coordinates
# These are the approximate x values where data markers appear
X_COLS = {
    "p1": [115, 370, 1160],   # log[L] ≈ -1.95, -1.6, -1.0
    "p2": [125, 400, 675, 875], # log[L] ≈ -2.0, -1.6, -1.2, -1.0
    "p3": [125, 400, 675, 900], # log[L] ≈ -2.0, -1.6, -1.2, -0.95
}

# Pixel tolerance for x-column search
X_TOL = 15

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

# Axis calibration: (pixel_x, value_x), (pixel_y, value_y)
# For panel crops
CALIB = {
    "p1": {
        "x": [(115, -2.0), (1160, -1.0)],
        "y": [(1080, -1.0), (80, 3.5)],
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

# Exclusion zones (x0, y0, x1, y1) in panel-crop coordinates
EXCLUDE = {
    "p1": [(400, 80, 1350, 300)],  # equation text
    "p2": [(850, 50, 1350, 300)],  # equation text
    "p3": [(1520, 50, 1350, 350)], # equation text (but panel is only 1354 wide)
}

# Fix p3 exclude: panel is 1354 wide, so max x is 1354
EXCLUDE["p3"] = [(1520, 50, 1354, 350)]


def px_to_data(px, py, panel):
    """Convert pixel coords to data coords."""
    cb = CALIB[panel]
    x_pix = np.array([p[0] for p in cb["x"]], dtype=float)
    x_val = np.array([p[1] for p in cb["x"]], dtype=float)
    y_pix = np.array([p[0] for p in cb["y"]], dtype=float)
    y_val = np.array([p[1] for p in cb["y"]], dtype=float)
    x_data = float(np.interp(px, x_pix, x_val))
    y_data = float(np.interp(py, y_pix, y_val))
    return x_data, y_data


def find_markers_in_column(gray, x_center, x_tol=15, y_margin=50):
    """Find all marker centroids near a vertical x-column."""
    H, W = gray.shape
    x0 = max(0, int(x_center - x_tol))
    x1 = min(W, int(x_center + x_tol))
    
    # Extract column strip
    strip = gray[:, x0:x1]
    dark = strip < 128
    
    # Connected components
    structure = [[1,1,1],[1,1,1],[1,1,1]]
    labeled, num = label(dark, structure)
    
    markers = []
    for i in range(1, num + 1):
        ys, xs = np.where(labeled == i)
        if len(ys) < 4:
            continue
        # Require the component to be reasonably compact
        h = ys.max() - ys.min() + 1
        w = xs.max() - xs.min() + 1
        if h > 40 or w > 20:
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
        
        if best_m is not None and best_d < 1.0:
            assignments[best_m].append((x, y, px, py))
    
    return assignments


def fit_curve(pts, panel, metal):
    """Fit linear regression and compare to printed equation."""
    if len(pts) < 3:
        return None
    
    x = np.array([p[0] for p in pts])
    y = np.array([p[1] for p in pts])
    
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
    print("Liu2020 Fig3 Digitization v4")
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
        print(f"Image: {gray.shape}")
        
        # Apply exclusion mask
        mask = np.ones_like(gray, dtype=bool)
        for (ex0, ey0, ex1, ey1) in EXCLUDE.get(panel, []):
            ex0 = max(0, ex0)
            ex1 = min(gray.shape[1], ex1)
            ey0 = max(0, ey0)
            ey1 = min(gray.shape[0], ey1)
            mask[ey0:ey1, ex0:ex1] = False
        
        gray_masked = gray.copy()
        gray_masked[~mask] = 255  # Make excluded areas white
        
        # Find markers at each x column
        all_markers = []
        for xc in X_COLS[panel]:
            markers = find_markers_in_column(gray_masked, xc, x_tol=X_TOL)
            all_markers.extend(markers)
            print(f"  x≈{xc}: found {len(markers)} markers")
        
        # Assign to metals
        assignments = assign_markers(all_markers, panel)
        
        # Fit and compare
        results = []
        metals = PRINTED_EQ[panel].keys()
        for metal in metals:
            pts = assignments[metal]
            if len(pts) < 3:
                print(f"  {metal}: only {len(pts)} points (need ≥3)")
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
                    print(f"  {metal}: n={res['n_points']} dig={res['slope']:.4f}x+{res['intercept']:.4f} | "
                          f"print={res['slope_printed']:.4f}x+{res['intercept_printed']:.4f} | "
                          f"dS={res['delta_slope']:.4f} dB={res['delta_intercept']:.4f} R2={res['r2']:.4f} [{res['status']}]")
                    results.append(res)
                    
                    # Store points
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
                            "source_note": f"Digitized from Liu2020 Fig3 {panel}; x-axis linear log[L]"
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
