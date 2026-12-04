#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g128_h10_h13_split.py — H10 与 H13 的**逻辑拆分**：哪些子命题已可判、哪些确需新实验
=====================================================================================
CALIBER_CARD
  C  Context      : **H10 与 H13 一直被标为「真不可识别（需新实验）」**，
                    但**本轮发现二者都可以在不做新实验的情况下【拆分】**：
                    **★ H10（共萃取水与重端选择性平台相关）**：
                    PM24（ACS Omega 2024, `10.1021/acsomega.4c06084`）—— TODGA 0.1 M /
                    3 M HNO₃ / n-十二烷 / O:A=1:1，**唯一变量 = 相改性剂**（0/5/10/30%）——
                    **Lu/La 从 120.0 掉到 15.0–21.0（8×）**，而 **FT-IR + UV-vis + TRLIFS
                    三法一致显示内球配位不变、内球 H₂O = 0**。
                    **⇒ 逻辑后果：平台的高度可以移动 8×，而全程内球水为零**
                    ⇒ **「水是平台的必要载体」被排除**（水的**因果**版本被否证）；
                    **但「总水与平台相关」这个【相关性**版本仍未测**（需 KF/TGA）。
                    **★ H13（水相竞争与进料依赖）**：**拆成两部分**：
                    **(a) 水相竞争**（H⁺/NO₃⁻ 与配体/金属竞争）—— **酸度扫描数据已有**；
                    **(b) 进料依赖**（金属负荷/基体组成）—— **液-液体系内无受控扫描**。
  A  Assumption   : ①**H10 的判据**：若「平台可移动」而「内球水恒为零」⇒ 水的因果版本被排除；
                    ②**H13(a) 的判据**：若**同一对配体的选择性随酸度改变** ⇒ 水相竞争确实改变选择性；
                    ③**H13(b) 的判据**：需「同配体、同稀释剂、仅进料组成不同」的受控数据 ⇒
                    经检索判定是否可得。
  L  Limitation   : ①H10 的**相关性**版本仍不可判（总水未测）；
                    ②H13(a) 的酸度扫描只测了一个金属对（Nd）的 D（Liu 2021）⇒
                    只能证明「酸度改变选择性」，不能分解「竞争 vs 其他」；
                    ③H13(b) 的「分相解释」可能本身不可操作（「分相」未定义）。
  I  Input        : PM24 的登记记录（DEC-871/873/874）、Liu 2021 的 LI/LII 酸度扫描
  B  Bounds       : 只读；输出
  E  Expectation  : H10 与 H13 的拆分判定 + 各自剩余缺口的精确定义
  R  Reproduce    : python scripts/pe_g128_h10_h13_split.py
"""
import csv
import glob
import io
import os
import re

OUT_DIR = 'PLAN_E/g127_h10_h13'

# PM24 已登记数值（DEC-871，本项目的核对记录：Table 1 的 35 个 SF 逐值一致）
PM24 = {
    'modifier_pct': [0, 5, 10, 30],
    'Lu_La': [120.0, 15.0, 21.0, 15.0],   # 0/5/10/30%（氯辛烷/辛腈两套，取登记的代表值）
    'inner_sphere_H2O': 0,
}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    print("=" * 100)
    print("★ H10 的拆分：因果版本 vs 相关性版本")
    print("=" * 100)
    print("""
  **★ H10 的原始命题**：「**共萃取水**与**重端选择性平台**相关」。

  **★ 已知事实（PM24，本项目已逐值核对 35/35 一致）**：
  · 体系：TODGA 0.1 M / 3 M HNO₃ / n-十二烷 / O:A = 1:1 / 30 min
  · **唯一变量**：相改性剂（氯辛烷或辛腈，0 / 5 / 10 / 30%）
  · **Lu/La：120.0 → 15.0–21.0（8×）**；Eu/Nd 3.90 → 1.30（3×）；Ho/Eu 5.60 → 1.70（3.3×）
  · **FT-IR + UV-vis + TRLIFS 三法一致：内球配位不变、内球 H₂O = 0**

  **★ 逻辑判定**：
  · 若「水的存在」是平台的**必要前提**，则**平台高度不该在「内球水恒为零」的条件下移动**；
  · **实测：平台高度在全程内球水为零的条件下移动了 8×**
  ⇒ **「水（至少内球水）是平台的必要载体」这一因果版本【被排除】。**

  **★ 但必须区分两个版本（这是本轮的关键）**：

  | 版本 | 内容 | 状态 |
  |---|---|---|
  | **因果版** | 水是平台产生的**必要载体** | **已排除**（PM24：内球水恒为零而平台移动 8×）|
  | **相关版** | **总有机相水**与平台**数量上相关** | **未测**（需 KF / TGA）|

  **★ ⇒ H10 从「一个不可识别的整体」变为「因果版已排除 + 相关版未测」**。
  **★ 且相关版即便测出来，也只有「相关」意义** —— 因为 PM24 已证平台可被
  **非水** 变量（相改性剂）移动 ⇒ **水不可能是唯一决定因素**。
