#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
liu2020_fig3_digitize_v5.py — D01-A 首图验收：Liu2020 Fig3 数字化 v5
方法：标定坐标轴 → 固定 x 列 → 检测全部 y 标记 → 按印制方程分配归属
"""
import os
import numpy as np
from PIL import Image
from scipy import stats
from scipy.ndimage import label, center_of_mass
from scipy.signal import find_peaks

BASE = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D"
SRC = os.path.join(BASE, "raw", "figure_crops", "_panels")
OUT = os.path.join(BASE, "analysis", "D01_digitization", "A")

PANEL_FILES = {
    "p1": "Liu2020_Fig3_p1.png",
    "p2": "Liu2020_Fig3_p2.png",
    "p3": "Liu2020_Fig3_p3.png",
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

# Exclusion zones (x0, y0, x1, y1) in panel-crop coordinates
EXCLUDE = {
    "p1": [(400, 80, 1354, 300)],
    "p2": [(850, 50, 1356, 300)],
    "p3": [(1000, 50, 1354, 350)],
}


def calibrate_axes(gray, panel):
    """Auto-calibrate axes using tick marks."""
    H, W = gray.shape
    
    # Find x-axis ticks (bottom of plot)
    bottom = gray[-80:, :]
    dark_bottom = bottom < 128
    col_density = dark_bottom.sum(axis=0)
    x_peaks, _ = find_peaks(col_density, height=3, distance=10)
    
    # Find y-axis ticks (left of plot)
    left = gray[:, :60]
    dark_left = left < 128
    row_density = dark_left.sum(axis=1)
    y_peaks, _ = find_peaks(row_density, height=3, distance=10)
    
    print(f"  x-tick pixels: {x_peaks[:10]}...")
    print(f"  y-tick pixels: {y_peaks[:10]}...")
    
    # For this figure, we know the axis ranges from the printed equations
    # p1: x=-2.0 to -0.8, y=-1.0 to 3.5
    # p2: x=-2.2 to -0.8, y=0.0 to 4.5
    # p3: x=-2.2 to -0.8, y=0.5 to 4.5
    
    axis_ranges = {
        "p1": {"x": (-2.0, -0.8), "y": (-1.0, 3.5)},
        "p2": {"x": (-2.2, -0.8), "y": (0.0, 4.5)},
        "p3": {"x": (-2.2, -0.8), "y": (0.5, 4.5)},
    }
    
    xr = axis_ranges[panel]["x"]
    yr = axis_ranges[panel]["y"]
    
    # Use the leftmost and rightmost ticks for x calibration
    if len(x_peaks) >= 2:
        x_pix = np.array([x_peaks[0], x_peaks[-1]], dtype=float)
        x_val = np.array([xr[0], xr[1]], dtype=float)
    else:
        # Fallback: use full width
        x_pix = np.array([80, W - 80], dtype=float)
        x_val = np.array([xr[0], xr[1]], dtype=float)
    
    # Use top and bottom ticks for y calibration
    if len(y_peaks) >= 2:
        y_pix = np.array([y_peaks[0], y_peaks[-1]], dtype=float)
        y_val = np.array([yr[0], yr[1]], dtype=float)
    else:
        y_pix = np.array([80, H - 80], dtype=float)
        y_val = np.array([yr[0], yr[1]], dtype=float)
    
    return x_pix, x_val, y_pix, y_val


def px_to_data(px, py, x_pix, x_val, y_pix, y_val):
    x_data = float(np.interp(px, x_pix, x_val))
    y_data = float(np.interp(py, y_pix, y_val))
    return x_data, y_data


def find_markers_in_column(gray, x_center, x_tol=15, y_margin=50):
    """Find all marker centroids near a vertical x-column."""
    H, W = gray.shape
    x0 = max(0, int(x_center - x_tol))
    x1 = min(W, int(x_center + x_tol))
    
    strip = gray[:, x0:x1]
    dark = strip < 128
    
    structure = [[1,1,1],[1,1,1],[1,1,1]]
    labeled, num = label(dark, structure)
    
    markers = []
    for i in range(1, num + 1):
        ys, xs = np.where(labeled == i)
        if len(ys) < 3:
            continue
        h = ys.max() - ys.min() + 1
        w = xs.max() - xs.min() + 1
        if h > 35 or w > 18:
            continue
        cx = xs.mean() + x0
        cy = ys.mean()
        markers.append((cx, cy))
    
    return markers


def assign_markers(markers, panel, x_pix, x_val, y_pix, y_val):
    """Assign markers to metals using printed equations."""
    metals = list(PRINTED_EQ[panel].keys())
    assignments = {m: [] for m in metals}
    
    for px, py in markers:
        x, y = px_to_data(px, py, x_pix, x_val, y_pix, y_val)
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
    print("Liu2020 Fig3 Digitization v5")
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
        
        # Calibrate axes
        x_pix, x_val, y_pix, y_val = calibrate_axes(gray, panel)
        print(f"  X calib: {list(zip(x_pix, x_val))}")
        print(f"  Y calib: {list(zip(y_pix, y_val))}")
        
        # Apply exclusion mask
        mask = np.ones_like(gray, dtype=bool)
        for (ex0, ey0, ex1, ey1) in EXCLUDE.get(panel, []):
            ex0 = max(0, ex0)
            ex1 = min(gray.shape[1], ex1)
            ey0 = max(0, ey0)
            ey1 = min(gray.shape[0], ey1)
            mask[ey0:ey1, ex0:ex1] = False
        
        gray_masked = gray.copy()
        gray_masked[~mask] = 255
        
        # Expected x-data positions (in panel crop pixels)
        # We'll find these by looking for dark pixel density peaks in the upper half
        upper = gray_masked[:int(H*0.8), :]
        dark_upper = upper < 128
        col_density = dark_upper.sum(axis=0)
        
        # Find x columns with marker density
        x_peaks, _ = find_peaks(col_density, height=20, distance=30)
        print(f"  Data column candidates: {x_peaks[:15]}")
        
        # We expect 3-4 data columns per panel
        # Filter: must be in the plot area (not too close to edges)
        plot_x_min = 80
        plot_x_max = W - 80
        data_cols = [x for x in x_peaks if plot_x_min < x < plot_x_max]
        print(f"  Filtered data columns: {data_cols}")
        
        # Find markers at each data column
        all_markers = []
        for xc in data_cols:
            markers = find_markers_in_column(gray_masked, xc, x_tol=12)
            all_markers.extend(markers)
            print(f"  x≈{xc}: found {len(markers)} markers")
        
        # Assign to metals
        assignments = assign_markers(all_markers, panel, x_pix, x_val, y_pix, y_val)
        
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
