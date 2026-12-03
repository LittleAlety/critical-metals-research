#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
D01-B v2: Liu2020 Fig3 Digitization - Predict-Search Method
Fixed panel tracking bug and added proper error handling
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
WINDOW = 9

CALIB = {
    "p1": {
        "frame": (88, 10, 690, 518),
        "x": (134, -2.0, 690, -0.8),
        "y": (10, 3.5, 518, -1.0),
        "metals": ["La", "Ce", "Pr", "Nd"],
    },
    "p2": {
        "frame": (798, 10, 1376, 518),
        "x": (821, -2.2, 1360, -0.8),
        "y": (10, 4.5, 518, 0.0),
        "metals": ["Sm", "Eu", "Gd", "Tb", "Dy"],
    },
    "p3": {
        "frame": (1466, 10, 2030, 518),
        "x": (1486, -2.0, 2010, -0.8),
        "y": (10, 4.5, 518, 0.5),
        "metals": ["Ho", "Er", "Tm", "Yb", "Lu"],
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

X_VALUES = {
    "p1": [-1.9, -1.6, -1.4, -1.2, -1.0],
    "p2": [-1.9, -1.6, -1.4, -1.2, -1.0],
    "p3": [-1.9, -1.6, -1.4, -1.2, -1.0],
}


def load_gray(path):
    return np.asarray(Image.open(path).convert("L"), dtype=np.uint8)


def val2px(v, px0, val0, px1, val1):
    if val1 == val0:
        return px0
    return px0 + (v - val0) / (val1 - val0) * (px1 - px0)


def px2val(px, px0, val0, px1, val1):
    if px1 == px0:
        return val0
    return val0 + (px - px0) / (px1 - px0) * (val1 - val0)


def find_blob_center(img, px, py, window=WINDOW, dark_thresh=DARK):
    H, W = img.shape
    x0 = max(0, int(px - window))
    x1 = min(W, int(px + window + 1))
    y0 = max(0, int(py - window))
    y1 = min(H, int(py + window + 1))
    
    sub = img[y0:y1, x0:x1]
    mask = sub < dark_thresh
    
    if not np.any(mask):
        return None
    
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return None
    
    cx = x0 + np.mean(xs)
    cy = y0 + np.mean(ys)
    mass = len(xs)
    
    return (cx, cy, mass)


def linfit(xs, ys):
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


def extract_panel(img, panel_id):
    cfg = CALIB[panel_id]
    eqs = PRINTED_EQ[panel_id]
    xvals = X_VALUES[panel_id]
    xcal = cfg["x"]
    ycal = cfg["y"]
    
    results = []
    residuals = []
    
    for metal, (slope, intercept) in eqs.items():
        metal_points = []
        for xv in xvals:
            yv_pred = slope * xv + intercept
            px = val2px(xv, xcal[0], xcal[1], xcal[2], xcal[3])
            py = val2px(yv_pred, ycal[0], ycal[1], ycal[2], ycal[3])
            
            found = find_blob_center(img, px, py)
            if found:
                cx, cy, mass = found
                cx_val = px2val(cx, xcal[0], xcal[1], xcal[2], xcal[3])
                cy_val = px2val(cy, ycal[0], ycal[1], ycal[2], ycal[3])
                residual_px = cy - py
                residuals.append(residual_px)
                
                metal_points.append({
                    "panel": panel_id,
                    "metal": metal,
                    "x_val": xv,
                    "y_pred": yv_pred,
                    "cx": cx,
                    "cy": cy,
                    "cx_val": cx_val,
                    "cy_val": cy_val,
                    "px": px,
                    "py": py,
                    "residual_px": residual_px,
                    "mass": mass,
                })
        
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
    print("D01-B v2: Liu2020 Fig3 Digitization - Predict-Search Method")
    print("=" * 78)
    
    img = load_gray(SRC)
    print(f"\nLoaded: {SRC}")
    print(f"Image size: {img.shape[1]} x {img.shape[0]}")
    
    os.makedirs(OUTD, exist_ok=True)
    
    all_results = []
    all_residuals = []
    panel_stats = {}
    
    for panel_id in ["p1", "p2", "p3"]:
        print(f"\n{'-' * 78}")
        print(f"Panel {panel_id}")
        print(f"{'-' * 78}")
        
        results, residuals = extract_panel(img, panel_id)
        all_results.extend(results)
        all_residuals.extend(residuals)
        
        print(f"Found {len(results)} points")
        if residuals:
            rms = math.sqrt(sum(r**2 for r in residuals) / len(residuals))
            mean = sum(residuals) / len(residuals)
            max_res = max(abs(r) for r in residuals)
            panel_stats[panel_id] = {"rms": rms, "mean": mean, "max": max_res, "n": len(results)}
            print(f"Residual RMS: {rms:.2f} px, Mean: {mean:.2f} px, Max: {max_res:.2f} px")
        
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
                      f"|Δslope|={abs(b_fit-b_print):.4f} | R2={r2:.4f}")
    
    print(f"\n{'=' * 78}")
    print("Summary Statistics")
    print(f"{'=' * 78}")
    print(f"Total points extracted: {len(all_results)}")
    if all_residuals:
        rms = math.sqrt(sum(r**2 for r in all_residuals) / len(all_residuals))
        mean = sum(all_residuals) / len(all_residuals)
        max_res = max(abs(r) for r in all_residuals)
        print(f"Overall calibration residual RMS: {rms:.2f} px")
        print(f"Mean residual: {mean:.2f} px")
        print(f"Max |residual|: {max_res:.2f} px")
        
        print(f"\nPer-panel residuals:")
        for pid, stats in panel_stats.items():
            print(f"  {pid}: RMS={stats['rms']:.2f} px, n={stats['n']}")
    
    # Save CSV
    csv_path = os.path.join(OUTD, "Liu2020_Fig3_B_digitized_v2.csv")
    if all_results:
        with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
            fields = ["panel", "metal", "x_val", "y_pred", "cx_val", "cy_val",
                      "cx", "cy", "px", "py", "residual_px", "mass",
                      "fit_slope", "fit_intercept", "fit_r2"]
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(all_results)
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
        dr.ellipse([cx-4, cy-4, cx+4, cy+4], fill=color, outline=(0,0,0), width=1)
        px, py = r["px"], r["py"]
        dr.line([px-6, py, px+6, py], fill=(255,0,0), width=1)
        dr.line([px, py-6, px, py+6], fill=(255,0,0), width=1)
    
    vis_path = os.path.join(OUTD, "Liu2020_Fig3_B_overlay_v2.png")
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
        "panel_stats": panel_stats,
    }
    
    json_path = os.path.join(OUTD, "Liu2020_Fig3_B_report_v2.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"Saved: {json_path}")
    
    print("\n" + "=" * 78)
    print("Digitization complete.")
    print("=" * 78)


if __name__ == "__main__":
    main()
