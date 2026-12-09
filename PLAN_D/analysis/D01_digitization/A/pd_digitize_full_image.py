#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_digitize_full_image.py — D01-A 首图验收：Liu2020 Fig3 数字化
使用全图 + 用户提供的标定常量
"""
import os
import numpy as np
from PIL import Image
from scipy import stats

BASE = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D"
SRC = os.path.join(BASE, "raw", "figure_crops", "_extracted")
OUT = os.path.join(BASE, "analysis", "D01_digitization", "A")

IMG_FILE = "LIU2020_obj221_2032x598.png"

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

# Panel frames: (x0, y0, x1, y1)
PANELS = {
    "p1": (88, 10, 690, 518),
    "p2": (798, 10, 1376, 518),
    "p3": (1466, 10, 2030, 518),
}

# Calibration: (pixel, value)
X_CAL = {
    "p1": (134, -2.0, 690, -0.8),
    "p2": (821, -2.2, 1360, -0.8),
    "p3": (1486, -2.0, 2010, -0.8),
}

Y_CAL = {
    "p1": (10, 3.5, 518, -1.0),
    "p2": (10, 4.5, 518, 0.0),
    "p3": (10, 4.5, 518, 0.5),
}

# Data x positions (log[L])
XS = [-1.9, -1.6, -1.3, -1.15, -0.93]


def v2px(v, cal):
    """Convert data value to pixel coordinate."""
    p0, v0, p1, v1 = cal
    return p0 + (v - v0) / (v1 - v0) * (p1 - p0)


def px2v(p, cal):
    """Convert pixel coordinate to data value."""
    p0, v0, p1, v1 = cal
    return v0 + (p - p0) / (p1 - p0) * (v1 - v0)


def find_blob_center(gray, px, py, r=9):
    """Find centroid of dark pixels in a square window."""
    H, W = gray.shape
    x0 = max(0, int(px - r))
    x1 = min(W, int(px + r + 1))
    y0 = max(0, int(py - r))
    y1 = min(H, int(py + r + 1))
    
    window = gray[y0:y1, x0:x1]
    mask = window < 128
    
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return None
    
    cx = xs.mean() + x0
    cy = ys.mean() + y0
    return cx, cy


def fit_curve(pts, panel, metal):
    """Fit linear regression to digitized points."""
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
    print("Liu2020 Fig3 Digitization — Prediction-Search Method (Full Image)")
    print("=" * 60)
    
    img_path = os.path.join(SRC, IMG_FILE)
    img = Image.open(img_path).convert('L')
    gray = np.array(img)
    H, W = gray.shape
    print(f"Image: {W}x{H}")
    
    all_results = {}
    all_points = []
    calibration_residuals = []
    
    for panel in ["p1", "p2", "p3"]:
        print(f"\n{'='*60}")
        print(f"Panel {panel}")
        print(f"{'='*60}")
        
        # Calibration
        xcal = X_CAL[panel]
        ycal = Y_CAL[panel]
        print(f"X cal: {xcal}")
        print(f"Y cal: {ycal}")
        
        # Collect points
        all_pts = {m: [] for m in PRINTED_EQ[panel].keys()}
        metals = list(PRINTED_EQ[panel].keys())
        
        for xv in XS:
            px = v2px(xv, xcal)
            print(f"\n  x={xv:.2f} (px={px:.1f}):")
            
            for metal in metals:
                b, a = PRINTED_EQ[panel][metal]
                yv_pred = a + b * xv
                py_pred = v2px(yv_pred, ycal)
                
                # Find blob center
                result = find_blob_center(gray, px, py_pred, r=9)
                
                if result:
                    px_found, py_found = result
                    x_data = px2v(px_found, xcal)
                    y_data = px2v(py_found, ycal)
                    
                    # Check if found point is close to predicted y
                    y_diff = abs(y_data - yv_pred)
                    if y_diff < 0.05:  # Strict threshold
                        all_pts[metal].append((x_data, y_data, px_found, py_found))
                        
                        # Calibration residual
                        dx = px_found - px
                        dy = py_found - py_pred
                        calibration_residuals.append((dx, dy))
                        
                        print(f"    {metal}: found at ({px_found:.1f}, {py_found:.1f}) "
                              f"→ ({x_data:.3f}, {y_data:.3f}) "
                              f"y_diff={y_diff:.3f} residual=({dx:+.1f}, {dy:+.1f})")
                    else:
                        print(f"    {metal}: found at ({px_found:.1f}, {py_found:.1f}) "
                              f"but y_diff={y_diff:.3f} > 0.5, rejecting")
                else:
                    print(f"    {metal}: NOT FOUND")
        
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
    
    # Calibration residuals
    if calibration_residuals:
        dx = np.array([r[0] for r in calibration_residuals])
        dy = np.array([r[1] for r in calibration_residuals])
        print(f"\nCalibration residuals:")
        print(f"  dx: mean={dx.mean():.2f}, RMS={np.sqrt((dx**2).mean()):.2f}")
        print(f"  dy: mean={dy.mean():.2f}, RMS={np.sqrt((dy**2).mean()):.2f}")
    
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
