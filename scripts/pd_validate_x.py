#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pd_validate_x.py — 严格验证三个面板的真实数据点列，并检查 XS 假设是否成立
====================================================================
CALIBER_CARD
  C  Context      : 发现 A 与 B 在 p3 用的 x 像素位置均不在真实数据点列上
                    （偏离 19-137 px，竖直厚度为 0）。这暗示"预测-搜索法"在
                    x 不对齐时读到的是拟合线而非标记，属循环测量。
                    **该问题也影响 Lead 自己的实现**（同样用 XS 推算 x 位置），
                    必须逐面板严格验证。
  A  Assumption   : 标记+误差棒的竖直连续厚度 >=6 px；拟合线 <=3 px；
                    数据点列处厚度和显著高于邻列。图例与方程文字区须排除。
  L  Limitation   : 曲线严重重叠处误差棒融合、厚度虚高；低值区标记可能 <6 px。
  I  Input        : LIU2020_obj221_2032x598.png
  B  Bounds       : 只读；输出到 _lead_ref/
  E  Expectation  : 每面板真实列位置 + XS 推算位置 + 偏差 + 有效性判定
  R  Reproduce    : python scripts/pd_validate_x.py
"""
import os
import csv
import numpy as np
from PIL import Image

IMG = "PLAN_D/raw/figure_crops/_extracted/LIU2020_obj221_2032x598.png"
OUT = "PLAN_D/analysis/D01_digitization/_lead_ref"
DARK = 128

PANELS = {
    "p1": {"frame": (88, 10, 690, 518),
           "xcal": (134.0, -2.0, 690.0, -0.8),
           "legend": (88, 10, 140, 210),        # 图例区
           "eq": (470, 10, 690, 340)},          # 方程文字区
    "p2": {"frame": (798, 10, 1376, 518),
           "xcal": (821.0, -2.2, 1360.0, -0.8),
           "legend": (798, 10, 852, 215),
           "eq": (1180, 10, 1376, 305)},
    "p3": {"frame": (1466, 10, 2030, 518),
           "xcal": (1486.0, -2.0, 2010.0, -0.8),
           "legend": (1466, 10, 1520, 215),
           "eq": (1850, 10, 2030, 315)},
}

XS = [-1.9, -1.6, -1.3, -1.15, -0.93]


def thick_profile(sub, minlen=6):
    W = sub.shape[1]
    t = np.zeros(W)
    for x in range(W):
        total = 0
        run = 0
        for v in sub[:, x]:
            if v:
                run += 1
            else:
                if run >= minlen:
                    total += run
                run = 0
        if run >= minlen:
            total += run
        t[x] = total
    return t


def v2px(v, cal):
    p0, v0, p1, v1 = cal
    return p0 + (v - v0) / (v1 - v0) * (p1 - p0)


def px2v(p, cal):
    p0, v0, p1, v1 = cal
    return v0 + (p - p0) / (p1 - p0) * (v1 - v0)


def main():
    os.makedirs(OUT, exist_ok=True)
    g = np.asarray(Image.open(IMG).convert("L"), dtype=np.uint8)
    m = g < DARK

    print("=" * 80)
    print("严格验证：三个面板的真实数据点列 vs XS 推算位置")
    print("=" * 80)

    rows = []
    for pname, cfg in PANELS.items():
        fx0, fy0, fx1, fy1 = cfg["frame"]
        sub = m[fy0 + 4:fy1 - 4, fx0 + 4:fx1 - 4].copy()
        # 排除图例与方程区（转换为子图坐标）
        for (ex0, ey0, ex1, ey1) in (cfg["legend"], cfg["eq"]):
            a = max(0, ey0 - fy0 - 4)
            b = max(0, ex0 - fx0 - 4)
            c = max(0, ey1 - fy0 - 4)
            d = max(0, ex1 - fx0 - 4)
            sub[a:c, b:d] = False

        thick = thick_profile(sub, 6)
        idx = np.where(thick >= 6)[0]
        groups = []
        if len(idx):
            groups = [[idx[0]]]
            for v in idx[1:]:
                if v - groups[-1][-1] <= 8:
                    groups[-1].append(v)
                else:
                    groups.append([v])
        real = []
        for gp in groups:
            seg = thick[gp[0]:gp[-1] + 1]
            if seg.max() < 10:          # 太弱，忽略
                continue
            xc = fx0 + 4 + gp[0] + int(np.argmax(seg))
            real.append(xc)
        real.sort()

        print("\n" + "-" * 80)
        print("面板 %s   真实数据点列（厚度峰值 >=10）：" % pname)
        for xc in real:
            print("   px=%4d   log[L]=%.3f" % (xc, px2v(xc, cfg["xcal"])))

        print("   XS 推算的 x 位置：")
        xs_px = [v2px(v, cfg["xcal"]) for v in XS]
        for xv, px in zip(XS, xs_px):
            near = min(real, key=lambda r: abs(r - px)) if real else None
            dist = abs(near - px) if near else 9999
            ok = dist <= 8
            print("   log[L]=%6.2f -> px=%6.1f   最近真实列=%s  偏差=%5.1f px  %s"
                  % (xv, px, near, dist, "对齐" if ok else "**不对齐**"))
            rows.append(dict(panel=pname, xs_logL="%.2f" % xv, px_pred="%.1f" % px,
                             nearest_real=near, dist_px="%.1f" % dist,
                             aligned="YES" if ok else "NO"))

        n_ok = sum(1 for v, p in zip(XS, xs_px)
                   if real and abs(min(real, key=lambda r: abs(r - p)) - p) <= 8)
        print("   ⇒ %d/5 个 XS 位置与真实列对齐" % n_ok)

    if rows:
        fp = os.path.join(OUT, "xs_alignment_check.csv")
        with open(fp, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print("\n-> %s" % fp)

    print("\n" + "=" * 80)
    print("判读")
    print("=" * 80)
    print("· 若某面板的 XS 位置与真实列对齐，则预测-搜索读的是真实标记 ⇒ 结果有效")
    print("· 若不对齐，则窗口内只有拟合线（1-3 px 厚）⇒ 质心落在线上 ⇒ **循环测量**，")
    print("  且相邻曲线会被吸入 ⇒ 偏差增大但看似'通过'，实为无效")
    print("· 同一组 XS 在三个面板上表现不同 ⇒ **XS 不是全局常量，必须逐面板测定**")


if __name__ == "__main__":
    main()
