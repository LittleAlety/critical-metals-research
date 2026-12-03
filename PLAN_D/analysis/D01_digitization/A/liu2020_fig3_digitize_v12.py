#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
liu2020_fig3_digitize_v12.py — D01-A 首图验收：Liu2020 Fig3 数字化 v12
方法：逐列提取暗像素 → 聚类为标记 → 按 y 排序分配 → 验证斜率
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

# Data x positions
DATA_X = {
    "p1": [-1.95, -1.6, -1.0],
    "p2": [-2.0, -1.6, -1.2, -1.0],
    "p3": [-2.0, -1.6, -1.2, -1.0],
}


def extract_markers_from_column(gray, x_pixel, x_width=10, y_min=100, y_max=None):
    """Extract marker y-positions from a vertical column of pixels."""
    H, W = gray.shape
    if y_max is None:
        y_max = H - 100
    
    x_start = max(0, x_pixel - x_width // 2)
    x_end = min(W, x_pixel + x_width // 2)
    
    # Extract column strip
    strip = gray[y_min:y_max, x_start:x_end]
    
    # Find dark pixels
    dark = strip < 128
    
    # Sum across x to get y density
    y_density = dark.sum(axis=1)
    
    # Find peaks in y density
    from scipy.signal import find_peaks
    peaks, props = find_peaks(y_density, height=3, distance=20)
    
    markers = []
    for peak in peaks:
        y_center = peak + y_min
        markers.append(y_center)
    
    return markers


def fit_curve(pts, panel, metal):
    if len(pts) < 3:
        return None
    
    x = np.array([p[0] for p in pts])
    y = np.array([p[1] for p in pts])
    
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
    print("Liu2020 Fig3 Digitization v12")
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
        print(f"Image: {W}x{H}")
        
        # Collect all points for each metal
        all_pts = {m: [] for m in PRINTED_EQ[panel].keys()}
        
        for x_data in DATA_X[panel]:
            # Convert x_data to pixel position (approximate)
            if panel == "p1":
                x_px = int(80 + (x_data - (-2.0)) / 1.2 * (W - 160))
            elif panel == "p2":
                x_px = int(80 + (x_data - (-2.2)) / 1.4 * (W - 160))
            else:
                x_px = int(80 + (x_data - (-2.2)) / 1.4 * (W - 160))
            
            print(f"\n  x_data={x_data} (x_px≈{x_px}):")
            
            # Extract markers at this x
            markers = extract_markers_from_column(gray, x_px, x_width=15, y_min=150, y_max=H-150)
            print(f"    Found {len(markers)} markers at y={markers[:10]}")
            
            # Convert y to data coords
            if panel == "p1":
                y_data_vals = [3.5 - (y - 80) / 1000 * 4.5 for y in markers]
            elif panel == "p2":
                y_data_vals = [4.5 - (y - 70) / 1010 * 4.5 for y in markers]
            else:
                y_data_vals = [4.5 - (y - 70) / 1005 * 4.5 for y in markers]
            
            # Sort by y (descending = top to bottom)
            sorted_indices = np.argsort(-np.array(y_data_vals))
            metals = list(PRINTED_EQ[panel].keys())
            
            # Assign top N markers to metals in order
            n_assign = min(len(markers), len(metals))
            for i in range(n_assign):
                idx = sorted_indices[i]
                metal = metals[i]
                y_px = markers[idx]
                y_data = y_data_vals[idx]
                all_pts[metal].append((x_data, y_data, x_px, y_px))
                print(f"      {metal}: y_data={y_data:.2f}")
        
        # Fit curves
        results = []
        for metal, pts in all_pts.items():
            print(f"\n  {metal}: {len(pts)} points")
            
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
