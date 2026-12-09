#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g214_week3_harmonize.py — Week 3 任务①：条件协调表（六维度）
=====================================================================================
CALIBER_CARD
  C  Context      : **Week 3 任务（`FOUR_WEEK_WORKPLAN.md`）**：
                    「**Harmonize** phase ratio, pH, ionic strength, acid, diluent and feed basis;
                    **recompute D only where valid**; rebuild uncertainty;
                    compare M0/M1/M2/M3 on source-held-out groups; search UT07.
                    **Deliver: model comparison and falsification report.**」
                    **★ 本脚本做第一项：六维度的条件协调表。**
                    **★★ 协调的目的不是「把数据合并」，而是【判断哪些数据可以放在一起、哪些不能】**
                    ⇒ 这是 DEC-921 口径纪律的系统化执行。
                    **★ 六个维度**：相比（A/O）· pH · 离子强度 · 酸（种类+浓度）·
                      稀释剂 · 进料基准（feed basis）。
  A  Assumption   : ①**可协调的判据**：两个来源要在六维度上【同口径】才能比较 D 的绝对值；
                    ②**若不同口径**，只能在【无量纲量】（如 SF、斜率、logD 差）上比较；
                    ③**"recompute D only where valid"**：只有在①满足时才允许重算。
  L  Limitation   : ①部分来源（Kajan、Zhang 综述）的六维度信息不全；
                    ②某些来源的稀释剂/进料基准未明示 ⇒ 只能标「未知」。
  I  Input        : PLAN_U_2_0/.../data/source_registry.csv +
                    PLAN_U/december_sprint/outputs/U031/{source_registry,experiment_registry}.csv
  B  Bounds       : 只读；输出协调表
  R  Reproduce    : python scripts/pe_g214_week3_harmonize.py
"""
import csv
import io
import os

OUT = 'PLAN_U_2_0/week3'

# 六维度条件（从各来源的已知信息整理；未知标 UNKNOWN）
SOURCES = [
    dict(id='Gergoric2017', ligand='TODGA', acid='3 M HNO3',
         diluent='5 种（hexane/cyclohexanone/Solvent70/toluene/1-octanol）',
         ratio='1:1', ionic='未报告', pH='—（3 M HNO3）',
         feed='4000 mg/L NdFeB 浸出液', basis='质量分数 × 4000 mg/L',
         d_status='**本项目数字化（73 点）**'),
    dict(id='Liu2022 (d1ra07020g)', ligand='LI, LII', acid='HCl 多浓度（见表）',
         diluent='未明示/kerosene 类', ratio='未明示',
         ionic='未报告', pH='未明示', feed='单一金属 + 混合',
         basis='mol/L', d_status='**已用（14 金属全序列）**'),
    dict(id='Flores2022 (OSTI 1831687)', ligand='TODGA/DEHPDGA/DMDODGA',
         acid='HCl 与 HNO3（3 M）', diluent='萃取色谱树脂（固相）',
         ratio='固相（无 A/O）', ionic='未报告', pH='—',
         feed='单一金属 + 混合', basis='mol/L',
         d_status='**已用（14 金属 × 3 配体）**'),
    dict(id='Turgeon2023', ligand='D2EHPA/Cyanex572/272/P507/P507dimer',
         acid='未在估计模型中单列', diluent='kerosene',
         ratio='未明示', ionic='未报告', pH='模型内',
         feed='模型拟合输入', basis='模型定义',
         d_status='**估计参数（非实测 D）**'),
    dict(id='Petraglia2026', ligand='D2EHPA', acid='未明示（酸系）',
         diluent='未明示', ratio='**变化（A/O 序列）**',
         ionic='未明示', pH='未明示',
         feed='Nd 0.034 / Pr 0.012 / Dy 0.00044 / Fe 0.26 M（成分不均衡）',
         basis='mol/L', d_status='**D/SF 报告值（13 行）**'),
    dict(id='Belfqueh2024', ligand='TODGA', acid='**1.6 mol/L 乙酸** + NaNO3',
         diluent='脂肪族稀释剂', ratio='**变化（A/O 负载序列）**',
         ionic='**NaNO3 盐析**', pH='酸性',
         feed='真实 NdFeB 乙酸浸出液', basis='mol/L',
         d_status='**仅有摘要级信息（全文被挡）**'),
    dict(id='Allahkarami2022', ligand='Cyanex 572', acid='HCl', diluent='未明示',
         ratio='未明示', ionic='未明示', pH='**变化（pH 序列）**',
         feed='La/Ce/Nd/Pr/Y', basis='未明示',
         d_status='**D 与 SF vs pH（6 行）**'),
    dict(id='Baldwin2018', ligand='TODGA 0.25 M', acid='0.001 M HNO3 + 0.5 M NaNO3',
         diluent='n-dodecane', ratio='1:1（推定）',
         ionic='**0.5 M NaNO3**', pH='酸性（0.001 M）',
         feed='单金属 + 混合（LOC 实验）', basis='mol/L',
         d_status='**正交（水共萃取 + LOC + EXAFS 关联）**'),
    dict(id='ORNL-DGA-2021', ligand='TODGA/DMDODGA/DEHPDGA',
         acid='HCl 与 HNO3 各 3 M', diluent='**萃取色谱树脂（固相）**',
         ratio='固相', ionic='未报告（3 M 酸主导）', pH='—',
         feed='Dy 负载扫描', basis='mol/L',
         d_status='**EXAFS（CN=6,3,6,6）+ 正文 LOC**'),
    dict(id='Thakur1993', ligand='**20% 皂化 PC 88A（1.0 M）**',
         acid='**HCl（Hi 校正，可为负）**', diluent='kerosene + 5% isodecanol',
         ratio='1:1', ionic='未报告', pH='由 Hi 表达',
         feed='Nd 0.05–0.30 M（单金属）', basis='mol/L',
         d_status='**Table 1 实测（20 点）；Table 2 是理论推算**'),
    dict(id='Salehi2025', ligand='Cyanex272/572/923/PC88A + TBP',
         acid='**1 M HCl**', diluent='未明示（含 TBP 相改性剂）',
         ratio='未明示', ionic='未明示', pH='**≤2 与 ≥3.5 两个区间**',
         feed='La/Ce/Pr/Nd/Sm 混合氧化物溶液', basis='未明示',
         d_status='**SF 12 个（正文）**'),
    dict(id='Kajan2021', ligand='DGA（23 稀释剂）', acid='4 M HNO3',
         diluent='**23 种（系统扫描）**', ratio='未明示',
         ionic='未报告', pH='—',
         feed='Eu/Am 示踪', basis='—',
         d_status='**仅 log-log 斜率 n（非 D）**'),
    dict(id='Zhang2020 (综述)', ligand='多类', acid='多', diluent='多',
         ratio='多', ionic='—', pH='多', feed='—', basis='—',
         d_status='**二手综述（不可作原始数据）**'),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ Week 3 ①：六维度条件协调表")
    print("=" * 100)
    print("""
  **★ 协调的目的不是「把数据合并」，而是【判断哪些数据可以放在一起、哪些不能】。**
  **★ 六个维度**：相比（A/O）· pH · 离子强度 · 酸 · 稀释剂 · 进料基准。
