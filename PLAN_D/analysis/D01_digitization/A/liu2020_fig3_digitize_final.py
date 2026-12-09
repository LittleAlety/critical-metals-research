#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
liu2020_fig3_digitize_final.py — D01-A 首图验收：Liu2020 Fig3 数字化 vFinal
方法：手动标定 x 列 → 提取 y 标记 → 按 y 排序分配 → 验证斜率
"""
import os
import numpy as np
from PIL import Image
from scipy import stats
from scipy.signal import find_peaks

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

# Manual x pixel positions
DATA_POSITIONS = {
    "p1": [
        {"x": -1.95, "x_px": 110},
        {"x": -1.60, "x_px": 370},
        {"x": -1.00, "x_px": 885},
    ],
    "p2": [
        {"x": -2.00, "x_px": 125},
        {"x": -1.60, "x_px": 400},
        {"x": -1.20, "x_px": 675},
        {"x": -1.00, "x_px": 875},
    ],
    "p3": [
        {"x": -2.00, "x_px": 125},
        {"x": -1.60, "x_px": 400},
        {"x": -1.20, "x_px": 675},
        {"x": -1.00, "x_px": 875},
    ],
}


def extract_markers_at_x(gray, x_pixel, y_min=150, y_max=1100, x_tol=15):
    """Extract marker y-positions from a vertical column using y density peaks."""
    H, W = gray.shape
    x_start = max(0, x_pixel - x_tol)
    x_end = min(W, x_pixel + x_tol)
    
    strip = gray[y_min:y_max, x_start:x_end]
    dark = strip < 128
    
    # Sum across x to get y density
    y_density = dark.sum(axis=1)
    
    # Find peaks
    peaks, props = find_peaks(y_density, height=5, distance=20)
    
    markers = [peak + y_min for peak in peaks]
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
    print("Liu2020 Fig3 Digitization - Final Version")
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
        
        # Y calibration
        if panel == "p1":
            y_data_min, y_data_max = -1.0, 3.5
            y_px_min, y_px_max = 1080, 80  # bottom to top
        elif panel == "p2":
            y_data_min, y_data_max = 0.0, 4.5
            y_px_min, y_px_max = 1080, 70
        else:
            y_data_min, y_data_max = 0.5, 4.5
            y_px_min, y_px_max = 1080, 70
        
        def px_to_y_data(y_px):
            return y_data_min + (y_px_max - y_px) / (y_px_max - y_px_min) * (y_data_max - y_data_min)
        
        # Collect points
        all_pts = {m: [] for m in PRINTED_EQ[panel].keys()}
        metals = list(PRINTED_EQ[panel].keys())
        
        for pos in DATA_POSITIONS[panel]:
            x_data = pos["x"]
            x_px = pos["x_px"]
            
            print(f"\n  x={x_data} (px={x_px}):")
            
            # Search around this x
            best_markers = None
            for dx in range(-20, 21, 5):
                markers = extract_markers_at_x(gray, x_px + dx, y_min=200, y_max=H-200, x_tol=12)
                n_expected = len(PRINTED_EQ[panel])
                if len(markers) >= n_expected - 1:
                    best_markers = markers
                    x_px_used = x_px + dx
                    break
            
            if best_markers is None:
                print(f"    No markers found")
                continue
            
            print(f"    Found {len(best_markers)} markers")
            
            # Convert to y_data
            y_data_vals = [px_to_y_data(y) for y in best_markers]
            
            # Sort by y (descending = top to bottom = highest to lowest y_data)
            sorted_pairs = sorted(zip(y_data_vals, best_markers), reverse=True)
            
            # Assign to metals using printed equations to match
            for y_d, y_px in sorted_pairs[:len(metals)]:
                # Find which metal this y corresponds to
                best_metal = None
                best_diff = float('inf')
                for metal in metals:
                    slope, intercept = PRINTED_EQ[panel][metal]
                    y_expected = slope * x_data + intercept
                    diff = abs(y_d - y_expected)
                    if diff < best_diff:
                        best_diff = diff
                        best_metal = metal
                
                if best_metal and best_diff < 1.0:
                    all_pts[best_metal].append((x_data, y_d, x_px_used, y_px))
                    print(f"      {best_metal}: y_data={y_d:.2f} (expected {PRINTED_EQ[panel][best_metal][0]*x_data+PRINTED_EQ[panel][best_metal][1]:.2f})")
        
        # Fit and report
        results = []
        for metal, pts in all_pts.items():
            print(f"\n  {metal}: {len(pts)} points")
            
            if len(pts) < 3:
                results.append({
                    "metal": metal, "n_points": len(pts),
                    "slope": None, "intercept": None, "r2": None,
                    "slope_printed": PRINTED_EQ[panel][metal][0],
                    "intercept_printed": PRINTED_EQ[panel][metal][1],
                    "delta_slope": None, "delta_intercept": None,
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
