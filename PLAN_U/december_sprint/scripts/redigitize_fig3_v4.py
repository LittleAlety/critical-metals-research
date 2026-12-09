"""
U030: Redigitize Gergoric Fig.3 v4 - fixed columns + D-ranking diluent assignment
Author: lead
Date: 2026-12-04
"""

import pymupdf
import numpy as np
import csv
import os
from collections import defaultdict

pdf_path = 'F:/偷偷做点东西/scihub/chalmers520335_TODGA_SF.pdf'
doc = pymupdf.open(pdf_path)
page = doc[6]

# =============================================================================
# STEP 1: Text layer y-tick calibration (same as v3)
# =============================================================================
text_blocks = page.get_text("dict")["blocks"]
all_text = []
for block in text_blocks:
    if "lines" in block:
        for line in block["lines"]:
            for span in line["spans"]:
                all_text.append({'text': span['text'].strip(), 'x': span['origin'][0], 'y': span['origin'][1]})

panel_y_ranges = {'Nd': (50, 260), 'Pr': (280, 490), 'Dy': (510, 720)}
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

# X-axis: log[TODGA] = -2.5 to 0.0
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

print(f"Total markers: {len(point_markers)}")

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
# STEP 3: Fixed concentration columns
# 5 concentrations: 0.01, 0.05, 0.1, 0.2, 0.4 M
# log[TODGA] = -2.0, -1.3, -1.0, -0.7, -0.4
# =============================================================================
columns = [
    {'name': '0_01M', 'log_conc': -2.0},
    {'name': '0_05M', 'log_conc': -1.3},
    {'name': '0_1M',  'log_conc': -1.0},
    {'name': '0_2M',  'log_conc': -0.7},
    {'name': '0_4M',  'log_conc': -0.4},
]

# x-ranges for each concentration (from auditor's x_clusters)
x_ranges = {
    -2.0: (270, 295),   # 0.01 M -> x≈284
    -1.3: (340, 365),   # 0.05 M -> x≈354
    -1.0: (375, 400),   # 0.1 M  -> x≈387
    -0.7: (400, 430),   # 0.2 M  -> x≈416
    -0.4: (430, 460),   # 0.4 M  -> x≈443
}

