#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
liu2020_fig3_digitize_v2.py — D01-A 首图验收：Liu2020 Fig3 数字化
"""
import os
import sys
import csv
import numpy as np
from PIL import Image, ImageDraw
from scipy import stats

SRC = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D\raw\figure_crops\_extracted"
OUT = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D\analysis\D01_digitization\A"
IMG_FILE = "LIU2020_obj221_2032x598.png"

PANELS = {
    "p1": {"x0": 45, "x1": 640, "y0": 35, "y1": 520},
    "p2": {"x0": 720, "x1": 1315, "y0": 35, "y1": 520},
    "p3": {"x0": 1395, "x1": 1990, "y0": 35, "y1": 520},
}

CALIB = {
    "p1": {
        "x": [(108, -2.0), (508, -0.8)],
        "y": [(520, -1.0), (35, 3.5)],
        "metals": ["La", "Ce", "Pr", "Nd"],
    },
    "p2": {
        "x": [(783, -2.2), (1183, -0.8)],
        "y": [(520, 0.0), (35, 4.5)],
        "metals": ["Sm", "Eu", "Gd", "Tb", "Dy"],
    },
    "p3": {
        "x": [(1458, -2.2), (1858, -0.8)],
        "y": [(520, 0.5), (35, 4.5)],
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

DARK_THRESH = 128


def load_gray(path):
    img = Image.open(path).convert('L')
    return np.array(img)


def pixel_to_data(px, py, panel):
    cfg = CALIB[panel]
    x_pix = np.array([p[0] for p in cfg["x"]])
    x_val = np.array([p[1] for p in cfg["x"]])
    y_pix = np.array([p[0] for p in cfg["y"]])
    y_val = np.array([p[1] for p in cfg["y"]])
    x_data = np.interp(px, x_pix, x_val)
    y_data = np.interp(py, y_pix, y_val)
    return x_data, y_data


def detect_markers_simple(img_gray, panel):
    cfg = PANELS[panel]
    x0, x1, y0, y1 = cfg["x0"], cfg["x1"], cfg["y0"], cfg["y1"]
    panel_img = img_gray[y0:y1, x0:x1]
    H, W = panel_img.shape
    
    dark = panel_img < DARK_THRESH
    
    # Exclude equation zones
    EXCLUDE = {
        "p1": [(400, 80, 630, 280)],
        "p2": [(850, 50, 1300, 300)],
        "p3": [(1520, 50, 1970, 350)],
    }
    for (ex0, ey0, ex1, ey1) in EXCLUDE.get(panel, []):
        ex0 = max(0, ex0 - x0)
        ex1 = min(W, ex1 - x0)
        ey0 = max(0, ey0 - y0)
        ey1 = min(H, ey1 - y0)
        dark[ey0:ey1, ex0:ex1] = False
    
    # Exclude frame
    dark[:15, :] = False
    dark[-15:, :] = False
    dark[:, :15] = False
    dark[:, -15:] = False
    
    # Find connected components of dark pixels
    from scipy import ndimage
    labeled, num = ndimage.label(dark)
    
    markers = []
    for i in range(1, num + 1):
        coords = np.column_stack(np.where(labeled == i))
        if len(coords) < 10:  # Too small
            continue
        if len(coords) > 500:  # Too large (likely line)
            continue
        # Centroid
        cy, cx = coords.mean(axis=0)
        # Check if it's roughly square/circular (aspect ratio check)
        dy, dx = coords.max(axis=0) - coords.min(axis=0)
        if dx < 3 or dy < 3:
            continue
        aspect = max(dx, dy) / min(dx, dy) if min(dx, dy) > 0 else 999
        if aspect > 4:  # Elongated (line)
            continue
        
        markers.append((int(cx) + x0, int(cy) + y0))
    
    return markers


def cluster_points(markers, panel):
    cfg = CALIB[panel]
    metals = cfg["metals"]
    
    # Convert to data coords
    data_pts = []
    for px, py in markers:
        x, y = pixel_to_data(px, py, panel)
        data_pts.append((x, y))
    
    # For each metal, find points near its printed line
    result = {m: [] for m in metals}
    
    for x, y in data_pts:
        best_metal = None
        best_dist = float('inf')
        
        for metal in metals:
            slope, intercept = PRINTED_EQ[panel][metal]
            y_line = slope * x + intercept
            dist = abs(y - y_line)
            
            # Check if point is within reasonable distance AND x range of data
            if dist < best_dist and dist < 0.8:
                best_dist = dist
                best_metal = metal
        
        if best_metal:
            result[best_metal].append((x, y))
    
    return result


def main():
    print("Liu2020 Fig3 Digitization v2")
    print("=" * 60)
    
    img_path = os.path.join(SRC, IMG_FILE)
    img_gray = load_gray(img_path)
    img_rgb = np.array(Image.open(img_path).convert('RGB'))
    
    print(f"Image: {img_gray.shape}")
    
    for panel in ["p1", "p2", "p3"]:
        print(f"\n{panel}:")
        
        # Detect markers
        markers = detect_markers_simple(img_gray, panel)
        print(f"  Detected {len(markers)} markers")
        
        # Cluster by metal
        clustered = cluster_points(markers, panel)
        
        for metal, pts in clustered.items():
            if len(pts) < 3:
                print(f"  {metal}: {len(pts)} points")
                continue
            
            x = [p[0] for p in pts]
            y = [p[1] for p in pts]
            
            slope, intercept, r, pval, se = stats.linregress(x, y)
            r2 = r ** 2
            
            ps, pb = PRINTED_EQ[panel][metal]
            print(f"  {metal}: dig={slope:.4f}x+{intercept:.4f} | "
                  f"print={ps:.4f}x+{pb:.4f} | "
                  f"dSlope={abs(slope-ps):.4f} dInt={abs(intercept-pb):.4f} R2={r2:.4f}")


if __name__ == "__main__":
    main()
