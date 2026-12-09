import json

# From extract_ticks.py output - x-axis ticks for each panel
# Format: (value, x_pixel_center)
# Nd panel x-axis (y≈235)
nd_x_ticks = [
    (-2.5, (213.71 + 226.15) / 2),
    (-2.0, (277.89 + 290.34) / 2),
    (-1.5, (328.56 + 341.01) / 2),
    (-1.0, (379.23 + 391.68) / 2),
    (-0.5, (429.90 + 442.35) / 2),
    (0.0, (481.74 + 491.77) / 2),
]

# Pr panel x-axis (y≈452)
pr_x_ticks = [
    (-2.5, (228.90 + 241.35) / 2),
    (-2.0, (279.85 + 292.29) / 2),
    (-1.5, (330.79 + 343.23) / 2),
    (-1.0, (381.73 + 394.18) / 2),
    (-0.5, (432.73 + 445.18) / 2),
    (0.0, (484.91 + 494.93) / 2),
]

# Dy panel x-axis (y≈671)
dy_x_ticks = [
    (-2.5, (228.67 + 241.12) / 2),
    (-2.0, (277.20 + 289.65) / 2),
    (-1.5, (325.73 + 338.18) / 2),
    (-1.0, (374.26 + 386.71) / 2),
    (-0.5, (422.73 + 435.18) / 2),
    (0.0, (472.44 + 482.47) / 2),
]

# Y-axis ticks for each panel
# Nd panel (x≈216)
nd_y_ticks = [
    (4.5, 71.34),
    (3.5, 93.27),
    (2.5, 115.25),
    (1.5, 137.24),
    (0.5, 159.22),
    (-0.5, 181.21),
    (-1.5, 203.14),
    (-2.5, 225.12),
]

# Pr panel (x≈217)
pr_y_ticks = [
    (3.5, 289.55),
    (3.0, 304.81),
    (2.5, 320.01),
    (2.0, 335.26),
    (1.5, 350.52),
    (1.0, 365.71),
    (0.5, 380.97),
    (0.0, 396.22),
    (-0.5, 411.42),
    (-1.0, 426.68),
    (-1.5, 441.87),
]

# Dy panel (x≈217)
dy_y_ticks = [
    (3.5, 500.06),
    (3.0, 523.17),
    (2.5, 546.27),
    (2.0, 569.32),
    (1.5, 592.43),
    (1.0, 615.48),
    (0.5, 638.58),
    (0.0, 661.63),
]

def linear_regression(ticks):
    """Fit y = a + b*value, return (a, b, residuals)"""
    n = len(ticks)
    sum_x = sum(v for v, y in ticks)
    sum_y = sum(y for v, y in ticks)
    sum_xy = sum(v * y for v, y in ticks)
    sum_x2 = sum(v * v for v, y in ticks)
    
    b = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x * sum_x)
    a = (sum_y - b * sum_x) / n
    
    residuals = []
    for v, y in ticks:
        y_pred = a + b * v
        residuals.append((v, y, y_pred, y - y_pred))
    
    return a, b, residuals

print("=== X-AXIS CALIBRATION VERIFICATION ===")
print("\nND panel x-ticks:")
for val, x in nd_x_ticks:
    print(f"  log[TODGA]={val:5.1f} → x_px={x:.2f}")
a, b, res = linear_regression(nd_x_ticks)
print(f"  Fit: x_px = {a:.2f} + {b:.2f} * log[TODGA]")
print(f"  → log[TODGA] = (x_px - {a:.2f}) / {b:.2f}")
print(f"  Residuals (pixels):")
for val, y, y_pred, resid in res:
    print(f"    log={val:5.1f}: actual={y:.2f}, pred={y_pred:.2f}, resid={resid:.3f}")

print("\nPR panel x-ticks:")
for val, x in pr_x_ticks:
    print(f"  log[TODGA]={val:5.1f} → x_px={x:.2f}")
a, b, res = linear_regression(pr_x_ticks)
print(f"  Fit: x_px = {a:.2f} + {b:.2f} * log[TODGA]")
print(f"  → log[TODGA] = (x_px - {a:.2f}) / {b:.2f}")
print(f"  Residuals (pixels):")
for val, y, y_pred, resid in res:
    print(f"    log={val:5.1f}: actual={y:.2f}, pred={y_pred:.2f}, resid={resid:.3f}")

print("\nDY panel x-ticks:")
for val, x in dy_x_ticks:
    print(f"  log[TODGA]={val:5.1f} → x_px={x:.2f}")
a, b, res = linear_regression(dy_x_ticks)
print(f"  Fit: x_px = {a:.2f} + {b:.2f} * log[TODGA]")
print(f"  → log[TODGA] = (x_px - {a:.2f}) / {b:.2f}")
print(f"  Residuals (pixels):")
for val, y, y_pred, resid in res:
    print(f"    log={val:5.1f}: actual={y:.2f}, pred={y_pred:.2f}, resid={resid:.3f}")

print("\n=== Y-AXIS CALIBRATION VERIFICATION ===")
print("\nND panel y-ticks:")
for val, y in nd_y_ticks:
    print(f"  log D={val:5.1f} → y_px={y:.2f}")
a, b, res = linear_regression(nd_y_ticks)
print(f"  Fit: y_px = {a:.2f} + {b:.2f} * log D  (scale={b:.3f} px per log unit)")
print(f"  → log D = (y_px - {a:.2f}) / {b:.2f}")
print(f"  Residuals (pixels):")
for val, y, y_pred, resid in res:
    print(f"    log={val:5.1f}: actual={y:.2f}, pred={y_pred:.2f}, resid={resid:.3f}")

print("\nPR panel y-ticks:")
for val, y in pr_y_ticks:
    print(f"  log D={val:5.1f} → y_px={y:.2f}")
a, b, res = linear_regression(pr_y_ticks)
print(f"  Fit: y_px = {a:.2f} + {b:.2f} * log D  (scale={b:.3f} px per log unit)")
print(f"  → log D = (y_px - {a:.2f}) / {b:.2f}")
print(f"  Residuals (pixels):")
for val, y, y_pred, resid in res:
    print(f"    log={val:5.1f}: actual={y:.2f}, pred={y_pred:.2f}, resid={resid:.3f}")

print("\nDY panel y-ticks:")
for val, y in dy_y_ticks:
    print(f"  log D={val:5.1f} → y_px={y:.2f}")
a, b, res = linear_regression(dy_y_ticks)
print(f"  Fit: y_px = {a:.2f} + {b:.2f} * log D  (scale={b:.3f} px per log unit)")
print(f"  → log D = (y_px - {a:.2f}) / {b:.2f}")
print(f"  Residuals (pixels):")
for val, y, y_pred, resid in res:
    print(f"    log={val:5.1f}: actual={y:.2f}, pred={y_pred:.2f}, resid={resid:.3f}")

print("\n=== SUMMARY ===")
print("X-axis: log[TODGA] with ticks -2.5,-2.0,-1.5,-1.0,-0.5,0.0")
print("Y-axis: log D with panel-specific scales")
print("Nd y-scale: ~22.0 px/log unit")
print("Pr y-scale: ~15.2 px/log unit")
print("Dy y-scale: ~23.1 px/log unit")