# =============================================================================
# STEP 4: Load SF matrix
# =============================================================================
sf_path = 'F:/偷偷做点东西/Critical-Metals-Research-v0.2/PLAN_E/g113_chalmers_sf/gergoric_full_matrix.csv'
sf_matrix = {}
with open(sf_path, 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    if reader.fieldnames:
        reader.fieldnames = [name.lstrip('\ufeff').strip() for name in reader.fieldnames]
    for row in reader:
        d = row['diluent'].strip()
        conc = float(row['c_TODGA_M'])
        sf_dy_nd = float(row['SF_Dy_Nd'])
        sf_dy_pr = float(row['SF_Dy_Pr'])
        if d not in sf_matrix:
            sf_matrix[d] = {}
        sf_matrix[d][conc] = {
            'SF_Dy_Nd': sf_dy_nd,
            'SF_Dy_Pr': sf_dy_pr,
            'log_SF_Dy_Nd': np.log10(sf_dy_nd) if sf_dy_nd > 0 else -999,
            'log_SF_Dy_Pr': np.log10(sf_dy_pr) if sf_dy_pr > 0 else -999
        }

diluent_names = list(sf_matrix.keys())
print(f"\nDiluents: {diluent_names}")

# =============================================================================
# STEP 5: Extract points
# =============================================================================
all_points = []

for metal in ['Nd', 'Pr', 'Dy']:
    markers = panel_markers[metal]
    
    for col in columns:
        log_c = col['log_conc']
        x_min, x_max = x_ranges[log_c]
        
        col_markers = [m for m in markers if x_min <= m['x'] <= x_max]
        
        if len(col_markers) < 1:
            continue
        
        # Sort by y (top to bottom = high D to low D)
        col_markers.sort(key=lambda m: m['y'])
        
        print(f"{metal} {col['name']}: {len(col_markers)} markers at x={[round(m['x'],1) for m in col_markers]}")
        
        # Take up to 5 points (one per diluent)
        # If more than 5, take median 5 (avoiding outliers)
        if len(col_markers) > 5:
            # Keep 5 most central points
            mid = len(col_markers) // 2
            col_markers = col_markers[max(0, mid-2):mid+3]
        
        for i, m in enumerate(col_markers):
            log_d = y_to_logd(m['y'], metal)
            D_val = 10 ** log_d
            
            all_points.append({
                'record_id': len(all_points) + 1,
                'metal': metal,
                'col_name': col['name'],
                'log_c': log_c,
                'log_d': log_d,
                'D': D_val,
                'x_pixel': m['x'],
                'y_pixel': m['y'],
                'pts_in_col': len(col_markers),
                'curve_idx': i
            })

print(f"\nTotal extracted: {len(all_points)}")
for metal in ['Nd', 'Pr', 'Dy']:
    pts = [p for p in all_points if p['metal'] == metal]
    print(f"  {metal}: {len(pts)}")

# =============================================================================
# STEP 6: Assign diluent names by D-value ranking vs SF matrix
# =============================================================================

# For each concentration, sort curves by D descending (high D = top of chart)
# Match to diluents sorted by SF descending

for log_c in [-2.0, -1.3, -1.0, -0.7, -0.4]:
    # Get points for this concentration
    pts = [p for p in all_points if p['log_c'] == log_c]
    if not pts:
        continue
    
    # Group by metal
    dy_pts = [p for p in pts if p['metal'] == 'Dy']
    nd_pts = [p for p in pts if p['metal'] == 'Nd']
    pr_pts = [p for p in pts if p['metal'] == 'Pr']
    
    # Get SF ranking from matrix at this concentration
    sf_concs = [0.01, 0.05, 0.1, 0.2, 0.4]
    closest_conc = min(sf_concs, key=lambda c: abs(np.log10(c) - log_c))
    
    sf_vals = {d: sf_matrix[d][closest_conc]['SF_Dy_Nd'] for d in diluent_names}
    sf_ranked = sorted(diluent_names, key=lambda d: sf_vals[d], reverse=True)
    
    # Assign by D ranking within each metal
    for pts_list in [dy_pts, nd_pts, pr_pts]:
        if len(pts_list) == 5:
            # Sort by D descending
            pts_sorted = sorted(pts_list, key=lambda p: p['D'], reverse=True)
            for i, p in enumerate(pts_sorted):
                p['diluent'] = sf_ranked[i]
                p['diluent_method'] = 'SF_rank_match'
        else:
            for p in pts_list:
                p['diluent'] = f"UNASSIGNED_{p['curve_idx']+1}"
                p['diluent_method'] = f'count_{len(pts_list)}'

# Summary
print("\nAssignment summary:")
assigned = defaultdict(int)
for p in all_points:
    d = p.get('diluent', 'UNKNOWN')
    if not d.startswith('UNASSIGNED'):
        assigned[d] += 1
for d, c in sorted(assigned.items()):
    print(f"  {d}: {c}")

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
            p['record_id'], 'chalmers2017_fig3',
            f"exp_{p['metal']}_{p['record_id']:03d}",
            p['metal'], 0.1, p.get('diluent', 'UNASSIGNED'),
            298, '1:1', round(p['D'], 4), 'absolute_digitized',
            'visual_estimate', round(unc, 4), round(p['D'] - unc, 4), round(p['D'] + unc, 4),
            'digitized', 'Fig.3', 7, 'chalmers2017', 'unreviewed', '',
            f"log[TODGA]={p['log_c']}; log_D={round(p['log_d'], 3)}; x={p['x_pixel']}; y={p['y_pixel']}; method={p.get('diluent_method', '')}"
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
            f'cal_{p["metal"]}_v4', 0.05, 'pymupdf', '1.24.0',
            '2026-12-04T22:00:00+08:00', f"{p['pts_in_col']} pts"
        ])

# README
readme = f"""# U030 Gergoric Fig.3 重新数字化报告 v4

## 关键修正

1. **Y 轴刻度**: 各面板独立校正（Nd: -2.5→4.5, Pr: -1.5→3.5, Dy: 0.0→3.5）
2. **X 列识别**: 基于固定 x 范围的 5 个浓度列，而非直方图聚类
3. **稀释剂分配**: 基于 D 值大小排序匹配 SF 矩阵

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

readme += f"""
## Y 轴校正（来自文本层）
"""

for metal in ['Nd', 'Pr', 'Dy']:
    cal = y_calibrations[metal]
    readme += f"- **{metal}**: log D ∈ [{cal['log_min']}, {cal['log_max']}] @ y=[{cal['y_bottom']:.1f}, {cal['y_top']:.1f}] px ({cal['range_px']:.1f}px / {cal['range_log']} units = {cal['range_px']/cal['range_log']:.2f} px/unit)\n"

readme += """
## X 轴
基于图例 5 个浓度点: 0.01, 0.05, 0.1, 0.2, 0.4 M

## 稀释剂分配方法
1. 对每个 (metal, concentration)，取最多 5 个点
2. 按 D 值降序排列
3. 按 SF(Dy/Nd) 矩阵值降序排列稀释剂
4. 按排名一一对应

## 文件清单
- gregoric_absolute_d.csv
- digitization_replicates.csv
- README.md

提取时间: 2026-12-04T22:00:00+08:00
提取人: lead
版本: v4
"""

with open(os.path.join(output_dir, 'README.md'), 'w', encoding='utf-8') as f:
    f.write(readme)

print(f"\nOutput: {output_dir}")
print(f"Total: {len(all_points)} points")
doc.close()
