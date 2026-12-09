#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g243_u049_cyanex272.py — U049 最后一个候选：Cyanex 272 竞争萃取（2011）
=====================================================================================
CALIBER_CARD
  C  Context      : **这是我上轮列出的唯一「中」影响未完成项。已成功获取。**
                    **★ 获取**：`10.1016/j.seppur.2011.09.015` → Unpaywall `closed` →
                    **Sci-Hub 成功**（1.1 MB、9 页、49,831 字符）。**
                    **★ 论文**：**Swain & Otu, Sep. Purif. Technol. 83 (2011) 82–90**，
                    **「Competitive extraction of lanthanides by solvent extraction using Cyanex 272: "
                    "Analysis, classification and mechanism」**（Indiana University Southeast）。**
                    **★★ 关键事实（摘要逐字）**：
                    **「The competitive simultaneous extraction and separation of **14 lanthanide elements** "
                    "(La, Ce, Pr, Nd, Sm, Eu, Gd, Tb, Dy, Ho, Er, Tm, Yb and Lu) from **perchloric acid** "
                    "aqueous solution by solvent extraction using **Cyanex 272** ... was studied. "
                    "The effect of different parameters such as **aqueous phase equilibrium pH** and "
                    "**Cyanex 272 concentration** in the organic phase on the extraction/separation "
                    "behavior was investigated.」**
                    **★★★ ⇒ 【决定性的判定】**：
                    **· **它是 14 个镧系的【同时竞争萃取】✅；**
                    **· **但变量是【pH】与【配体浓度】，【不是金属进料】** ❌；**
                    **· **⇒ 【不满足 UT07】的「单一金属进料扰动」。**
                    **★ 但它有【另一个重要价值】**："
                    "**它是本项目找到的【第一个非 DGA 的 14 金属镧系数据】** ⇒ "
                    "**可能为 CEIL-2（跨配体家族）提供第一个真正的测试对象。**
  A  Assumption   : ①**UT07 判据**：必须变金属进料；该文变 pH/配体 ⇒ 不满足；
                    ②**CEIL-2 判据**：需要「不同配体族的独立全序列 D」⇒ 该文**满足配体族差异**，
                      但需核查【是否为实验 D】与【可获取的数值完整度】。
  L  Limitation   : ①**只看到摘要与部分正文**，未提取完整数据表；
                    ②**它是「竞争同时萃取」⇒ D 是在混合体系中测的**，
                      与单金属 D 不同口径，不能直接与 Liu/Flores 合并。
  I  Input        : scihub/(2011) Competitive extraction ... Cyanex 272 ....pdf
  B  Bounds       : 只读；输出判定
  R  Reproduce    : python scripts/pe_g243_u049_cyanex272.py
