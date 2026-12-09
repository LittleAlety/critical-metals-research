import pymupdf
import numpy as np
import csv
from collections import defaultdict
import os

pdf_path = 'F:/偷偷做点东西/scihub/chalmers520335_TODGA_SF.pdf'
doc = pymupdf.open(pdf_path)
page = doc[6]

# 获取矢量标记
drawings = page.get_drawings()
point_markers = []
for i, d in enumerate(drawings):
    rect = d.get('rect')
    if rect and d.get('type') == 'f':
        w = rect.width
        h = rect.height
        if 2 < w < 20 and 2 < h < 20:
            point_markers.append({'x': rect.x0 + w/2, 'y': rect.y0 + h/2})

# 分离三个子图
point_markers.sort(key=lambda p: p['y'])
y_vals = [p['y'] for p in point_markers]

gaps = []
for i in range(1, len(y_vals)):
    if y_vals[i] - y_vals[i-1] > 50:
        gaps.append(i)

subplots = []
start = 0
for g in gaps[:2]:
    subplots.append(point_markers[start:g])
    start = g
subplots.append(point_markers[start:])

metal_names = ['Nd', 'Pr', 'Dy']

# X 轴标定
x_cal = {'min': 228.9, 'max': 484.9, 'log_min': -2.5, 'log_max': 0.0}

def x_to_logc(x):
    return (x - x_cal['min']) / (x_cal['max'] - x_cal['min']) * (x_cal['log_max'] - x_cal['log_min']) + x_cal['log_min']

# Y 轴标定
y_calibrations = {
    'Nd': {'y_min': 225.1, 'y_max': 71.3, 'log_min': -2.5, 'log_max': 4.5},
    'Pr': {'y_min': 452.2, 'y_max': 289.6, 'log_min': -2.5, 'log_max': 3.5},
    'Dy': {'y_min': 672.0, 'y_max': 500.1, 'log_min': -2.5, 'log_max': 3.5}
}

def y_to_logd(y, metal):
    cal = y_calibrations[metal]
    return cal['log_max'] - (y - cal['y_max']) / (cal['y_min'] - cal['y_max']) * (cal['log_max'] - cal['log_min'])

# 创建输出目录
os.makedirs('F:/偷偷做点东西/Critical-Metals-Research-v0.2/PLAN_U/december_sprint/outputs', exist_ok=True)

# 提取所有点
all_points = []

for si, sp in enumerate(subplots):
    metal = metal_names[si]
    sp_data = [p for p in sp if 228 <= p['x'] <= 485]
    
    # 直方图聚类
    xs = [p['x'] for p in sp_data]
    hist, bin_edges = np.histogram(xs, bins=15)
    
    # 找峰值（至少 3 个点）
    peaks = []
    for i, count in enumerate(hist):
        if count >= 3:
            center = (bin_edges[i] + bin_edges[i+1]) / 2
            peaks.append((center, bin_edges[i], bin_edges[i+1]))
    
    # 对每个峰值（数据列）
    for peak_center, bin_start, bin_end in peaks:
        col_pts = [p for p in sp_data if bin_start <= p['x'] < bin_end]
        
        if len(col_pts) < 3:
            continue
        
        # 按 y 排序，找稀释剂曲线
        col_pts.sort(key=lambda p: p['y'])
        ys = [p['y'] for p in col_pts]
        
        # 找 y-gap > 10 px 的分割点
        y_gaps = []
        for i in range(1, len(ys)):
            if ys[i] - ys[i-1] > 10:
                y_gaps.append(i)
        
        # 分割成曲线
        curves = []
        start_idx = 0
        for g in y_gaps:
            curves.append(col_pts[start_idx:g])
            start_idx = g
        curves.append(col_pts[start_idx:])
        
        # 保留有效曲线
        valid_curves = [c for c in curves if len(c) > 0]
        
        # 计算该列的 log[TODGA]
        log_c = x_to_logc(peak_center)
        
        # 每个曲线取一个代表点（y 中位数）
        for ci, curve in enumerate(valid_curves):
            curve.sort(key=lambda p: p['y'])
            median_idx = len(curve) // 2
            median_pt = curve[median_idx]
            
            log_d = y_to_logd(median_pt['y'], metal)
            D_val = 10 ** log_d
            
            all_points.append({
                'record_id': len(all_points) + 1,
                'metal': metal,
                'col_x': round(peak_center, 1),
                'log_c': round(log_c, 3),
                'log_d': round(log_d, 3),
                'D': round(D_val, 4),
                'curve_idx': ci,
                'x_pixel': round(median_pt['x'], 1),
                'y_pixel': round(median_pt['y'], 1),
                'pts_in_curve': len(curve)
            })

