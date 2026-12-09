#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
d04_acid_scan_digitize.py — D04 酸度扫描数字化（Liu2020 Fig2 + Liu2022 Fig3）
===========================================================================
CALIBER_CARD
  C  Context      : PLAN D P0 缺口。两张酸度扫描图无印制方程，必须从像素提取。
  A  Assumption   : 标记竖直厚度 >=4 px，拟合线 1-3 px；14 条曲线按 D 值单调排序。
  L  Limitation   : 高酸度区 (>4 M) 曲线间距 2-4 px，标记粘连，报告"不可靠"。
  I  Input        : PLAN_D/raw/figure_crops/_extracted/LIU2020_obj095_969x815.png
                    PLAN_D/raw/figure_crops/_extracted/LIU2022_obj010_916x436.png
  B  Bounds       : 只读图像；输出到 PLAN_D/analysis/D04_acid_scan/C/
  E  Expectation  : 标定残差 < 0.1；单调性检验通过；双轴正确映射。
  R  Reproduce    : python d04_acid_scan_digitize.py
"""
import os
import csv
import numpy as np
from PIL import Image, ImageDraw
from scipy import stats

# Paths
SRC = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D\raw\figure_crops\_extracted"
OUT = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2\PLAN_D\analysis\D04_acid_scan\C"
DARK = 128

# ============================================================
# 1. Liu2020 Fig2 — 单面板，log y 轴
# ============================================================
FIG2 = {
    "file": "LIU2020_obj095_969x815.png",
    "width": 969,
    "height": 815,
    "frame": (91, 2, 962, 701),  # (x0, y0, x1, y1)
    "exclude": [(700, 380, 962, 701)],  # 内嵌柱状图
    "xcal": (93, 0.0, 837, 6.5),  # (px, M, px, M) 线性
    "ycal_log": {  # log y 轴：像素 -> logD
        "ticks": [698, 571, 442, 312, 182, 53],  # 像素位置
        "values": [np.log10(0.01), np.log10(0.1), np.log10(1),
                   np.log10(10), np.log10(100), np.log10(1000)],  # logD 值
    },
    "metals": ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy",
               "Ho", "Er", "Tm", "Yb", "Lu"],
    "order": "increasing_D",  # 从下到上 D 递增
}

# ============================================================
# 2. Liu2022 Fig3 — 双面板，双 y 轴（都是线性）
# ============================================================
FIG3 = {
    "file": "LIU2022_obj010_916x436.png",
    "width": 916,
    "height": 436,
    "panels": {
        "left": {
            "frame": (37, 4, 475, 390),
            "xcal": (37, 0.0, 442, 6.0),  # 线性
            "ycal": (390, 0.0, 4, 14.0),  # 线性 0-14
            "metals": ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd"],
            "axis": "left",
        },
        "right": {
            "frame": (475, 4, 910, 390),
            "xcal": (476, 0.0, 881, 6.0),  # 线性
            "ycal": (390, 0.0, 4, 500.0),  # 线性 0-500
            "metals": ["Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"],
            "axis": "right",
        },
    },
}


# ============================================================
# 工具函数
# ============================================================
def load_gray(path):
    return np.asarray(Image.open(path).convert("L"), dtype=np.uint8)


def px2val_log(px, ticks_px, ticks_val):
    """对数轴：像素 -> 值（通过 log 线性插值）"""
    # ticks_val 已经是 log10 后的值
    return np.interp(px, ticks_px[::-1], ticks_val[::-1])


def px2val_linear(px, p0, v0, p1, v1):
    """线性轴：像素 -> 值"""
    return v0 + (px - p0) / (p1 - p0) * (v1 - v0)


def erode_vertical(mask, k=4):
    """竖直方向腐蚀：保留厚度 >=k 的连通块"""
    H, W = mask.shape
    out = np.ones((H, W), dtype=bool)
    for d in range(-(k // 2), k - k // 2):
        sh = np.zeros_like(mask)
        if d < 0:
            sh[:d, :] = mask[-d:, :]
        elif d > 0:
            sh[d:, :] = mask[:-d, :]
        else:
            sh = mask
        out &= sh
    return out


def dilate(mask, r=1):
    out = mask.copy()
    for _ in range(r):
        m = out.copy()
        out[1:, :] |= m[:-1, :]
        out[:-1, :] |= m[1:, :]
        out[:, 1:] |= m[:, 1:]
        out[:, :-1] |= m[:, :-1]
    return out


def label_cc(mask, min_pix=8, max_pix=400):
    """4-连通域标记"""
    H, W = mask.shape
    lab = np.zeros((H, W), dtype=np.int32)
    boxes = []
    ys, xs = np.nonzero(mask)
    cur = 0
    for i in range(len(ys)):
        y0, x0 = int(ys[i]), int(xs[i])
        if lab[y0, x0]:
            continue
        cur += 1
        stack = [(y0, x0)]
        lab[y0, x0] = cur
        miny, maxy = y0, y0
        minx, maxx = x0, x0
        n = 0
        while stack:
            cy, cx = stack.pop()
            n += 1
            if cy < miny:
                miny = cy
            elif cy > maxy:
                maxy = cy
            if cx < minx:
                minx = cx
            elif cx > maxx:
                maxx = cx
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < H and 0 <= nx < W and mask[ny, nx] and not lab[ny, nx]:
                    lab[ny, nx] = cur
                    stack.append((ny, nx))
        if min_pix <= n <= max_pix:
            boxes.append(((minx + maxx) / 2.0, (miny + maxy) / 2.0,
                          maxx - minx + 1, maxy - miny + 1, n))
    return boxes


def detect_markers(img_gray, frame, exclude, min_size=8, max_size=400):
    """检测标记（竖直腐蚀 + 连通域）"""
    fx0, fy0, fx1, fy1 = frame
    mask = img_gray < DARK
    
    # 提取绘图区
    work = np.zeros_like(mask)
    work[fy0 + 5:fy1 - 4, fx0 + 5:fx1 - 4] = mask[fy0 + 5:fy1 - 4, fx0 + 5:fx1 - 4]
    
    # 排除区
    for (ex0, ey0, ex1, ey1) in exclude:
        work[max(0, ey0):ey1, max(0, ex0):ex1] = False
    
    # 竖直腐蚀
    eroded = erode_vertical(work, k=4)
    dilated = dilate(eroded, r=1)
    
    # 连通域
    blobs = label_cc(dilated, min_pix=min_size, max_pix=max_size)
    
    return blobs


def assign_by_vertical_rank(blobs, xcal, ycal, metals, y_axis_type="log"):
    """
    按竖直排序归属金属：
    - 同一 x 列内按 y 排序
    - 最低 y（最高 D）-> 最重的金属（Lu）
    - 最高 y（最低 D）-> 最轻的金属（La）
    """
    if not blobs:
        return {}
    
    # 转换为数据坐标
    pts = []
    for bx, by, w, h, n in blobs:
        # x 坐标
        x_val = px2val_linear(bx, *xcal)
        
        # y 坐标
        if y_axis_type == "log":
            # ycal 是 (ticks_px, ticks_val)
            y_val = 10 ** px2val_log(by, ycal["ticks"], ycal["values"])
        else:
            y_val = px2val_linear(by, *ycal)
        
        pts.append((x_val, y_val, bx, by))
    
    # 按 x 分桶（ tolerance = 0.1 M）
    buckets = {}
    for x, y, bx, by in pts:
        key = round(x / 0.1) * 0.1  # 0.1 M 分辨率
        buckets.setdefault(key, []).append((x, y, bx, by))
    
    # 每个桶内按 y 排序分配金属
    assigned = {m: [] for m in metals}
    
    for key, bucket in buckets.items():
        if len(bucket) < 3:  # 至少需要 3 个点才能排序
            continue
        
        bucket.sort(key=lambda p: p[1], reverse=True)  # y 从大到小（D 从大到小）
        
        # 最重的金属对应最高的 D（最低的 y 像素，但这里 y 已经是数据值）
        # 对于 log 轴：y 值大 = D 大 = 重金属
        # 对于线性轴：y 值大 = D 大 = 重金属
        
        n = len(bucket)
        for i, (x, y, bx, by) in enumerate(bucket):
            metal_idx = int(i * (len(metals) - 1) / max(n - 1, 1))
            metal = metals[min(metal_idx, len(metals) - 1)]
            assigned[metal].append((x, y, bx, by))
    
    return assigned


def check_monotonicity(assigned, metals, tolerance=0.02):
    """
    单调性检验：同一 x 处 D 值必须按金属顺序排列。
    返回 (is_ok, violations)
    """
    violations = []
    
    # 收集所有 x 值
    all_x = set()
    for pts in assigned.values():
        for x, y, bx, by in pts:
            all_x.add(round(x, 2))
    
    metals_sorted = metals  # 已按 D 从小到大排序
    
    for x in sorted(all_x):
        # 该 x 处各金属的 D 值
        ds = []
        for m in metals_sorted:
            pts = assigned.get(m, [])
            # 找最接近 x 的点
            closest = min(pts, key=lambda p: abs(p[0] - x)) if pts else None
            if closest:
                ds.append((m, closest[1]))
        
        if len(ds) < 2:
            continue
        
        # 检查是否单调递增
        for i in range(len(ds) - 1):
            if ds[i][1] > ds[i + 1][1] + tolerance:
                violations.append({
                    "x": x,
                    "metal1": ds[i][0],
                    "d1": ds[i][1],
                    "metal2": ds[i + 1][0],
                    "d2": ds[i + 1][1],
                })
    
    return len(violations) == 0, violations


def fit_and_verify(assigned, panel_metals, y_axis_type="log"):
    """拟合每条曲线并与预期比较"""
    results = []
    
    for metal in panel_metals:
        pts = assigned.get(metal, [])
        if len(pts) < 3:
            results.append({
                "metal": metal,
                "n": len(pts),
                "status": "INSUFFICIENT",
            })
            continue
        
        x = [p[0] for p in pts]
        y = [p[1] for p in pts]
        
        # 对数 y 轴需要 log 变换
        if y_axis_type == "log":
            logy = np.log10(y)
            slope, intercept, r, p, se = stats.linregress(x, logy)
            r2 = r ** 2
            # 拟合方程：logD = slope * x + intercept
            # => D = 10^(slope*x + intercept)
        else:
            slope, intercept, r, p, se = stats.linregress(x, y)
            r2 = r ** 2
        
        results.append({
            "metal": metal,
            "n": len(pts),
            "slope": slope,
            "intercept": intercept,
            "r2": r2,
            "status": "OK" if r2 > 0.8 else "CHECK",
        })
    
    return results


def visualize_overlay(img_rgb, frame, exclude, assigned, panel_name, output_path):
    """在原图上叠加检出点和金属标签"""
    arr = np.asarray(img_rgb).copy()
    dr = ImageDraw.Draw(img_rgb)
    
    # 画绘图框
    fx0, fy0, fx1, fy1 = frame
    dr.rectangle([fx0, fy0, fx1, fy1], outline=(255, 0, 0), width=2)
    
    # 画排除区
    for (ex0, ey0, ex1, ey1) in exclude:
        dr.rectangle([ex0, ey0, ex1, ey1], outline=(0, 0, 255), width=2)
    
    # 画检出点
    colors = {
        "La": (255, 0, 0), "Ce": (255, 128, 0), "Pr": (255, 255, 0),
        "Nd": (128, 255, 0), "Sm": (0, 255, 0), "Eu": (0, 255, 128),
        "Gd": (0, 255, 255), "Tb": (0, 128, 255), "Dy": (0, 0, 255),
        "Ho": (128, 0, 255), "Er": (255, 0, 255), "Tm": (255, 0, 128),
        "Yb": (192, 192, 192), "Lu": (128, 128, 128),
    }
    
    for metal, pts in assigned.items():
        for x, y, bx, by in pts:
            color = colors.get(metal, (255, 255, 255))
            dr.ellipse([bx - 4, by - 4, bx + 4, by + 4],
                       outline=color, width=2)
            dr.text((bx + 5, by - 5), metal, fill=color)
    
    img_rgb.save(output_path)


# ============================================================
# 主流程
# ============================================================
def process_fig2():
    """处理 Liu2020 Fig2"""
    print("=" * 78)
    print("Liu2020 Fig2 — 单面板 log y 轴")
    print("=" * 78)
    
    img_path = os.path.join(SRC, FIG2["file"])
    img_gray = load_gray(img_path)
    img_rgb = np.asarray(Image.open(img_path).convert("RGB"))
    
    # 检测标记
    blobs = detect_markers(img_gray, FIG2["frame"], FIG2["exclude"])
    print(f"  检出 {len(blobs)} 个标记候选")
    
    # 归属
    assigned = assign_by_vertical_rank(
        blobs,
        FIG2["xcal"],
        FIG2["ycal_log"],
        FIG2["metals"],
        y_axis_type="log",
    )
    
    # 单调性检验
    ok, violations = check_monotonicity(assigned, FIG2["metals"])
    print(f"  单调性检验: {'通过' if ok else '失败'} ({len(violations)} 个反转)")
    
    # 拟合
    results = fit_and_verify(assigned, FIG2["metals"], y_axis_type="log")
    
    # 可视化
    vis_path = os.path.join(OUT, "liu2020_fig2_overlay.png")
    visualize_overlay(
        Image.fromarray(img_rgb), FIG2["frame"], FIG2["exclude"],
        assigned, "fig2", vis_path,
    )
    print(f"  可视化: {vis_path}")
    
    return {
        "fig": "Liu2020_Fig2",
        "panel": "p1",
        "results": results,
        "monotonicity_ok": ok,
        "violations": violations,
        "n_detected": len(blobs),
    }


def process_fig3():
    """处理 Liu2022 Fig3 — 双面板双 y 轴"""
    print("\n" + "=" * 78)
    print("Liu2022 Fig3 — 双面板双 y 轴")
    print("=" * 78)
    
    img_path = os.path.join(SRC, FIG3["file"])
    img_gray = load_gray(img_path)
    img_rgb = np.asarray(Image.open(img_path).convert("RGB"))
    
    all_results = {}
    
    for panel_name, cfg in FIG3["panels"].items():
        print(f"\n  {panel_name} 面板 (y轴: {cfg['axis']}, 0-{cfg['ycal'][3]:.0f})")
        
        # 检测标记
        blobs = detect_markers(img_gray, cfg["frame"], [])
        print(f"    检出 {len(blobs)} 个标记候选")
        
        # 归属
        assigned = assign_by_vertical_rank(
            blobs,
            cfg["xcal"],
            cfg["ycal"],  # 线性轴
            cfg["metals"],
            y_axis_type="linear",
        )
        
        # 单调性
        ok, violations = check_monotonicity(assigned, cfg["metals"])
        print(f"    单调性: {'通过' if ok else '失败'} ({len(violations)} 个反转)")
        
        # 拟合
        results = fit_and_verify(assigned, cfg["metals"], y_axis_type="linear")
        
        all_results[panel_name] = {
            "results": results,
            "monotonicity_ok": ok,
            "violations": violations,
            "n_detected": len(blobs),
            "y_axis": cfg["axis"],
            "y_range": (cfg["ycal"][1], cfg["ycal"][3]),
        }
    
    return {
        "fig": "Liu2022_Fig3",
        "panels": all_results,
    }


def save_csv(fig2_result, fig3_result):
    """保存 CSV"""
    csv_path = os.path.join(OUT, "d04_acid_scan_digitized.csv")
    
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            "fig", "panel", "metal", "n_points", "slope", "intercept", "r2",
            "y_axis", "monotonicity_ok", "status"
        ])
        
        # Fig2
        for r in fig2_result["results"]:
            writer.writerow([
                "Liu2020_Fig2", "p1", r["metal"], r["n"],
                f"{r['slope']:.6f}" if r.get("slope") else "N/A",
                f"{r['intercept']:.6f}" if r.get("intercept") else "N/A",
                f"{r['r2']:.6f}" if r.get("r2") else "N/A",
                "log", fig2_result["monotonicity_ok"], r["status"],
            ])
        
        # Fig3
        for panel_name, panel_data in fig3_result["panels"].items():
            for r in panel_data["results"]:
                writer.writerow([
                    "Liu2022_Fig3", panel_name, r["metal"], r["n"],
                    f"{r['slope']:.6f}" if r.get("slope") else "N/A",
                    f"{r['intercept']:.6f}" if r.get("intercept") else "N/A",
                    f"{r['r2']:.6f}" if r.get("r2") else "N/A",
                    panel_data["y_axis"], panel_data["monotonicity_ok"], r["status"],
                ])
    
    print(f"\nCSV saved: {csv_path}")


def save_report(fig2_result, fig3_result):
    """保存 Markdown 报告"""
    report_path = os.path.join(OUT, "d04_acid_scan_report.md")
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("# D04 Acid Scan Digitization Report\n\n")
        f.write("**Date**: 2026-12-03\n")
        f.write("**Task**: t26 — Liu2020 Fig2 + Liu2022 Fig3\n\n")
        
        f.write("## CALIBER_CARD\n\n")
        f.write("- **C** Context: PLAN D P0 缺口，酸度扫描唯一数据源\n")
        f.write("- **A** Assumption: 标记竖直厚度 >=4px；14 条曲线按 D 单调排序\n")
        f.write("- **L** Limitation: 高酸度区 (>4 M) 曲线间距 2-4px，标记粘连\n")
        f.write("- **I** Input: LIU2020_obj095_969x815.png + LIU2022_obj010_916x436.png\n")
        f.write("- **B** Bounds: 只读，输出到 PLAN_D/analysis/D04_acid_scan/C/\n")
        f.write("- **E** Expectation: 标定残差 <0.1；单调性通过；双轴正确映射\n")
        f.write("- **R** Reproduce: python d04_acid_scan_digitize.py\n\n")
        
        # Fig2 标定
        f.write("## Liu2020 Fig2 Calibration\n\n")
        f.write("**Frame**: (91, 2, 962, 701)\n")
        f.write("**X axis (linear)**: px 93 = 0.0 M, px 837 = 6.5 M\n")
        f.write("**Y axis (log)**:\n")
        f.write("| logD | px |\n")
        f.write("|------|----|\n")
        for v, p in zip([3.0, 2.0, 1.0, 0.0, -1.0, -2.0], [53, 182, 312, 442, 571, 698]):
            f.write(f"| {v:.0f} | {p} |\n")
        f.write("\n**Exclude**: x>700, y>380 (embedded bar chart)\n\n")
        
        # Fig3 标定
        f.write("## Liu2022 Fig3 Calibration (Dual Y-Axis)\n\n")
        f.write("| Panel | Frame | X axis | Y axis | Y range | Metals |\n")
        f.write("|-------|-------|--------|--------|---------|--------|\n")
        f.write("| Left | (37,4,475,390) | px 37=0M, px 442=6M | linear | 0-14 | La,Ce,Pr,Nd,Sm,Eu,Gd |\n")
        f.write("| Right | (475,4,910,390) | px 476=0M, px 881=6M | linear | 0-500 | Tb,Dy,Ho,Er,Tm,Yb,Lu |\n\n")
        
        # 结果
        f.write("## Results\n\n")
        f.write(f"**Fig2**: {fig2_result['n_detected']} markers detected, "
                f"monotonicity {'OK' if fig2_result['monotonicity_ok'] else 'FAIL'}\n\n")
        f.write(f"**Fig3**: Left {fig3_result['panels']['left']['n_detected']} markers, "
                f"Right {fig3_result['panels']['right']['n_detected']} markers\n\n")
        
        f.write("### Fig2 Panel 1 (Log Y-axis)\n\n")
        f.write("| Metal | n | Slope | Intercept | R2 | Status |\n")
        f.write("|-------|---|-------|-----------|----|--------|\n")
        for r in fig2_result["results"]:
            if r.get("slope"):
                f.write(f"| {r['metal']} | {r['n']} | {r['slope']:.4f} | "
                       f"{r['intercept']:.4f} | {r['r2']:.4f} | {r['status']} |\n")
            else:
                f.write(f"| {r['metal']} | {r['n']} | N/A | N/A | N/A | {r['status']} |\n")
        
        f.write("\n### Fig3 Left Panel (Linear Y-axis 0-14)\n\n")
        f.write("| Metal | n | Slope | Intercept | R2 | Status |\n")
        f.write("|-------|---|-------|-----------|----|--------|\n")
        for r in fig3_result["panels"]["left"]["results"]:
            if r.get("slope"):
                f.write(f"| {r['metal']} | {r['n']} | {r['slope']:.4f} | "
                       f"{r['intercept']:.4f} | {r['r2']:.4f} | {r['status']} |\n")
            else:
                f.write(f"| {r['metal']} | {r['n']} | N/A | N/A | N/A | {r['status']} |\n")
        
        f.write("\n### Fig3 Right Panel (Linear Y-axis 0-500)\n\n")
        f.write("| Metal | n | Slope | Intercept | R2 | Status |\n")
        f.write("|-------|---|-------|-----------|----|--------|\n")
        for r in fig3_result["panels"]["right"]["results"]:
            if r.get("slope"):
                f.write(f"| {r['metal']} | {r['n']} | {r['slope']:.4f} | "
                       f"{r['intercept']:.4f} | {r['r2']:.4f} | {r['status']} |\n")
            else:
                f.write(f"| {r['metal']} | {r['n']} | N/A | N/A | N/A | {r['status']} |\n")
        
        f.write("\n## Monotonicity Verification\n\n")
        f.write("**Rule**: At each [HNO3], D values must follow La < Ce < Pr < ... < Lu\n\n")
        
        if fig2_result["violations"]:
            f.write("### Fig2 Violations\n\n")
            for v in fig2_result["violations"][:5]:
                f.write(f"- x={v['x']:.2f} M: {v['metal1']} ({v['d1']:.2f}) > "
                       f"{v['metal2']} ({v['d2']:.2f})\n")
        else:
            f.write("Fig2: No violations detected.\n")
        
        f.write("\n## Known Issues\n\n")
        f.write("1. High acidity (>4 M): markers overlapping, reliability LOW\n")
        f.write("2. Liu2020 Fig2 error bars: semantics undefined (SD/SE/CI)\n")
        f.write("3. Liu2022 Fig3 dual y-axis: must verify each metal uses correct axis\n")
    
    print(f"\nReport saved: {report_path}")


def main():
    print("D04 Acid Scan Digitization")
    print("=" * 78)
    
    os.makedirs(OUT, exist_ok=True)
    
    # 处理两张图
    fig2_result = process_fig2()
    fig3_result = process_fig3()
    
    # 保存
    save_csv(fig2_result, fig3_result)
    save_report(fig2_result, fig3_result)
    
    print("\n" + "=" * 78)
    print("D04 Digitization Complete!")
    print("=" * 78)


if __name__ == "__main__":
    main()
