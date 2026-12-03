#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
liu2020_fig3_digitize_v9.py — D01-A 首图验收：Liu2020 Fig3 数字化 v9
方法：标定坐标轴 → 按印制方程预测 y 位置 → 搜索最近标记 → 验证斜率
"""
import os
import numpy as np
from PIL import Image
from scipy import stats
from scipy.ndimage import label

BASE = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D"
SRC = os.path.join(BASE, "raw", "figure_crops", "_extracted")
OUT = os.path.join(BASE, "analysis", "D01_digitization", "A")

IMG_FILE = "LIU2020_obj221_2032x598.png"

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

PANELS = {
    "p1": (45, 640, 35, 520),
    "p2": (720, 1315, 35, 520),
    "p3": (1395, 1990, 35, 520),
}

CALIB = {
    "p1": {
        "x": [(63, -2.0), (598, -0.8)],
        "y": [(35, 3.5), (520, -1.0)],
    },
    "p2": {
        "x": [(80, -2.2), (595, -0.8)],
        "y": [(35, 4.5), (520, 0.0)],
    },
    "p3": {
        "x": [(80, -2.2), (595, -0.8)],
        "y": [(35, 4.5), (520, 0.5)],
    },
}

# Data x positions
DATA_X = {
    "p1": [-1.95, -1.6, -1.0],
    "p2": [-2.0, -1.6, -1.2, -1.0],
    "p3": [-2.0, -1.6, -1.2, -1.0],
}


def data_to_px(x_data, y_data, panel):
    cfg = CALIB[panel]
    x_pix = np.array([c[0] for c in cfg["x"]], dtype=float)
    x_val = np.array([c[1] for c in cfg["x"]], dtype=float)
    y_pix = np.array([c[0] for c in cfg["y"]], dtype=float)
    y_val = np.array([c[1] for c in cfg["y"]], dtype=float)
    px = float(np.interp(x_data, x_val, x_pix))
    py = float(np.interp(y_data, y_val, y_pix))
    return px, py


def px_to_data(px, py, panel):
    cfg = CALIB[panel]
    x_pix = np.array([c[0] for c in cfg["x"]], dtype=float)
    x_val = np.array([c[1] for c in cfg["x"]], dtype=float)
    y_pix = np.array([c[0] for c in cfg["y"]], dtype=float)
    y_val = np.array([c[1] for c in cfg["y"]], dtype=float)
    x_data = float(np.interp(px, x_pix, x_val))
    y_data = float(np.interp(py, y_pix, y_val))
    return x_data, y_data


def find_marker_near_point(gray, x_pixel, y_pixel, panel, search_radius=15):
    """Find the nearest marker to expected (x, y) in pixel coordinates."""
    x0, x1, y0, y1 = PANELS[panel]
    
    # Extract search region
    panel_img = gray[y0:y1, x0:x1]
    ph, pw = panel_img.shape
    
    # Convert to panel coordinates
    x_panel = x_pixel - x0
    y_panel = y_pixel - y0
    
    # Search window
    x_start = max(0, int(x_panel - search_radius))
    x_end = min(pw, int(x_panel + search_radius))
    y_start = max(0, int(y_panel - search_radius))
    y_end = min(ph, int(y_panel + search_radius))
    
    region = panel_img[y_start:y_end, x_start:x_end]
    dark = region < 128
    labeled, num = label(dark)
    
    best_marker = None
    best_dist = float('inf')
    
    for i in range(1, num + 1):
        ys, xs = np.where(labeled == i)
        if len(ys) < 4 or len(ys) > 100:
            continue
        
        # Check compactness
        h = ys.max() - ys.min() + 1
        w = xs.max() - xs.min() + 1
        if h > 30 or w > 20:
            continue
        if h < 3 or w < 3:
            continue
        
        yc = ys.mean() + y_start + y0
        xc = xs.mean() + x_start + x0
        
        dist = np.sqrt((xc - x_pixel)**2 + (yc - y_pixel)**2)
        if dist < best_dist:
            best_dist = dist
            best_marker = (xc, yc)
    
    return best_marker, best_dist


def extract_curve(gray, panel, metal, x_data_vals):
    """Extract all points for a given metal across x_data_vals."""
    slope, intercept = PRINTED_EQ[panel][metal]
    points = []
    
    for x_val in x_data_vals:
        # Predict y
        y_val = slope * x_val + intercept
        
        # Convert to pixels
        x_px, y_px = data_to_px(x_val, y_val, panel)
        
        # Find marker
        marker, dist = find_marker_near_point(gray, x_px, y_px, panel, search_radius=20)
        
        if marker and dist < 25:
            x_data, y_data = px_to_data(marker[0], marker[1], panel)
            points.append((x_data, y_data, marker[0], marker[1]))
    
    return points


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
    print("Liu2020 Fig3 Digitization v9")
    print("=" * 60)
    
    img_path = os.path.join(SRC, IMG_FILE)
    img = Image.open(img_path).convert('L')
    gray = np.array(img)
    print(f"Image: {gray.shape}")
    
    all_results = {}
    all_points = []
    
    for panel in ["p1", "p2", "p3"]:
        print(f"\n{'='*60}")
        print(f"Panel {panel}")
        print(f"{'='*60}")
        
        results = []
        metals = PRINTED_EQ[panel].keys()
        for metal in metals:
            pts = extract_curve(gray, panel, metal, DATA_X[panel])
            print(f"  {metal}: {len(pts)} points")
            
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