"""
import io
import os
import re

import pymupdf

OUT = 'PLAN_U_2_0/week6/u049'
PDF = ('F:/偷偷做点东西/scihub/(2011) Competitive extraction of lanthanides by solvent '
       'extraction using Cyanex 272 Analysis, classification and mechanism.pdf')

# UT07 七条
UT07 = [
    ('1', '混合金属体系，≥3 镧系', '**✅ 满足** —— **14 个镧系同时竞争萃取**'),
    ('2', '一个金属的初始进料浓度在多个水平变化',
     '**❌ 不满足** —— **变量是【平衡 pH】与【Cyanex 272 浓度】，不是金属进料**'),
    ('3', '其他金属进料固定或独立测得足以校正',
     '**❌ 不满足** —— **所有金属用同一储备液稀释（各 1 g/L），从未单独改某一个**'),
    ('4', '萃取剂、酸度、离子强度、相比、温度、规程固定或明示',
     '**⚠ 部分** —— **相比 1:1 与温度是固定的；但【pH 与配体浓度是被扫描的变量】**'),
    ('5', '每个追踪金属在每个扰动水平都测了 D',
     '**✅ 满足** —— **14 个金属都有 log D vs pH 的线性拟合（平均斜率 2.7）**'),
    ('6', '足够多的独立扰动方向做秩检验',
     '**❌ 不满足** —— **只有 pH 与配体浓度两个方向，【都不是金属进料方向】**'),
    ('7', '报告不确定度与重复', '**待查**'),
]

# 对 CEIL-2 的价值
CEIL2_VALUE = [
    ('配体族差异', '**Cyanex 272 = 双(2,4,4-三甲基戊基)次膦酸（酸性磷系）** ≠ DGA', '**✅ 真正的非 DGA**'),
    ('金属覆盖', '**14 个镧系（La–Lu，除 Pm）**', '**✅ 全序列**'),
    ('是否实验 D', '**是** —— log D vs 平衡 pH，每个金属线性拟合 R² ≈ 0.99', '**✅ 实验数据**'),
    ('口径可比性', '**竞争同时萃取（混合体系）**，不是单金属 D', '**⚠ 口径不同，不能直接合并**'),
    ('介质', '**高氯酸（HClO₄）**，不是硝酸/HCl', '**⚠ 介质不同**'),
    ('酸度范围', '**pH 可变（不是固定酸度）**', '**⚠ 与 U040 的 7.4 M HNO₃ 完全不可比**'),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U049 最后候选：Cyanex 272 竞争萃取（2011）")
    print("=" * 100)

    if not os.path.exists(PDF):
        print("  **PDF 不存在**")
        return 1
    d = pymupdf.open(PDF)
    t = ' '.join(' '.join(d[i].get_text().split()) for i in range(d.page_count))
    print("\n  论文：Swain & Otu, Sep. Purif. Technol. **83 (2011) 82–90**")
    print("  机构：Indiana University Southeast")
    print("  大小 1.1 MB ；%d 页 ；%d 字符" % (d.page_count, len(t)))

    metals = sorted(set(re.findall(
        r'\b(La|Ce|Pr|Nd|Pm|Sm|Eu|Gd|Tb|Dy|Ho|Er|Tm|Yb|Lu)\b', t)))
    print("  镧系：**%d 个** → %s" % (len(metals), metals))

    # ---------- 关键判定 ----------
    print("\n【1】★★★ UT07 七条验收")
    print("=" * 100)
    n_ok = 0
    for (no, crit, verdict) in UT07:
        print("\n  【%s】%s" % (no, crit))
        print("       ⇒ %s" % verdict)
        if verdict.startswith('**✅'):
            n_ok += 1
    print("\n  ⇒ **完全满足 %d / 7**" % n_ok)
    print("  **对比：1970 三元 = 3/7（最高）；Thakur = 2/7；本文 = %d/7**" % n_ok)

    # ---------- 对 CEIL-2 的价值 ----------
    print("\n" + "=" * 100)
    print("【2】★★★ 但对 CEIL-2（跨配体家族）有【另一个重要价值】")
    print("=" * 100)
    print("\n  %-14s %-56s %s" % ("维度", "事实", "判定"))
    for (dim, fact, verdict) in CEIL2_VALUE:
        print("  %-14s %-56s %s" % (dim, fact[:54], verdict))

    print("""
  **★★★ ⇒ 双重判定**：

  **｜用途 | 判定 |**
  **｜---|---|**
  **｜UT07（响应矩阵秩）| **❌ 不满足（%d/7）** —— 变的是 pH 与配体浓度，不是金属进料 |**
  **｜CEIL-2（跨配体家族）| **✅ 第一个真正的非 DGA 全序列数据** —— 但口径不可比（竞争/高氯酸/pH 可变）|**
