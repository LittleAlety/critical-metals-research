#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
generate_visualization.py — Generate overlay visualization for Liu2020 Fig3
"""
import os
import csv
from PIL import Image, ImageDraw

BASE = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D"
SRC = os.path.join(BASE, "raw", "figure_crops", "_extracted")
OUT = os.path.join(BASE, "analysis", "D01_digitization", "A")

IMG_FILE = "LIU2020_obj221_2032x598.png"

# Load original image
img = Image.open(os.path.join(SRC, IMG_FILE)).convert('RGB')
draw = ImageDraw.Draw(img)

# Load digitized points
points = []
with open(os.path.join(OUT, "liu2020_fig3_points.csv"), "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        points.append(row)

# Draw points
colors = {
    "La": (255, 0, 0), "Ce": (0, 255, 0), "Pr": (0, 0, 255), "Nd": (255, 255, 0),
    "Sm": (255, 0, 255), "Eu": (0, 255, 255), "Gd": (128, 128, 0), "Tb": (128, 0, 128),
    "Dy": (0, 128, 128), "Ho": (128, 128, 128), "Er": (64, 64, 64), "Tm": (192, 192, 192),
    "Yb": (255, 128, 0), "Lu": (128, 255, 0),
}

for pt in points:
    try:
        x = float(pt["x_px"])
        y = float(pt["y_px"])
    except (KeyError, ValueError):
        continue
    metal = pt.get("series", "")
    color = colors.get(metal, (255, 255, 255))
    
    # Draw circle
    r = 8
    draw.ellipse([x-r, y-r, x+r, y+r], fill=color, outline="white", width=2)

# Save visualization
vis_path = os.path.join(OUT, "liu2020_fig3_visualization.png")
img.save(vis_path)
print(f"Saved visualization to {vis_path}")

# Also create a zoomed version for p3 to show inseparable Ho/Tm
# p3 region: x=1466-2030, y=10-518
p3_crop = img.crop((1466, 10, 2030, 518))
p3_path = os.path.join(OUT, "liu2020_fig3_p3_zoom.png")
p3_crop.save(p3_path)
print(f"Saved p3 zoom to {p3_path}")