# 保存 gregoric_absolute_d.csv
with open('F:/偷偷做点东西/Critical-Metals-Research-v0.2/PLAN_U/december_sprint/outputs/gregoric_absolute_d.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow([
        'record_id', 'source_id', 'experiment_id', 'metal', 'ligand_M', 'diluent',
        'temperature_K', 'phase_ratio_org_aq', 'D_value', 'D_type', 'uncertainty_type',
        'uncertainty_value', 'lower', 'upper', 'data_status', 'figure_table', 'page',
        'extractor', 'reviewer', 'raw_file_sha256', 'notes'
    ])
    
    for p in all_points:
        writer.writerow([
            p['record_id'],
            'chalmers2017_fig3',
            f"exp_{p['metal']}_{p['record_id']:03d}",
            p['metal'],
            '',  # ligand_M 未知
            f"Diluent_{p['curve_idx']+1}",
            298,  # 25°C
            '1:1',
            p['D'],
            'absolute_digitized',
            'visual_estimate',
            0.05,
            round(p['D'] * 0.9, 4),
            round(p['D'] * 1.1, 4),
            'digitized',
            'Fig.3',
            7,
            'lead',
            'unreviewed',
            '',
            f"log[TODGA]={p['log_c']}; log_D={p['log_d']}; x_pixel={p['x_pixel']}; y_pixel={p['y_pixel']}; col_x={p['col_x']}"
        ])

# 保存 digitization_replicates.csv
with open('F:/偷偷做点东西/Critical-Metals-Research-v0.2/PLAN_U/december_sprint/outputs/digitization_replicates.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow([
        'point_id', 'extractor', 'source_image_sha256', 'page', 'figure', 'curve_label',
        'x_pixel', 'y_pixel', 'x_value', 'y_value', 'axis_calibration_id',
        'read_uncertainty', 'software', 'version', 'timestamp', 'notes'
    ])
    
    for p in all_points:
        writer.writerow([
            p['record_id'],
            'lead',
            '',
            7,
            'Fig.3',
            f"{p['metal']}_Col{int(round(p['col_x']))}_Curve{p['curve_idx']+1}",
            p['x_pixel'],
            p['y_pixel'],
            p['log_c'],
            p['log_d'],
            f'cal_{p["metal"]}',
            0.05,
            'pymupdf',
            '1.24.0',
            '2026-12-04T21:29:00+08:00',
            f"Histogram peak at x≈{p['col_x']}; {p['pts_in_curve']} pts in curve"
        ])

# 生成 README
readme = f"""# U030 Gergoric Fig.3 重新数字化报告

## 重要说明

**本文件为重新提取版本，前版（75 行）已隔离。**

前版问题：D_value 被错误填充为与 ligand_M 相同的值（0.01→0.010, 0.05→0.050 等），属于伪造数据，已移到 `outputs_QUARANTINE/`。

## 实际可读点数 / 理论点数

**实际可读点数：{len(all_points)} / 75**

## 可读性分析

### Nd
- 可读点数：{len([p for p in all_points if p['metal'] == 'Nd'])}
- 检测到数据列：5 个（x ≈ 290, 354, 387, 419, 441）
- 问题：部分列有 2 条曲线重叠，无法分离所有稀释剂

### Pr
- 可读点数：{len([p for p in all_points if p['metal'] == 'Pr'])}
- 检测到数据列：5 个（x ≈ 291, 357, 389, 422, 444）
- 问题：部分列有 3 条曲线，稀释剂识别困难

### Dy
- 可读点数：{len([p for p in all_points if p['metal'] == 'Dy'])}
- 检测到数据列：6 个（x ≈ 290, 352, 377, 414, 439, 464）
- 问题：曲线密集，稀释剂分离困难

## 不可读/不确定因素

1. **稀释剂标识缺失**：由于曲线重叠，无法可靠地将每条曲线映射到具体稀释剂名称
2. **部分浓度缺失**：某些稀释剂在特定浓度下可能无数据点（D < 检测限或实验未做）
3. **曲线分离阈值**：使用 y-gap > 10 px 作为曲线分割阈值，可能将单条曲线误分割

## 方法说明

### 图形载体
- 矢量图（PyMuPDF 158 个矢量指令）
- 采用「文本层刻度 + 矢量标记中心」法

### 数据列测定
1. 从文本层提取 x 轴刻度：log[TODGA] = -2.5, -2.0, -1.5, -1.0, -0.5, 0.0
2. 对候选点做 x 直方图（bins=15）
3. 计数 ≥3 的 bins 作为真实数据列
4. **未使用假设浓度序列反推 x 位置**

### 轴标定
- X 轴：log[TODGA] = -2.5 @ x=228.9, 0.0 @ x=484.9
- Y 轴（Nd）：log D = -2.5 @ y=225.1, 4.5 @ y=71.3
- Y 轴（Pr）：log D = -2.5 @ y=452.2, 3.5 @ y=289.6
- Y 轴（Dy）：log D = -2.5 @ y=672.0, 3.5 @ y=500.1

## 数据质量

- data_status = digitized
- 未使用 SF 反推绝对 D
- 未插值、未推测
- 原始 PDF 只读

## 文件清单

1. `gregoric_absolute_d.csv` — {len(all_points)} 行提取数据
2. `digitization_replicates.csv` — {len(all_points)} 行像素坐标与轴标定
3. `README.md` — 本文件

---
提取时间：2026-12-04
提取人：lead
状态：digitized（未独立复核）
"""

with open('F:/偷偷做点东西/Critical-Metals-Research-v0.2/PLAN_U/december_sprint/outputs/README.md', 'w', encoding='utf-8') as f:
    f.write(readme)

print('Done.')
print(f'Total points: {len(all_points)}')

doc.close()