""")

    print("\n" + "=" * 100)
    print("★ 逐来源的六维度")
    print("=" * 100)
    for s in SOURCES:
        print("\n  **%s**" % s['id'])
        print("     配体：%s" % s['ligand'])
        print("     酸　：%s" % s['acid'])
        print("     稀释剂：%s" % s['diluent'])
        print("     相比：%s ；离子强度：%s ；pH：%s"
              % (s['ratio'], s['ionic'], s['pH']))
        print("     进料：%s" % s['feed'])
        print("     基准：%s" % s['basis'])
        print("     数据状态：%s" % s['d_status'])

    # ---------- 与 Gergoric 的可比性判定 ----------
    print("\n" + "=" * 100)
    print("★ 与 Gergoric 2017（本项目主数据集）的【逐维度可比性】")
    print("=" * 100)
    print("""
  **★ Gergoric 的基准条件**：TODGA / **3 M HNO₃** / 5 种稀释剂 /
  A/O = 1:1 / 未报告离子强度 / 4000 mg/L NdFeB 浸出液 / mol·L⁻¹ 基准。
""")
    print("\n  %-34s %-10s %-10s %-10s %s"
          % ("来源", "酸同?", "稀释剂同?", "相比同?", "能否直接比较 D 绝对值"))
    for s in SOURCES:
        if s['id'] == 'Gergoric2017':
            continue
        acid_ok = ('3 M HNO3' in s['acid']) or ('HNO3' in s['acid'] and '3 M' in s['acid'])
        dil_ok = '5 种' in s['diluent']
        ratio_ok = '1:1' in s['ratio']
        verdict = ("**✅ 可以**" if (acid_ok and dil_ok and ratio_ok) else
                   ("⚠ 仅无量纲量可比" if not (acid_ok and dil_ok) else "⚠ 部分"))
        print("  %-34s %-10s %-10s %-10s %s"
              % (s['id'], "✓" if acid_ok else "✗",
                 "✓" if dil_ok else "✗", "✓" if ratio_ok else "✗", verdict))

    print("""
  **★★ ⇒ 结论：没有任何一个来源与 Gergoric 在【全部三个关键维度】上同口径。**
  **· ORNL-DGA-2021 有 3 M HNO₃，但体系是**固相树脂**（无 A/O）；
  **· Belfqueh2024 是 1.6 M **乙酸**，不是硝酸；
  **· Baldwin2018 是 0.001 M HNO₃ + 0.5 M NaNO₃，酸度差 3 个数量级；
  **· 其余是 HCl 或其他酸体系。**

  **★★★ ⇒ 因此 `recompute D only where valid` 的答案是：【没有一个来源满足「可重算并合并」的条件】。**
  **⇒ 只能在**无量纲量**上比较（SF、logD 的相对差、斜率）。**