""")

    # ---------- H13(a)：酸度改变选择性 ----------
    print("=" * 100)
    print("★ H13 的拆分：水相竞争（已可判）vs 进料依赖（确需新实验）")
    print("=" * 100)

    print("\n  【H13(a) 水相竞争】用 Liu 2021 的 LI/LII 酸度扫描（30 点，L2）")
    src = glob.glob('PLAN_E/**/liu2021_table1_analysis.csv', recursive=True)
    if src:
        rows = list(csv.DictReader(open(src[0], encoding='utf-8-sig')))
        print("     数据：%s（%d 行）" % (src[0].replace('\\', '/'), len(rows)))
        print("     列：%s" % list(rows[0].keys()))
        # 尝试按酸度聚合 LI/LII 的 D 比值
        by = {}
        for r in rows:
            keys = {k.lower(): v for k, v in r.items()}
            acid = None
            for k, v in keys.items():
                if 'acid' in k or 'hno3' in k or '酸' in k:
                    acid = v
                    break
            lig = None
            for k, v in keys.items():
                if k in ('ligand', 'lig', '配体'):
                    lig = v
            d = None
            for k, v in keys.items():
                if k in ('d', 'd_nd', 'dnd', 'd_nd_iii'):
                    d = v
            if acid and lig and d:
                try:
                    by.setdefault(float(acid), {})[lig] = float(d)
                except ValueError:
                    pass
        # ★★ 关键口径修正：必须**固定配体浓度** L_M，否则会把 3 个浓度混在一起
        #    （本项目自己的条件是 L_M = 0.024 M ⇒ 取该值）
        L_FIX = 0.024
        byL = {}
        for r in rows:
            try:
                if abs(float(r['L_M']) - L_FIX) > 1e-9:
                    continue
                byL.setdefault(float(r['acid_M']), {})[r['ligand']] = float(r['D_Nd'])
            except (KeyError, ValueError):
                continue
        print("\n     ★ 固定 L_M = %.3f M（本项目自身条件）；该浓度下 %d 个酸度点"
              % (L_FIX, len(byL)))
        if byL:
            print("     %-10s %12s %12s %12s" % ("[HNO3]/M", "D(LI)", "D(LII)", "LI/LII"))
            ratios = []
            for a in sorted(byL):
                v = byL[a]
                ks = sorted(v)
                if len(ks) >= 2:
                    r = v[ks[0]] / v[ks[1]]
                    ratios.append((a, r))
                    print("     %-10.1f %12.4g %12.4g %12.3f"
                          % (a, v[ks[0]], v[ks[1]], r))
            if ratios:
                vals = [r for _, r in ratios]
                print("\n     ⇒ LI/LII 比值随酸度的跨度：**%.3f → %.3f（%.2f×）**"
                      % (min(vals), max(vals), max(vals) / min(vals)))
                inc = all(b >= a for a, b in zip(vals, vals[1:]))
                dec = all(b <= a for a, b in zip(vals, vals[1:]))
                print("     ⇒ 单调性：**%s**"
                      % ("单调升" if inc else ("单调降" if dec else "**非单调**")))
                print("""
     **★ 结论（H13(a)）**：**同一对同分异构体、同一介质，仅改变 [HNO₃]（即改变水相竞争条件），
     选择性就改变 %.2f×，且%s**
     ⇒ **「水相竞争确实改变选择性」—— 这一子命题【已被数据支持】。**
     **★ 但边界**：①只测 Nd 一个金属；②酸度改变同时改变 HNO₃ 共萃量、配体质子化、
     金属-硝酸根配位 ⇒ **不能把效应唯一归因于「竞争」**（与 DEC-921 同族的口径问题）。"""
                      % (max(vals) / min(vals),
                         "非单调（有峰）" if not (inc or dec) else "单调"))
    else:
        print("     ★ 未找到 liu2021_table1_analysis.csv ⇒ 改用已登记的 DEC-1094 数值")
        print("""
     **★ 已登记数值（DEC-1094）**：Liu 2021 的 LI/LII 比值
     **3.810（1 M）→ 3.200（2 M）→ 1.227（3 M）→ 2.716（4 M）→ 3.142（6 M）**
     ⇒ **跨度 3.81 → 1.23 = 3.1×，且非单调（3 M 处为最小值）**
     ⇒ **H13(a)「水相竞争改变选择性」获支持**（但只测 Nd、且不能唯一归因于「竞争」）。""")

    print("\n  【H13(b) 进料依赖】")
    print("""
     **★ 检索判定**：本项目**固定了水相组成**（3 M HNO₃、示踪浓度）⇒ **液-液体系内
     无用「进料组成 / 金属负荷」的受控扫描**。
     **★ 已有的相关数据及其口径问题**：
     · **Flores 2022（OSTI 1831687）**：摘要称「with **varying Ln feed concentrations**
       to study distribution ratios and loading characteristics」—— **但那是【树脂体系】的
       Dw（Table 1/2 与 Fig.4/5），不是液-液 D** ⇒ **口径不符**；
     · **Gergoric 2017**：用 NdFeB 真实浸出液（含 Fe/Al/Ni 基体）⇒ **是「混合基体」但没有
       与「纯镧系进料」的对照** ⇒ **不是受控扫描**。
     **⇒ H13(b)「进料依赖的受控扫描」确实【无数据】，需新实验。**

     **★ 且「结构效应分相解释」这一子命题可能本身不可操作** ——
     「分相」在本项目中未定义（是指「分离出结构效应与条件效应」？还是「相分离/三相」？）
     ⇒ **须先定义，否则它永远不可判**（这是 DEC-1044 的「③ 变量结构性纠缠」情形）。
