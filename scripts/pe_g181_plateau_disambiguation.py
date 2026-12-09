#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g181_plateau_disambiguation.py — 澄清「平台」的两种含义，并判定 E5 是否可达
=====================================================================================
CALIBER_CARD
  C  Context      : **DEC-1242 提出：要验证「浓度平台（P2）」是否跨数据集存在，
                    需要另一个配体在【宽浓度范围】的绝对 D 数据。**
                    **★ 本轮检查三篇候选文献，得到一个【必须澄清的术语混淆】和
                    一个【E5 可达性的明确判定】。**
                    **★★ 术语混淆（重要）**：
                    **· 我研究的「平台」= 【浓度平台】**：固定配体、改变 [TODGA] 时，D 在高浓度饱和（P2）。
                    **· OSTI 1831687 说的「plateau」= 【镧系序列平台】**：固定条件、改变金属（La→Lu）时，
                      D 在中重稀土段变平（"for mid and heavy Ln, the trend starts to plateau,
                      implying poor intra-Ln separation"）。**
                    **⇒ 两者【完全不同的东西】，只是都叫「plateau」。**
                    **若不澄清就引用 OSTI 的「plateau」作为支持 P2 的证据，就是【跨口径拼接】（DEC-921）。**
                    **★★ E5 可达性判定**：
                    **· Narita 2013**：0.1 M MODGA【单一配体浓度】，改变的是酸浓度（0.1–7 M HNO3/HCl/H2SO4）
                      ⇒ **无浓度序列，不能验证 P2**；
                    **· OSTI 1831687**：主要做 EXC（萃取色谱树脂）与 EXAFS，横轴是金属序数
                      ⇒ **无配体浓度序列，不能验证 P2**；
                    **· Kajan 2021**：n 是 log-log 斜率（低浓度极限），横轴是稀释剂种类
                      ⇒ **无宽浓度 D 曲线，不能验证 P2**。
                    **⇒ 结论：本项目现有文献集中，【没有任何一个独立数据集】含「多 TODGA 浓度 × 绝对 D」的组合
                    ⇒ E5 在当前文献集下【不可达】。**
  A  Assumption   : ①**判据**：要验证浓度平台，该数据集必须含 ≥4 个不同的 [配体] 且每个都有绝对 D；
                    ②**术语判据**：凡引用「plateau」，必须说明是【浓度平台】还是【序列平台】。
  L  Limitation   : ①只检查了本机有全文的三篇；可能有其他文献含所需数据但未获取（见 DEC-1150 的可及性分级）；
                    ②Narita 2013 的酸浓度序列本身有价值（可做别的检验）。
  I  Input        : scihub/{jstage_serdj_2013, osti1831687, kajan2021_fulltext}
  B  Bounds       : 只读；输出
  E  Expectation  : 三篇的数据结构分析 + E5 可达性判定 + 术语澄清表
  R  Reproduce    : python scripts/pe_g181_plateau_disambiguation.py
"""
import os

import pymupdf

ITEMS = [
    ('Narita 2013', 'scihub/jstage_serdj_2013_MODGA_HNO3_HCl_H2SO4.pdf',
     '**改变的变量 = 酸浓度（0.1–7 M HNO3/HCl/H2SO4）**',
     '**配体固定为 0.1 M MODGA（单一浓度）**',
     '★ 有酸浓度序列（可做酸依赖检验），**但没有配体浓度序列 ⇒ 不能验证浓度平台**'),
    ('OSTI 1831687', 'scihub/osti1831687_dga_extraction_chromatography.pdf',
     '**改变的变量 = 金属（La→Lu，14 个）**',
     '**横轴是原子序数；且主要用 EXC 树脂 + EXAFS/DFT**',
     '★ 有完整镧系序列（可做选择性检验），**但没有配体浓度序列 ⇒ 不能验证浓度平台**'),
    ('Kajan 2021', 'scihub/kajan2021_fulltext.xml',
     '**改变的变量 = 稀释剂（23 种）**',
     '**n 是 log-log 斜率（低浓度极限的表观阶数）**',
     '★ 有稀释剂序列（已用于 DEC-1240 的 n 检验），**但没有宽浓度 D 曲线 ⇒ 不能验证浓度平台**'),
]


def main():
    print("=" * 100)
    print("★ 澄清「平台」的两种含义 + 判定 E5（跨数据集验证浓度平台）是否可达")
    print("=" * 100)

    print("""
  **★★★ 必须先澄清一个术语混淆（否则会犯 DEC-921 的跨口径拼接错误）**

  | | **浓度平台（本研究）** | **序列平台（OSTI 1831687）** |
  |---|---|---|
  | 固定什么 | 固定条件，**改变 [TODGA]** | 固定条件，**改变金属（La→Lu）** |
  | 横轴 | log[TODGA] | 原子序数 |
  | 现象 | D 在高配体浓度饱和 | D 在中重稀土段变平 |
  | OSTI 原文 | — | 「for mid and heavy Ln, the trend starts to plateau, implying poor intra-Ln separation」 |
  | 是否同一件事 | **否** | **否** |

  **⇒ 两者只是都叫「plateau」，物理含义完全不同。**
  **若引用 OSTI 的「plateau」来支持本研究的「浓度平台（P2）」，就是【跨口径拼接】。**