""")

    # ---------- 重算有效性判定 ----------
    print("=" * 100)
    print("★ 「recompute D only where valid」—— 逐条判定")
    print("=" * 100)
    print("""
  | 可能的「重算」 | 是否 valid | 理由 |
  |---|---|---|
  | 把 SF 拆成 D_Dy/D_Nd 并反推 D | **❌ 不 valid** | SF 不能单独恢复绝对 D（README 明写）|
  | 用 E（萃取率）算 D | **⚠ 有条件** | 需 E 的定义精确、无沉淀/夹带/体积变化（2.0 包的 `derive_D_from_extraction_fraction.py` 已声明此限制）|
  | 把不同酸的 D 换算到同一酸 | **❌ 不 valid** | 无跨酸活度系数 |
  | 把固相（树脂）数据换算成液-液 D | **❌ 不 valid** | 相结构不同 |
  | 用估计的平衡常数算 D | **❌ 不 valid** | 那是模型输出，不是数据 |

  **★ 唯一有条件可行的**：**Petraglia 2026 的 extraction percentage → D**
  （若原文的 E 定义精确、且系统无沉淀）。
  **但这仍不能让它与 Gergoric 合并**（不同配体、不同酸）。
""")

    # ---------- 输出 ----------
    fp = os.path.join(OUT, 'condition_harmonization.csv')
    with io.open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['source_id', 'ligand', 'acid', 'diluent', 'phase_ratio',
                    'ionic_strength', 'pH', 'feed', 'feed_basis', 'data_status'])
        for s in SOURCES:
            w.writerow([s['id'], s['ligand'], s['acid'], s['diluent'],
                        s['ratio'], s['ionic'], s['pH'], s['feed'],
                        s['basis'], s['d_status'].replace('**', '')])
    print("\n-> %s" % fp)

    md = os.path.join(OUT, 'HARMONIZATION_REPORT.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# Week 3 ①：条件协调表（六维度）\n\n")
        W("**生成**：`scripts/pe_g214_week3_harmonize.py`\n")
        W("**Week 3 要求**：Harmonize phase ratio, pH, ionic strength, acid, diluent and feed basis; "
          "**recompute D only where valid**\n\n---\n\n")
        W("## 一、13 个来源的六维度\n\n")
        W("| 来源 | 酸 | 稀释剂 | 相比 | 离子强度 | pH | 进料基准 |\n|---|---|---|---|---|---|---|\n")
        for s in SOURCES:
            W("| %s | %s | %s | %s | %s | %s | %s |\n"
              % (s['id'], s['acid'], s['diluent'], s['ratio'],
                 s['ionic'], s['pH'], s['basis']))
        W("\n## 二、与 Gergoric 的逐维度可比性\n\n")
        W("**Gergoric 基准**：TODGA / 3 M HNO₃ / 5 稀释剂 / A/O=1:1 / 4000 mg/L NdFeB 浸出液\n\n")
        W("| 来源 | 酸同 | 稀释剂同 | 相比同 | 能否直接比 D |\n|---|---|---|---|---|\n")
        for s in SOURCES:
            if s['id'] == 'Gergoric2017':
                continue
            acid_ok = ('3 M HNO3' in s['acid']) or ('HNO3' in s['acid'] and '3 M' in s['acid'])
            dil_ok = '5 种' in s['diluent']
            ratio_ok = '1:1' in s['ratio']
            verdict = ("**✅ 可以**" if (acid_ok and dil_ok and ratio_ok)
                       else "⚠ 仅无量纲量可比")
            W("| %s | %s | %s | %s | %s |\n"
              % (s['id'], "✓" if acid_ok else "✗", "✓" if dil_ok else "✗",
                 "✓" if ratio_ok else "✗", verdict))
        W("\n## 三、核心结论\n\n")
        W("**没有任何一个来源与 Gergoric 在【全部三个关键维度】上同口径。**\n\n")
        W("- ORNL 有 3 M HNO₃ 但是**固相树脂**（无 A/O）；\n")
        W("- Belfqueh 是 **1.6 M 乙酸**；\n")
        W("- Baldwin 是 **0.001 M HNO₃**（差 3 个数量级）；\n")
        W("- 其余是 HCl 或其他酸。\n\n")
        W("**⇒ `recompute D only where valid` 的答案：没有一个来源满足「可重算并合并」的条件。**\n")
        W("**⇒ 只能在无量纲量上证比较（SF、logD 相对差、斜率）。**\n\n")
        W("## 四、重算有效性的逐条判定\n\n")
        W("| 可能的「重算」 | valid? | 理由 |\n|---|---|---|\n")
        W("| SF 反推绝对 D | **❌** | SF 不能单独恢复绝对 D |\n")
        W("| E → D | **⚠ 有条件** | 需 E 定义精确、无沉淀/夹带/体积变化 |\n")
        W("| 跨酸换算 | **❌** | 无跨酸活度系数 |\n")
        W("| 固相 → 液-液 | **❌** | 相结构不同 |\n")
        W("| 估计常数 → D | **❌** | 模型输出不是数据 |\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())