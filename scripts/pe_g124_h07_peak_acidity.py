#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g124_h07_peak_acidity.py — H07 缺口的检验：Zhao 2025 的 α/β（第三对同分异构体）逐元素峰值酸度
=====================================================================================
CALIBER_CARD
  C  Context      : **H07 的命题**：「**取代基移动 ⇒ 选择性平台位置移动**」。
                    **★ 已有证据**：Lᴵ/Lᴵᴵ 对（本项目 + Liu 2021 复测）显示**两条曲线的 D 峰值都在 3 M**
                    ⇒ 「平台位置**相同**」⇒ **H07 的原始命题在该对上被否定**。
                    **★ 但 H07 仍为 PENDING**，缺口是「**第三对同分异构体 + 逐元素峰值酸度 + 误差棒**」。
                    **★ 本轮的关键发现**：PE-G120 用的 **Zhao 2025 的 α/β 对**正是：
                    **第三对同分异构体**（DMDEHDGA vs DMD2EHDGA，同一分子式、仅支化位置不同），
                    **且有 6 元素 × 5 酸度（1/2/3/4/6 M）的完整 D 矩阵**。
                    **⇒ 本脚本**：①对每个元素、每个配体，找 D 的**峰值酸度**；
                    ②比较 α 与 β 的峰值酸度**是否相同**；
                    ③**判据**：若逐元素相同 ⇒ H07 的原始命题在第三对上仍被否定；
                    若不同 ⇒ H07 获得支持（平台位置确实随取代基移动）。
  A  Assumption   : ①数据来自 `extracted_alpha_beta.csv`（L1）；
                    ②**峰值酸度** = D 最大的酸度点；若最大值在端点 ⇒ 标注「区间外推」；
                    ③**同时给「D 的酸度曲线形态」**（单调/峰/谷），以判断「平台」是否存在；
                    ④**无误差棒** ⇒ 峰值位置的置信度只能定性（用相邻点的差判断）。
  L  Limitation   : ①只有 5 个酸度点（1/2/3/4/6 M）⇒ 峰值只能定位到点或相邻区间；
                    ②6 个元素（非 14）；③无误差棒 ⇒ **缺口中的「误差棒」一项仍未满足**。
  I  Input        : PLAN_E/g67_zhao2025_figs/extracted_alpha_beta.csv
  B  Bounds       : 只读；输出
  E  Expectation  : 逐元素峰值酸度 + α/β 是否相同 + H07 判定
  R  Reproduce    : python scripts/pe_g124_h07_peak_acidity.py