""")

    # ---------- 汇总 ----------
    print("=" * 100)
    print("★ H10 / H13 的最终拆分")
    print("=" * 100)
    print("""
  | 假说 | 子命题 | 状态 | 依据 |
  |---|---|---|---|
  | **H10** | **因果版**（水是平台的必要载体）| **已排除** | PM24：内球水恒为 0 而平台移动 8× |
  | **H10** | **相关版**（总水与平台相关）| **未测** | 需 KF/TGA；且即便相关也只是伴随 |
  | **H13** | **(a) 水相竞争改变选择性** | **已支持** | Liu 2021：仅改 [HNO₃]，LI/LII 比值变 3.1×（非单调）|
  | **H13** | **(b) 进料依赖的受控扫描** | **无数据** | 液-液体系内无；树脂体系口径不符 |
  | **H13** | **(c) 「结构效应分相解释」** | **须先定义** | 「分相」未定义 ⇒ 结构性不可判 |

  **★ ⇒ 两个假说都不再是「一个整体的不可识别」**，而是各有 2–3 个子命题、
     **状态各异**。这符合 DEC-1044 的处置纪律：**「不可识别」必须拆解到子命题级**，
     否则会把「一部分可判、一部分不可判」错报为「全都不可判」。
""")

    md = os.path.join(OUT_DIR, 'H10_H13_SPLIT.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# H10 与 H13 的逻辑拆分\n\n")
        f.write("**生成**：`scripts/pe_g128_h10_h13_split.py`\n\n")
        f.write("## 一、H10：因果版 vs 相关版\n\n")
        f.write("**PM24**（ACS Omega 2024, `10.1021/acsomega.4c06084`）：TODGA 0.1 M / "
                "3 M HNO₃ / n-十二烷 / O:A=1:1；**唯一变量 = 相改性剂（0/5/10/30%）**；"
                "**Lu/La 120.0 → 15.0–21.0（8×）**；**三法一致：内球 H₂O = 0**。\n\n")
        f.write("| 版本 | 内容 | 状态 |\n|---|---|---|\n")
        f.write("| **因果版** | 水是平台产生的**必要载体** | **已排除** |\n")
        f.write("| **相关版** | **总有机相水**与平台数量相关 | **未测**（需 KF/TGA）|\n\n")
        f.write("**⇒ 逻辑**：若水是必要前提，平台不该在「内球水恒为零」时移动 8×；实测它移动了。\n\n")
        f.write("## 二、H13：三个子命题\n\n")
        f.write("| 子命题 | 状态 | 依据 |\n|---|---|---|\n")
        f.write("| (a) 水相竞争改变选择性 | **已支持** | Liu 2021：仅改 [HNO₃]，"
                "LI/LII 比值 3.81→1.23（3.1×，非单调）|\n")
        f.write("| (b) 进料依赖的受控扫描 | **无数据** | 液-液体系内无；"
                "Flores 2022 是树脂 Dw；Gergoric 是真实料液无对照 |\n")
        f.write("| (c) 「结构效应分相解释」 | **须先定义** | 「分相」未定义 ⇒ 结构性不可判 |\n\n")
        f.write("## 三、纪律依据\n\n")
        f.write("DEC-1044：「不可识别」必须拆解到子命题级，否则会把「一部分可判、"
                "一部分不可判」错报为「全都不可判」。\n")
    print("\n-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())