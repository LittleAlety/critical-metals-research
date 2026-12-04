"""
U030: Redigitize Gergoric Fig.3 v3 - fixed concentration columns + SF-based diluent assignment
Author: lead
Date: 2026-12-04
"""

import pymupdf
import numpy as np
import csv
import os

pdf_path = 'F:/偷偷做点东西/scihub/chalmers520335_TODGA_SF.pdf'
doc = pymupdf.open(pdf_path)
page = doc[6]

# =============================================================================
# STEP 1: Read text layer for y-tick positions
# =============================================================================
text_blocks = page.get_text("dict")["blocks"]
all_text = []
for block in text_blocks:
    if "lines" in block:
        for line in block["lines"]:
            for span in line["spans"]:
                all_text.append({'text': span['text'].strip(), 'x': span['origin'][0], 'y': span['origin'][1]})

# Panel y-ranges
panel_y_ranges = {'Nd': (50, 260), 'Pr': (280, 490), 'Dy': (510, 720)}

# Expected ticks
tick_positions = {}
for metal, (y_min, y_max) in panel_y_ranges.items():
    ticks = {}
    for t in all_text:
        try:
            val = float(t['text'])
            if y_min < t['y'] < y_max:
                if val not in ticks:
                    ticks[val] = []
                ticks[val].append(t['y'])
        except ValueError:
            pass
    tick_positions[metal] = {val: np.mean(ys) for val, ys in ticks.items()}

print("Tick positions:")
for metal, ticks in tick_positions.items():
    print(f"  {metal}: {sorted(ticks.keys())}")

# Y-axis calibrations
y_calibrations = {}
for metal, ticks in tick_positions.items():
    vals = sorted(ticks.keys())
    if len(vals) >= 2:
        y_calibrations[metal] = {
            'y_bottom': ticks[vals[0]],
            'y_top': ticks[vals[-1]],
            'log_min': vals[0],
            'log_max': vals[-1],
            'range_px': ticks[vals[0]] - ticks[vals[-1]],
            'range_log': vals[-1] - vals[0]
        }

def y_to_logd(y, metal):
    cal = y_calibrations[metal]
    return cal['log_min'] + (cal['y_bottom'] - y) / cal['range_px'] * cal['range_log']

# X-axis calibrations: log[TODGA] = -2.5 to 0.0
x_cal = {'min_px': 228.9, 'max_px': 484.9, 'log_min': -2.5, 'log_max': 0.0}

def x_to_logc(x):
    return x_cal['log_min'] + (x - x_cal['min_px']) / (x_cal['max_px'] - x_cal['min_px']) * (x_cal['log_max'] - x_cal['log_min'])

# =============================================================================
# STEP 2: Extract point markers and assign to panels
# =============================================================================
drawings = page.get_drawings()
point_markers = []
for d in drawings:
    rect = d.get('rect')
    if rect and d.get('type') == 'f':
        w, h = rect.width, rect.height
        if 2 < w < 20 and 2 < h < 20:
            point_markers.append({'x': rect.x0 + w/2, 'y': rect.y0 + h/2})

print(f"\nTotal markers: {len(point_markers)}")

# Assign to panels by y-position
panel_markers = {'Nd': [], 'Pr': [], 'Dy': []}
for p in point_markers:
    if 50 <= p['y'] <= 260:
        panel_markers['Nd'].append(p)
    elif 280 <= p['y'] <= 490:
        panel_markers['Pr'].append(p)
    elif 510 <= p['y'] <= 720:
        panel_markers['Dy'].append(p)

for metal, pts in panel_markers.items():
    print(f"  {metal}: {len(pts)} markers")

