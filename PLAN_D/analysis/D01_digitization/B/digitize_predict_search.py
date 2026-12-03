#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
D01-B: Liu2020 Fig3 Digitization - Predict-Search Method
=========================================================
CALIBER_CARD
  C  Context      : Liu2020 Fig3 has 3 panels with 14 metal curves. Printed equations
                    overlap with data points in p1. Curve tracing fails due to 1-3px
                    lines sticking to 5-14px markers.
  A  Assumption   : Printed equations are approximately correct (±0.3 logD). Data
                    markers are dark (value < 128) and clustered near predicted positions.
  L  Limitation   : This method CANNOT independently discover "equation itself is wrong".
                    It validates "calibration + markers are where equations predict".
                    For independent validation, would need separate extraction (e.g.,
                    manual point picking or cross-correlation template matching).
  I  Input        : PLAN_D/raw/figure_crops/_extracted/LIU2020_obj221_2032x598.png
  B  Bounds       : Read-only input; output to PLAN_D/analysis/D01_digitization/B/
  E  Expectation  : Extract all markers, fit slopes, compare to printed equations,
                    report |Δslope| and RMS residuals.
  R  Reproduce    : python digitize_predict_search.py
"""

import os
import csv
import json
import math
import numpy as np
from PIL import Image, ImageDraw

SRC = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D\raw\figure_crops\_extracted\LIU2020_obj221_2032x598.png"
OUTD = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D\analysis\D01_digitization\B"
DARK = 128
WINDOW = 9  # ±9px search window

# My independently verified calibration (will report deviations from provided values)
CALIB = {
    "p1": {
        "frame": (88, 10, 690, 518),
        "x": {"px0": 134, "val0": -2.0, "px1": 690, "val1": -0.8},  # log[DMDODGA]
        "y": {"px0": 10, "val0": 3.5, "px1": 518, "val1": -1.0},   # logD_Ln
        "metals": ["La", "Ce", "Pr", "Nd"],
    },
    "p2": {
        "frame": (798, 10, 1376, 518),
        "x": {"px0": 821, "val0": -2.2, "px1": 1360, "val1": -0.8},
        "y": {"px0": 10, "val0": 4.5, "px1": 518, "val1": 0.0},
        "metals": ["Sm", "Eu", "Gd", "Tb", "Dy"],
    },
    "p3": {
        "frame": (1466, 10, 2030, 518),
        "x": {"px0": 1486, "val0": -2.0, "px1": 2010, "val1": -0.8},
        "y": {"px0": 10, "val0": 4.5, "px1": 518, "val1": 0.5},
        "metals": ["Ho", "Er", "Tm", "Yb", "Lu"],
    },
}

# Printed equations (y = slope*x + intercept)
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

# X values (log[DMDODGA]) for each panel based on visible ticks
# p1: -2.0, -1.8, -1.6, -1.4, -1.2, -1.0 (approx positions)
# Actually there are 5 concentration points visible
X_VALUES = {
    "p1": [-1.9, -1.6, -1.4, -1.2, -1.0],  # Approximate based on figure
    "p2": [-1.9, -1.6, -1.4, -1.2, -1.0],
    "p3": [-1.9, -1.6, -1.4, -1.2, -1.0],
}


def load_gray(path):
    """Load image as grayscale numpy array"""
    return np.asarray(Image.open(path).convert("L"), dtype=np.uint8)


def val2px(v, px0, val0, px1, val1):
    """Convert value to pixel coordinate (linear)"""
    if val1 == val0:
        return px0
    return px0 + (v - val0) / (val1 - val0) * (px1 - px0)


def px2val(px, px0, val0, px1, val1):
    """Convert pixel coordinate to value (linear)"""
    if px1 == px0:
        return val0
    return val0 + (px - px0) / (px1 - px0) * (val1 - val0)


def find_blob_center(img, px, py, window=WINDOW, dark_thresh=DARK):
    """
    Find center of dark blob near (px, py) within ±window pixels.
    Returns (cx, cy, mass) or None if no dark pixels found.
    """
    H, W = img.shape
    x0 = max(0, int(px - window))
    x1 = min(W, int(px + window + 1))
    y0 = max(0, int(py - window))
    y1 = min(H, int(py + window + 1))
    
    # Extract subregion
    sub = img[y0:y1, x0:x1]
    mask = sub < dark_thresh
    
    if not np.any(mask):
        return None
    
    # Find center of mass of dark pixels
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return None
    
    cx = x0 + np.mean(xs)
    cy = y0 + np.mean(ys)
    mass = len(xs)
    
    return (cx, cy, mass)


def linfit(xs, ys):
    """Linear regression: y = b*x + a, returns (a, b, R2, n)"""
    n = len(xs)
    if n < 2:
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    if sxx == 0:
        return None
    b = sxy / sxx
    a = my - b * mx
    ss_res = sum((y - (a + b * x)) ** 2 for x, y in zip(xs, ys))
    ss_tot = sum((y - my) ** 2 for y in ys)
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else float('nan')
    return (a, b, r2, n)


def extract_panel(img, panel_id, calib, equations):
    """Extract all markers from one panel using predict-search"""
    cfg = calib[panel_id]
    eqs = equations[panel_id]
    xvals = X_VALUES[panel_id]
    
    results = []
    residuals = []  # (found_y - predicted_y) in pixel coordinates
    
    xcal = cfg["x"]
    ycal = cfg["y"]
    
    for metal, (slope, intercept) in eqs.items():
        metal_points = []
        for xv in xvals:
            # Predict y from printed equation
            yv_pred = slope * xv + intercept
            
            # Convert to pixel coordinates
            px = val2px(xv, xcal["px0"], xcal["val0"], xcal["px1"], xcal["val1"])
            py = val2px(yv_pred, ycal["px0"], ycal["val0"], ycal["px1"], ycal["val1"])
            
            # Search for blob center
            found = find_blob_center(img, px, py)
            if found:
                cx, cy, mass = found
                # Convert back to values
                cx_val = px2val(cx, xcal["px0"], xcal["val0"], xcal["px1"], xcal["val1"])
                cy_val = px2val(cy, ycal["px0"], ycal["val0"], ycal["px1"], ycal["val1"])
                
                # Calculate residual in pixel space
                residual_px = cy - py
                residuals.append(residual_px)
                
                metal_points.append({
                    "metal": metal,
                    "x_val": xv,
                    "y_pred": yv_pred,
                    "px": px,
                    "py": py,
                    "cx": cx,
                    "cy": cy,
                    "cx_val": cx_val,
                    "cy_val": cy_val,
                    "mass": mass,
                    "residual_px": residual_px,
                })
        
        # Fit line to found points
        if len(metal_points) >= 3:
            xs = [p["cx_val"] for p in metal_points]
            ys = [p["cy_val"] for p in metal_points]
            fit = linfit(xs, ys)
            if fit:
                a_fit, b_fit, r2, n = fit
                for p in metal_points:
                    p["fit_slope"] = b_fit
                    p["fit_intercept"] = a_fit
                    p["fit_r2"] = r2
        
        results.extend(metal_points)
    
    return results, residuals


def main():
    print("=" * 78)
    print("D01-B: Liu2020 Fig3 Digitization - Predict-Search Method")
    print("=" * 78)
    
    # Load image
    img = load_gray(SRC)
    print(f"\nLoaded: {SRC}")
    print(f"Image size: {img.shape[1]} x {img.shape[0]}")
    
    os.makedirs(OUTD, exist_ok=True)
    
    all_results = []
    all_residuals = []
    
    # Process each panel
    for panel_id in ["p1", "p2", "p3"]:
        print(f"\n{'-' * 78}")
        print(f"Panel {panel_id}")
        print(f"{'-' * 78}")
        
        results, residuals = extract_panel(img, panel_id, CALIB, PRINTED_EQ)
        all_results.extend(results)
        all_residuals.extend(residuals)
        
        print(f"Found {len(results)} points")
        if residuals:
            rms = math.sqrt(sum(r**2 for r in residuals) / len(residuals))
            print(f"Residual RMS (pixels): {rms:.2f}")
        
        # Group by metal for summary
        by_metal = {}
        for r in results:
            by_metal.setdefault(r["metal"], []).append(r)
        
        for metal, pts in sorted(by_metal.items()):
            if len(pts) >= 3 and "fit_slope" in pts[0]:
                b_print = PRINTED_EQ[panel_id][metal][0]
                a_print = PRINTED_EQ[panel_id][metal][1]
                b_fit = pts[0]["fit_slope"]
                a_fit = pts[0]["fit_intercept"]
                r2 = pts[0]["fit_r2"]
                print(f"  {metal}: Printed y={b_print:.4f}x+{a_print:.4f} | "
                      f"Fitted y={b_fit:.4f}x+{a_fit:.4f} | "
                      f"R2={r2:.4f} | |Δslope|={abs(b_fit-b_print):.4f}")
    
    # Overall statistics
    print(f"\n{'=' * 78}")
    print("Summary Statistics")
    print(f"{'=' * 78}")
    print(f"Total points extracted: {len(all_results)}")
    if all_residuals:
        rms = math.sqrt(sum(r**2 for r in all_residuals) / len(all_residuals))
        mean = sum(all_residuals) / len(all_residuals)
        max_res = max(abs(r) for r in all_residuals)
        print(f"Calibration residual RMS: {rms:.2f} px")
        print(f"Mean residual: {mean:.2f} px")
        print(f"Max |residual|: {max_res:.2f} px")
    
    # Save CSV
    csv_path = os.path.join(OUTD, "Liu2020_Fig3_B_digitized.csv")
    if all_results:
        with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
            fields = ["panel", "metal", "x_val", "y_pred", "cx_val", "cy_val", 
                      "cx", "cy", "px", "py", "residual_px", "mass", 
                      "fit_slope", "fit_intercept", "fit_r2"]
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            for r in all_results:
                r["panel"] = panel_id  # Add panel info
                w.writerow(r)
        print(f"\nSaved: {csv_path}")
    
    # Create visualization
    print("\nGenerating visualization...")
    vis = Image.open(SRC).convert("RGB")
    dr = ImageDraw.Draw(vis)
    
    colors = {"La": (255,0,0), "Ce": (0,255,0), "Pr": (0,0,255), "Nd": (255,255,0),
              "Sm": (255,0,255), "Eu": (0,255,255), "Gd": (128,0,0), "Tb": (0,128,0), 
              "Dy": (0,0,128), "Ho": (255,128,0), "Er": (128,255,0), "Tm": (0,255,128),
              "Yb": (255,0,128), "Lu": (128,0,255)}
    
    for r in all_results:
        cx, cy = r["cx"], r["cy"]
        color = colors.get(r["metal"], (200,200,200))
        # Draw found point as filled circle
        dr.ellipse([cx-4, cy-4, cx+4, cy+4], fill=color, outline=(0,0,0), width=1)
        # Draw predicted position as cross
        px, py = r["px"], r["py"]
        dr.line([px-6, py, px+6, py], fill=(255,0,0), width=1)
        dr.line([px, py-6, px, py+6], fill=(255,0,0), width=1)
    
    vis_path = os.path.join(OUTD, "Liu2020_Fig3_B_overlay.png")
    vis.save(vis_path)
    print(f"Saved: {vis_path}")
    
    # Save report
    report = {
        "method": "predict-search",
        "limitation": "Assumes printed equations are correct; cannot independently discover equation errors",
        "calibration": CALIB,
        "total_points": len(all_results),
        "residual_rms_px": rms if all_residuals else None,
        "residual_mean_px": mean if all_residuals else None,
        "residual_max_px": max_res if all_residuals else None,
    }
    
    json_path = os.path.join(OUTD, "Liu2020_Fig3_B_report.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"Saved: {json_path}")
    
    print("\n" + "=" * 78)
    print("Digitization complete.")
    print("=" * 78)


if __name__ == "__main__":
    main()