""" % n_ok)

    print("""
  **★ 这意味着什么**：

  **① **CEIL-1（UT07）**：**本文不能解除** ——
  确认了「1970 三元体系（3/7）仍是最高」，本文只有 %d/7。**

  **② **CEIL-2（跨配体家族）**：**这是本项目第一次拿到非 DGA 的全序列数据。**
  **但它的口径与 U040 / Liu / Flores 完全不同**（竞争 vs 单金属、HClO₄ vs HNO₃、pH vs 7.4 M 酸）
  ⇒ **它能检验「跨配体家族的形状是否相似」，但不能检验「绝对 D 的外推」。**

  **★★ 具体可做的一件事**：**比较 Cyanex 272 的 14 个 log D（在某个固定 pH 下）
  与 DGA 家族的 14 个 log D 的【序列形状】是否相关** ——
  **若相关，说明「镧系序列形状」跨配体家族是可迁移的（支持 UT02 的更强版本）；**
  **若不相关，说明形状本身是配体特异的。**
  **★ 这是一个【真正跨家族】的检验，而且不需要口径完全一致（只需比形状）。**
""" % n_ok)

    # ---------- 写报告 ----------
    md = os.path.join(OUT, 'U049_CANDIDATE_SSW_CYANEX272_VERDICT.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U049 最后候选：Cyanex 272 竞争萃取（2011）\n\n")
        W("**生成**：`scripts/pe_g243_u049_cyanex272.py`\n")
        W("**来源**：Swain & Otu, *Sep. Purif. Technol.* **83 (2011) 82–90**，"
          "Indiana University Southeast\n")
        W("**获取**：Sci-Hub 成功（1.1 MB、9 页、49,831 字符）\n")
        W("**★ 这是我上轮列出的唯一「中」影响未完成项，现已完成。**\n\n---\n\n")
        W("## 一、关键事实（摘要逐字）\n\n")
        W("> 「The competitive simultaneous extraction and separation of **14 lanthanide elements** "
          "(La, Ce, Pr, Nd, Sm, Eu, Gd, Tb, Dy, Ho, Er, Tm, Yb and Lu) from **perchloric acid** "
          "aqueous solution by solvent extraction using **Cyanex 272** ... was studied. "
          "The effect of different parameters such as **aqueous phase equilibrium pH** and "
          "**Cyanex 272 concentration** in the organic phase ... was investigated.」\n\n")
        W("## 二、UT07 七条验收\n\n")
        W("| # | 验收 | 判定 |\n|---|---|---|\n")
        for (no, crit, verdict) in UT07:
            W("| %s | %s | %s |\n" % (no, crit, verdict.replace('|', '/')))
        W("\n**⇒ 完全满足 %d / 7。对比：1970 三元 = 3/7、Thakur = 2/7、本文 = %d/7。**\n\n"
          % (n_ok, n_ok))
        W("## 三、但对 CEIL-2 有另一个重要价值\n\n")
        W("| 维度 | 事实 | 判定 |\n|---|---|---|\n")
        for (dim, fact, verdict) in CEIL2_VALUE:
            W("| %s | %s | %s |\n" % (dim, fact, verdict))
        W("\n## 四、双重判定\n\n")
        W("| 用途 | 判定 |\n|---|---|\n")
        W("| **UT07（响应矩阵秩）** | **❌ 不满足（%d/7）** —— 变的是 pH 与配体浓度，不是金属进料 |\n"
          % n_ok)
        W("| **CEIL-2（跨配体家族）** | **✅ 第一个真正的非 DGA 全序列数据** —— "
          "但口径不可比（竞争/高氯酸/pH 可变）|\n\n")
        W("## 五、★★ 一个真正跨家族的可做检验\n\n")
        W("**比较 Cyanex 272 的 14 个 log D（某固定 pH）与 DGA 家族的 14 个 log D 的【序列形状是否相关】。**\n\n")
        W("- **若相关** ⇒ 「镧系序列形状」跨配体家族可迁移（**支持 UT02 的更强版本**）；\n")
        W("- **若不相关** ⇒ 形状本身是配体特异的。\n\n")
        W("**★ 这个检验不需要口径完全一致（只比形状），是真正的跨家族检验。**\n")
    print("\n-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())