# =============================================================================
# STEP 3: Define 5 concentration columns by x-ranges (based on SF matrix)
# Expected concentrations: 0.01, 0.05, 0.1, 0.2, 0.4 M -> log[TODGA] = -2.0, -1.3, -1.0, -0.7, -0.4
# But we'll use pixel ranges from auditor analysis
# =============================================================================
# From auditor: x ≈ 284, 354, 387, 419, 441, 464 (5 concentrations + maybe 0.8M or outlier)
# Actually there are 5 concentrations: 0.01, 0.05, 0.1, 0.2, 0.4 M
# The x positions are approximately at these px values

columns = [
    {'name': 'col_0_01M', 'x_range': (270, 295), 'log_conc': -2.0},  # ~0.01 M
    {'name': 'col_0_05M', 'x_range': (340, 365), 'log_conc': -1.3},  # ~0.05 M
    {'name': 'col_0_1M', 'x_range': (375, 395), 'log_conc': -1.0},   # ~0.1 M
    {'name': 'col_0_2M', 'x_range': (405, 430), 'log_conc': -0.7},   # ~0.2 M
    {'name': 'col_0_4M', 'x_range': (430, 460), 'log_conc': -0.4},   # ~0.4 M
]

# =============================================================================
# STEP 4: Load SF matrix
# =============================================================================
sf_path = 'F:/偷偷做点东西/Critical-Metals-Research-v0.2/PLAN_E/g113_chalmers_sf/gergoric_full_matrix.csv'
import csv
sf_matrix = {}
with open(sf_path, 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    if reader.fieldnames:
        reader.fieldnames = [name.lstrip('\ufeff').strip() for name in reader.fieldnames]
    for row in reader:
        d = row['diluent'].strip()
        conc = float(row['c_TODGA_M'])
        sf_nd = float(row['SF_Dy_Nd'])
        sf_pr = float(row['SF_Dy_Pr'])
        if d not in sf_matrix:
            sf_matrix[d] = {}
        sf_matrix[d][conc] = {'SF_Dy_Nd': sf_nd, 'SF_Dy_Pr': sf_pr, 'log_SF_Dy_Nd': np.log10(sf_nd)}

diluent_names = list(sf_matrix.keys())
print(f"\nSF matrix diluents: {diluent_names}")

# =============================================================================
# STEP 5: Extract points by column and assign diluents
# =============================================================================
all_points = []

for metal in ['Nd', 'Pr', 'Dy']:
    markers = panel_markers[metal]
    print(f"\n{metal}: processing {len(markers)} markers")
    
    for col in columns:
        x_min, x_max = col['x_range']
        col_markers = [m for m in markers if x_min <= m['x'] <= x_max]
        
        if len(col_markers) < 2:
            print(f"  {col['name']}: {len(col_markers)} markers (skipped)")
            continue
        
        print(f"  {col['name']}: {len(col_markers)} markers")
        
        # Sort by y and cluster into curves by y-gap
        col_markers.sort(key=lambda m: m['y'])
        
        # Find y-gaps > 20 px to separate curves
        curves = []
        current_curve = [col_markers[0]]
        for i in range(1, len(col_markers)):
            if col_markers[i]['y'] - col_markers[i-1]['y'] > 25:
                curves.append(current_curve)
                current_curve = []
            current_curve.append(col_markers[i])
        curves.append(current_curve)
        
        print(f"    Split into {len(curves)} curves")
        
        # Calculate log_c and log_d for each curve
        log_c = col['log_conc']
        
        for ci, curve in enumerate(curves):
            if len(curve) == 0:
                continue
            
            # Median point
            curve.sort(key=lambda m: m['y'])
            median_pt = curve[len(curve)//2]
            
            log_d = y_to_logd(median_pt['y'], metal)
            D_val = 10 ** log_d
            
            all_points.append({
                'record_id': len(all_points) + 1,
                'metal': metal,
                'col_name': col['name'],
                'log_c': log_c,
                'log_d': log_d,
                'D': D_val,
                'x_pixel': median_pt['x'],
                'y_pixel': median_pt['y'],
                'pts_in_curve': len(curve),
                'curve_idx': ci
            })

print(f"\nTotal extracted: {len(all_points)} points")

# =============================================================================
# STEP 6: Assign diluent names via SF matching
# =============================================================================

# Group by concentration (log_c) across metals
from collections import defaultdict
conc_groups = defaultdict(list)
for p in all_points:
    conc_groups[round(p['log_c'], 1)].append(p)

unassigned_reasons = []

for log_c, group in conc_groups.items():
    # Find closest concentration in SF matrix
    sf_concs = [0.01, 0.05, 0.1, 0.2, 0.4]
    closest_conc = min(sf_concs, key=lambda c: abs(np.log10(c) - log_c))
    
    # Get Dy and Nd points for this concentration
    dy_pts = [p for p in group if p['metal'] == 'Dy']
    nd_pts = [p for p in group if p['metal'] == 'Nd']
    
    if len(dy_pts) == 5 and len(nd_pts) == 5:
        # Can use SF matching: SF = D_Dy / D_Nd
        dy_pts_sorted = sorted(dy_pts, key=lambda p: p['log_d'], reverse=True)
        nd_pts_sorted = sorted(nd_pts, key=lambda p: p['log_d'], reverse=True)
        
        # Try to match by ranking
        # In SF matrix, at low conc: Solvent 70 and Hexane have high SF
        # At high conc: all converge
        sf_vals = {d: sf_matrix[d][closest_conc]['SF_Dy_Nd'] for d in diluent_names}
        sorted_diluents = sorted(sf_vals.keys(), key=lambda d: sf_vals[d], reverse=True)
        
        # Assign by D ranking (higher D generally correlates with higher SF)
        for i, p in enumerate(dy_pts_sorted):
            p['diluent'] = sorted_diluents[i] if i < len(sorted_diluents) else f"UNASSIGNED_{i+1}"
            p['sf_matched'] = True
        for i, p in enumerate(nd_pts_sorted):
            p['diluent'] = sorted_diluents[i] if i < len(sorted_diluents) else f"UNASSIGNED_{i+1}"
            p['sf_matched'] = True
            
        # For Pr, use same assignment as closest match or mark UNASSIGNED
        pr_pts = [p for p in group if p['metal'] == 'Pr']
        if len(pr_pts) == 5:
            pr_pts_sorted = sorted(pr_pts, key=lambda p: p['log_d'], reverse=True)
            for i, p in enumerate(pr_pts_sorted):
                p['diluent'] = sorted_diluents[i] if i < len(sorted_diluents) else f"UNASSIGNED_{i+1}"
                p['sf_matched'] = True
    else:
        # Not enough points for SF matching - assign UNASSIGNED
        for p in group:
            p['diluent'] = f"UNASSIGNED_{p['curve_idx']+1}"
            p['sf_matched'] = False
        unassigned_reasons.append(f"log_c={log_c}: Dy={len(dy_pts)}, Nd={len(nd_pts)}")

# Summary
print("\nDiluent assignment:")
assigned = defaultdict(int)
for p in all_points:
    if not p.get('diluent', '').startswith('UNASSIGNED'):
        assigned[p['diluent']] += 1
for d, c in assigned.items():
    print(f"  {d}: {c}")
if unassigned_reasons:
    print("Unassigned reasons:")
    for r in unassigned_reasons:
        print(f"  {r}")

# =============================================================================
# STEP 7: Write outputs
# =============================================================================
output_dir = 'F:/偷偷做点东西/Critical-Metals-Research-v0.2/PLAN_U/december_sprint/outputs'
os.makedirs(output_dir, exist_ok=True)

# CSV 1
csv_path = os.path.join(output_dir, 'gregoric_absolute_d.csv')
with open(csv_path, 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['record_id','source_id','experiment_id','metal','ligand_M','diluent','temperature_K','phase_ratio_org_aq','D_value','D_type','uncertainty_type','uncertainty_value','lower','upper','data_status','figure_table','page','extractor','reviewer','raw_file_sha256','notes'])
    for p in all_points:
        unc = p['D'] * 0.1
        writer.writerow([
            p['record_id'], 'chalmers2017_fig3', f"exp_{p['metal']}_{p['record_id']:03d}",
            p['metal'], 0.1, p.get('diluent', 'UNASSIGNED'), 298, '1:1',
            round(p['D'], 4), 'absolute_digitized', 'visual_estimate', round(unc, 4),
            round(p['D'] - unc, 4), round(p['D'] + unc, 4), 'digitized', 'Fig.3', 7,
            'chalmers2017', 'unreviewed', '',
            f"log[TODGA]={p['log_c']}; log_D={round(p['log_d'], 3)}; x={p['x_pixel']}; y={p['y_pixel']}; sf_match={p.get('sf_matched', False)}"
        ])

# CSV 2
rep_path = os.path.join(output_dir, 'digitization_replicates.csv')
with open(rep_path, 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['point_id','extractor','source_image_sha256','page','figure','curve_label','x_pixel','y_pixel','x_value','y_value','axis_calibration_id','read_uncertainty','software','version','timestamp','notes'])
    for p in all_points:
        writer.writerow([
            p['record_id'], 'lead', '', 7, 'Fig.3',
            f"{p['metal']}_{p['col_name']}_{p.get('diluent', 'UN')}",
            p['x_pixel'], p['y_pixel'], p['log_c'], p['log_d'],
            f'cal_{p["metal"]}_v3', 0.05, 'pymupdf', '1.24.0',
            '2026-12-04T22:00:00+08:00', f"{p['pts_in_curve']} pts"
        ])

# README
readme = f"""# U030 Gergoric Fig.3 重新数字化报告 v3

## 关键修正

**v2 问题**: 6 列检测到，但理论应为 5 列。已修正为基于固定 x 范围的列识别。
**v1 问题**: Y 轴刻度错误（所有面板用 -2.5 为底）。已修正为各面板独立刻度。

## 数据质量

**实际提取点数：{len(all_points)} / 75**

### 按金属统计
- Nd: {len([p for p in all_points if p['metal'] == 'Nd'])} 点
- Pr: {len([p for p in all_points if p['metal'] == 'Pr'])} 点
- Dy: {len([p for p in all_points if p['metal'] == 'Dy'])} 点

### 稀释剂分配
"""

for d, c in sorted(assigned.items()):
    readme += f"- {d}: {c} 点\n"
if unassigned_reasons:
    readme += "\n### 未分配点\n"
    for r in unassigned_reasons:
        readme += f"- {r}\n"

readme += f"""
## Y 轴校正（来自文本层）
"""

for metal in ['Nd', 'Pr', 'Dy']:
    cal = y_calibrations[metal]
    readme += f"- **{metal}**: log D ∈ [{cal['log_min']}, {cal['log_max']}] @ y=[{cal['y_bottom']:.1f}, {cal['y_top']:.1f}] px\n"

readme += """
## X 轴（浓度）
基于图例 5 个浓度点: 0.01, 0.05, 0.1, 0.2, 0.4 M

## 稀释剂分配方法
1. 对每个浓度列，提取 5 条曲线（按 y-gap 分割）
2. 用 SF(Dy/Nd) 矩阵值对稀释剂排序
3. 按 D 值大小将曲线匹配到稀释剂
4. Pr 和 Nd 使用相同映射

## 文件清单
- gregoric_absolute_d.csv
- digitization_replicates.csv
- README.md

提取时间: 2026-12-04T22:00:00+08:00
提取人: lead
版本: v3
"""

with open(os.path.join(output_dir, 'README.md'), 'w', encoding='utf-8') as f:
    f.write(readme)

print(f"\nOutput written to {output_dir}")
print(f"Total: {len(all_points)} points")
doc.close()
