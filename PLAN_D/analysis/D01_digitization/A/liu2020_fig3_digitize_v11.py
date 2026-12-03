#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
liu2020_fig3_digitize_v11.py — D01-A 首图验收：Liu2020 Fig3 数字化 v11
方法：扫描 x 列 → 提取全部 y 标记 → 按 y 顺序分配 → 验证斜率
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

# X calibration from tick marks
X_CALIB = {
    "p1": (519, 921, -2.0, -0.8),  # (px_min, px_max, val_min, val_max)
    "p2": (80, 595, -2.2, -0.8),
    "p3": (80, 595, -2.2, -0.8),
}

# Y calibration
Y_CALIB = {
    "p1": (80, 1080, 3.5, -1.0),  # (px_min, px_max, val_min, val_max)
    "p2": (70, 1080, 4.5, 0.0),
    "p3": (70, 1080, 4.5, 0.5),
}

# Data x positions (log[L])
DATA_X = {
    "p1": [-1.95, -1.6, -1.0],
    "p2": [-2.0, -1.6, -1.2, -1.0],
    "p3": [-2.0, -1.6, -1.2, -1.0],
}


def data_to_px(x_data, panel, img_w):
    """Convert x data to x pixel."""
    px_min, px_max, val_min, val_max = X_CALIB[panel]
    x_px = px_min + (x_data - val_min) / (val_max - val_min) * (px_max - px_min)
    return x_px


def px_to_data(px, py, panel, img_w, img_h):
    """Convert pixel coords to data coords."""
    px_min, px_max, val_min, val_max = X_CALIB[panel]
    x = val_min + (px - px_min) / (px_max - px_min) * (val_max - val_min)
    
    py_min, py_max, y_val_min, y_val_max = Y_CALIB[panel]
    y = y_val_min + (py - py_min) / (py_max - py_min) * (y_val_max - y_val_min)
    return x, y


def extract_all_markers_at_x(gray, x_px, x_tol=12):
    """Extract all markers at given x position."""
    H, W = gray.shape
    x_start = max(0, int(x_px - x_tol))
    x_end = min(W, int(x_px + x_tol))
    
    strip = gray[:, x_start:x_end]
    dark = strip < 128
    labeled, num = label(dark)
    
    markers = []
    for i in range(1, num + 1):
        ys, xs = np.where(labeled == i)
        if len(ys) < 4 or len(ys) > 150:
            continue
        
        h = ys.max() - ys.min() + 1
        w = xs.max() - xs.min() + 1
        if h > 40 or w > 25:
            continue
        
        yc = ys.mean()
        markers.append(yc)
    
    return markers


def assign_to_metals(markers, panel, x_data):
    """Assign markers to metals based on y ordering."""
    if panel == "p1":
        metals = ["Nd", "Pr", "Ce", "La"]  # Top to bottom (highest y to lowest y)
    elif panel == "p2":
        metals = ["Dy", "Tb", "Gd", "Eu", "Sm"]
    else:
        metals = ["Lu", "Yb", "Tm", "Er", "Ho"]
    
    assignments = {m: [] for m in metals}
    
    # Sort markers by y (descending - highest y is top of plot)
    markers_sorted = sorted(markers, reverse=True)
    
    # Assign to metals
    for i, yc in enumerate(markers_sorted):
        if i < len(metals):
            assignments[metals[i]].append((x_data, yc))
    
    return assignments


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
    print("Liu2020 Fig3 Digitization v11")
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
        
        # Collect all assignments
        all_assignments = {m: [] for m in PRINTED_EQ[panel].keys()}
        
        for x_data in DATA_X[panel]:
            x_px = data_to_px(x_data, panel, W)
            print(f"  x={x_data} (px={x_px:.1f})")
            
            # Search around this x
            best_markers = []
            for dx in range(-15, 16, 3):
                markers = extract_all_markers_at_x(gray, x_px + dx, x_tol=12)
                if len(markers) >= len(PRINTED_EQ[panel]):
                    best_markers = markers
                    x_px = x_px + dx
                    break
            
            if best_markers:
                print(f"    Found {len(best_markers)} markers")
                
                # Convert to data y
                data_markers = []
                for yc in best_markers:
                    x_data_actual, y_data = px_to_data(x_px, yc, panel, W, H)
                    data_markers.append(y_data)
                
                # Assign to metals
                assignments = assign_to_metals(data_markers, panel, x_data)
                for metal, pts in assignments.items():
                    all_assignments[metal].extend(pts)
                    print(f"    {metal}: {len(pts)} points")
            else:
                print(f"    No markers found")
        
        # Fit curves
        results = []
        for metal, pts in all_assignments.items():
            print(f"  {metal}: total {len(pts)} points")
            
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
                    
                    for x, y in pts:
                        # Get pixel coords
                        x_px = data_to_px(x, panel, W)
                        px_min, px_max, val_min, val_max = X_CALIB[panel]
                        py_min, py_max, y_val_min, y_val_max = Y_CALIB[panel]
                        y_px = py_min + (y - y_val_min) / (y_val_max - y_val_min) * (py_max - py_min)
                        
                        all_points.append({
                            "fig_id": "Liu2020_Fig3",
                            "panel": panel,
                            "series": metal,
                            "x": round(x, 4),
                            "y": round(y, 4),
                            "x_px": round(x_px, 1),
                            "y_px": round(y_px, 1),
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