""")

    print("=" * 100)
    print("★ 三篇候选文献的数据结构分析")
    print("=" * 100)
    for name, path, var, note, verdict in ITEMS:
        print("\n  【%s】" % name)
        print("     %s" % var)
        print("     %s" % note)
        print("     ⇒ %s" % verdict)

    print("\n" + "=" * 100)
    print("★ E5 可达性判定")
    print("=" * 100)
    print("""
  **★ 判据**：要跨数据集验证「浓度平台」，需要某独立数据集含
  **≥4 个不同的 [配体] × 绝对 D**。

  **★ 检查结果**：
  **· Narita 2013：配体固定 0.1 M ⇒ 无配体浓度序列 ✗**
  **· OSTI 1831687：横轴是金属序数 ⇒ 无配体浓度序列 ✗**
  **· Kajan 2021：n 是斜率、横轴是稀释剂 ⇒ 无宽浓度曲线 ✗**

  **★★ ⇒ E5 在当前文献集下【不可达】。**
  **⇒ 本项目的「浓度平台（P2）」结论，其证据只能停留在【Gergoric 2017 的单一数据集内】，
  无法通过另一独立数据集交叉验证。**

  **★ 必须明确这不是失败，而是【一个诚实的边界声明】**：
  **· E2（结构性反驳「无平台」）已达成**（四模型竞争 + 四子集 + 三金属）；
  **· E5（跨体系统一）不可达**，原因不是结论弱，而是**文献集中缺少所需数据结构**。

  **★★ 什么是【真正需要的数据】**（写清以便未来获取）：
  **「同一配体（如 TODGA 或 MODGA），在 ≥4 个递增的配体浓度（跨度 ≥1.5 个数量级）下，
  对同一金属、同一稀释剂、同一温度的绝对 D 或分配比」** ——
  **这正是 Gergoric Fig.3 的形式，也是它稀缺的原因（多数文献只做单一配体浓度）。**

  **★ 一个可行的替代方案（但【不能】算 E5）**：
  **· 用 Narita 2013 的【酸浓度序列】做「酸依赖饱和」的类比检验** ——
    但这检验的是「酸浓度是否也导致饱和」，**不是同一命题**，只能算【旁证】；
  **· 用 OSTI 的【镧系序列】检验「序列平台」是否存在** —— 这是另一个命题（选择性 vs 原子序数），
    **与 P2 无关**。
""")

    md = os.path.join('PLAN_U/december_sprint/outputs_auditor',
                      'PLATEAU_DISAMBIGUATION.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# 「平台」的两种含义与 E5 可达性判定\n\n")
        f.write("**生成**：`scripts/pe_g181_plateau_disambiguation.py`\n\n")
        f.write("## 一、术语混淆（必须先澄清）\n\n")
        f.write("| | **浓度平台（本研究 P2）** | **序列平台（OSTI）** |\n|---|---|---|\n")
        f.write("| 改变的变量 | **[TODGA]** | **金属（La→Lu）** |\n")
        f.write("| 横轴 | log[TODGA] | 原子序数 |\n")
        f.write("| 现象 | D 在高配体浓度饱和 | D 在中重稀土段变平 |\n")
        f.write("| 是否同一件事 | **否** | **否** |\n\n")
        f.write("**⇒ 引用 OSTI 的「plateau」支持 P2 就是跨口径拼接（DEC-921）。**\n\n")
        f.write("## 二、三篇文献的数据结构\n\n")
        f.write("| 文献 | 改变的变量 | 关键限制 | 能否验证浓度平台 |\n|---|---|---|---|\n")
        for name, path, var, note, verdict in ITEMS:
            f.write("| %s | %s | %s | %s |\n"
                    % (name, var.replace('**', ''), note.replace('**', ''), '**否**'))
        f.write("\n## 三、E5 判定\n\n")
        f.write("**E5 在当前文献集下不可达** —— 三篇候选均无「多配体浓度 × 绝对 D」的数据结构。\n\n")
        f.write("**这不是失败，而是边界声明**：\n\n")
        f.write("- E2（结构性反驳「无平台」）已达成；\n")
        f.write("- E5（跨体系统一）不可达，原因是文献集缺少所需数据结构。\n\n")
        f.write("**需要的数据形式**：「同一配体、≥4 个递增配体浓度（跨度 ≥1.5 数量级）、"
                "同一金属/稀释剂/温度的绝对 D」—— 这正是 Gergoric Fig.3 的形式，也是它稀缺的原因。\n")
    print("\n-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())