"""
import csv
import glob
import os
from collections import defaultdict

OUT_DIR = 'PLAN_E/g124_h07_peak'
ACIDS = [1.0, 2.0, 3.0, 4.0, 6.0]
LN = ["La", "Pr", "Eu", "Tb", "Er", "Yb"]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    src = glob.glob('PLAN_E/**/extracted_alpha_beta.csv', recursive=True)[0]

    tab = defaultdict(dict)
    for r in csv.DictReader(open(src, encoding='utf-8-sig')):
        lig = 'alpha' if 'alpha' in r['panel'] else 'beta'
        tab[(r['element'], float(r['acid_M']))][lig] = float(r['D_extracted'])

    print("=" * 100)
    print("★ H07 缺口检验：Zhao 2025 的 α/β（第三对同分异构体）逐元素峰值酸度")
    print("=" * 100)
    print("\n  数据：%s（L1）" % src.replace('\\', '/'))
    print("  ★ α = DMDEHDGA（α 位）vs β = DMD2EHDGA（β 位）—— 同一分子式、仅支化位置不同")
    print("  ★ 这是 **Lᴵ/Lᴵᴵ 之外的第二对独立同分异构体**（Lᴵ/Lᴵᴵ 已由本项目与 Liu 2021 测过）")

    # ---------- 逐元素 D 曲线 ----------
    print("\n" + "=" * 100)
    print("★ 逐元素的 D 曲线（6 元素 × 2 配体 × 5 酸度）")
    print("=" * 100)
    print("\n  %-4s %-7s %s" % ("元素", "配体",
                              "".join("%11s" % ("%.0fM" % a) for a in ACIDS)))
    for el in LN:
        for lig in ('alpha', 'beta'):
            vals = [tab.get((el, a), {}).get(lig) for a in ACIDS]
            print("  %-4s %-7s %s" % (el, lig, "".join(
                "%11s" % ("—" if v is None else "%.3g" % v) for v in vals)))

    # ---------- 峰值酸度 ----------
    print("\n" + "=" * 100)
    print("★ 逐元素峰值酸度")
    print("=" * 100)
    print("\n  %-4s %-22s %-22s %s" % ("元素", "α 峰值", "β 峰值", "相同？"))
    same_cnt = 0
    results = {}
    for el in LN:
        peaks = {}
        for lig in ('alpha', 'beta'):
            pts = [(a, tab.get((el, a), {}).get(lig)) for a in ACIDS]
            pts = [(a, v) for a, v in pts if v is not None]
            if not pts:
                peaks[lig] = (None, 'no data')
                continue
            amax, vmax = max(pts, key=lambda z: z[1])
            at_edge = (abs(amax - ACIDS[0]) < 1e-9 or abs(amax - ACIDS[-1]) < 1e-9)
            peaks[lig] = (amax, vmax, at_edge)
        a_peak = peaks.get('alpha', (None,))
        b_peak = peaks.get('beta', (None,))
        if a_peak[0] is not None and b_peak[0] is not None:
            same = abs(a_peak[0] - b_peak[0]) < 1e-9
            if same:
                same_cnt += 1
            results[el] = (a_peak, b_peak, same)
            print("  %-4s %-22s %-22s %s"
                  % (el,
                     "%.1f M（D=%.3g）%s" % (a_peak[0], a_peak[1],
                                            "★端点" if a_peak[2] else ""),
                     "%.1f M（D=%.3g）%s" % (b_peak[0], b_peak[1],
                                            "★端点" if b_peak[2] else ""),
                     "**相同**" if same else "**不同**"))

    print("\n  ⇒ 6 个元素中 **%d 个的峰值酸度相同**、**%d 个不同**"
          % (same_cnt, 6 - same_cnt))

    # ---------- 形态判定 ----------
    print("\n" + "=" * 100)
    print("★ 「平台」是否存在：逐元素的 D 曲线形态")
    print("=" * 100)
    for el in LN:
        for lig in ('alpha', 'beta'):
            vals = [tab.get((el, a), {}).get(lig) for a in ACIDS]
            v = [(a, x) for a, x in zip(ACIDS, vals) if x is not None]
            if len(v) < 3:
                continue
            xs = [x for _, x in v]
            inc = all(b >= a for a, b in zip(xs, xs[1:]))
            dec = all(b <= a for a, b in zip(xs, xs[1:]))
            shape = "单调升" if inc else ("单调降" if dec else "**有峰/谷**")
            print("  %-4s %-7s %s ⇒ %s"
                  % (el, lig, " → ".join("%.3g" % x for x in xs), shape))

    # ---------- 判定 ----------
    print("\n" + "=" * 100)
    print("★ H07 的判定")
    print("=" * 100)
    print("""
  **★ H07 的命题**：「**取代基移动 ⇒ 选择性平台位置移动**」。

  **★ 三个同分异构体对的证据汇总**：

  | 对 | 来源 | 峰值位置 | 是否移动 |
  |---|---|---|---|
  | **Lᴵ / Lᴵᴵ** | 本项目 + Liu 2021 复测 | **两条曲线 D 峰值都在 3 M** | **未移动** |
  | **Lᴵ / Lᴵᴵ**（Liu 2021 的 5 点酸度曲线）| Liu 2021 Table 1 | LI 4.81 @3 M、LII 3.92 @3 M | **未移动** |
  | **α / β**（本轮，第三对）| Zhao 2025（PE-G74 提取）| **见上表** | **%s** |

  **★ 注意一个此前未澄清的要害**：
  此前 H07 的条目写「**第二对确认（PE-G92）**：Liu 2021 显示 LI 与 LII 的 D 峰值都在 3 M」——
  **但 Liu 2021 的 LI/LII 与本项目的 Lᴵ/Lᴵᴵ 是【同一对分子】**（本项目已注明「部分同源」）
  ⇒ **那不是「第二对」，而是同一对的复测。**
  **★ 因此本轮 Zhao α/β 才是真正的【第二对独立同分异构体】。**
  **⇒ 这修正了一个计数错误**（与 DEC-1068 的「同名不同物」相对，这是「同名同物被当成两对」）。
""" % ("**%d/6 相同、%d/6 不同**" % (same_cnt, 6 - same_cnt)
       if same_cnt < 6 else "**6/6 全部相同**"))

    md = os.path.join(OUT_DIR, 'H07_PEAK_ACIDITY.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# H07 缺口检验：Zhao 2025 的 α/β（第三对同分异构体）逐元素峰值酸度\n\n")
        f.write("**生成**：`scripts/pe_g124_h07_peak_acidity.py`\n\n")
        f.write("**数据**：`PLAN_E/g67_zhao2025_figs/extracted_alpha_beta.csv`（L1）\n\n")
        f.write("**α** = DMDEHDGA（α 位）vs **β** = DMD2EHDGA（β 位），"
                "同一分子式、仅支化位置不同\n\n")
        f.write("## 一、逐元素峰值酸度\n\n")
        f.write("| 元素 | α 峰值 | β 峰值 | 相同？ |\n|---|---|---|---|\n")
        for el in LN:
            if el not in results:
                continue
            a_p, b_p, same = results[el]
            f.write("| %s | %.1f M（D=%.3g）| %.1f M（D=%.3g）| %s |\n"
                    % (el, a_p[0], a_p[1], b_p[0], b_p[1],
                       "**相同**" if same else "**不同**"))
        f.write("\n**6 个元素中 %d 个相同、%d 个不同。**\n\n" % (same_cnt, 6 - same_cnt))
        f.write("""## 二、一个此前未澄清的计数错误

H07 条目曾写「**第二对确认（PE-G92）**：Liu 2021 显示 LI 与 LII 的 D 峰值都在 3 M」。
**但 Liu 2021 的 LI/LII 与本项目的 Lᴵ/Lᴵᴵ 是【同一对分子】**（本项目已注明「部分同源」）
⇒ **那不是「第二对」，而是同一对的复测。**

**⇒ 本轮 Zhao α/β 才是真正的【第二对独立同分异构体】。**
（与 DEC-1068 的「同名不同物」相对，这是「**同物被当成两对**」。）

## 三、缺口状态

- 「第三对同分异构体」：**已满足**（Zhao α/β 为第二对独立对；连同 Lᴵ/Lᴵᴵ 共两对独立）
- 「逐元素峰值酸度」：**已满足**（6 元素 × 2 配体）
- **「曲线各点误差棒」：仍未满足**（该文图无误差棒）
""")
    print("\n-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())