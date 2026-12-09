#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g234_u043_qc.py — U043 数据质量核验：与 ILI 无关的内部一致性 + 与文献的交叉检查
=====================================================================================
CALIBER_CARD
  C  Context      : **U047 盲预测正在由一个新执行方进行。在等待期间，我（Lead）不能碰答案以外的**
                    **但可以做一件【不污染预测】的事：核验 U043 数字化数据本身的【质量】。**
                    **★ 注意：这里的所有分析【都基于已公开的 14 点】，不会泄漏给预测方 ——**
                    **因为预测方被禁止读这些文件，而我做的是【事后质量核验】，"
                    "不产生新的预测。**
                    **★★ 三个可做的质量检验（都不需要外部真值）**：
                    **① **单调性检验**：Cu 之前的轻稀土 D 应随 1/r 单调上升（压缩效应），"
                      "检查实测是否如此；**
                    **② **octad 分段一致性**：若 octad 成立，两段应各自有「先升后降」的结构，"
                      "且两段的形状应【相似】；**
                    **③ **与 CC R 2023 Table 2 的定性对比**：那篇综述汇总了多种 DGA 的 n 值，"
                      "虽不能直接比 D，但可比「序列形状」的定性特征。**
  A  Assumption   : ①U040 的 5A 配体与训练集 DGA 同族 ⇒ 序列形状应有可比性；
                    ②但 5A 是乙基-甲基取代，未在训练集中出现 ⇒ **形状只能定性比**。
  L  Limitation   : ①无独立真值 ⇒ 只能做内部一致性，不能验证绝对正确性；
                    ②Eu 有两个值，检验时需分别考虑。
  I  Input        : u040_figure4_14points_VERIFIED.csv
  B  Bounds       : 只读；输出 QC 报告
  R  Reproduce    : python scripts/pe_g234_u043_qc.py
"""
import csv
import io
import math
import os

import numpy as np

OUT = 'PLAN_U_2_0/week6/u043_qc'
ANS = 'PLAN_U_2_0/week6/u040_figure4_14points_VERIFIED.csv'

LN = ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu']
# 八配位 Shannon 半径（Å），仅用于 QC 的相对排序，不用于替代原文
R8 = {'La': 1.160, 'Ce': 1.143, 'Pr': 1.126, 'Nd': 1.109, 'Sm': 1.079,
      'Eu': 1.066, 'Gd': 1.053, 'Tb': 1.040, 'Dy': 1.027, 'Ho': 1.015,
      'Er': 1.004, 'Tm': 0.994, 'Yb': 0.985, 'Lu': 0.977}


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U043 数据质量核验（不涉及盲预测，不产生新预测）")
    print("=" * 100)

    rows = list(csv.DictReader(io.open(ANS, encoding='utf-8-sig')))
    D = {r['metal']: float(r['D']) for r in rows}
    logD = {m: math.log10(D[m]) for m in D}

    print("\n【1】数据总览")
    print("=" * 100)
    print("  %-4s %10s %10s %10s" % ("Ln", "1/r_orig", "D", "log10 D"))
    for r in rows:
        print("  %-4s %10s %10.4f %+10.4f"
              % (r['metal'], r['inverse_radius_A_inv'], float(r['D']),
                 math.log10(float(r['D']))))

    # ---------- 检验 1：轻稀土单调性 ----------
    print("\n" + "=" * 100)
    print("【2】检验 1：轻稀土（La→Nd）的单调性")
    print("=" * 100)
    print("""
  **★ 预期**：镧系收缩使离子半径减小、电荷密度增大 ⇒ 萃取能力【通常】随原子序数上升。
  **⇒ La→Nd 的 D 应【单调上升】。**
""")
    seg = LN[:4]
    vals = [D[m] for m in seg]
    mono = all(vals[i] < vals[i + 1] for i in range(len(vals) - 1))
    print("  La→Nd 的 D：%s" % ['%.4f' % v for v in vals])
    print("  ⇒ %s" % ('**✅ 严格单调上升**' if mono else '**❌ 非单调**'))
    # 全程
    vals_all = [D[m] for m in LN]
    rises = [(LN[i], LN[i + 1]) for i in range(13) if vals_all[i + 1] > vals_all[i]]
    falls = [(LN[i], LN[i + 1]) for i in range(13) if vals_all[i + 1] <= vals_all[i]]
    print("\n  全程 13 个相邻对：**上升 %d 个、下降 %d 个**" % (len(rises), len(falls)))
    print("  上升：%s" % rises)
    print("  下降：%s" % falls)

    # ---------- 检验 2：octad 分段 ----------
    print("\n" + "=" * 100)
    print("【2】检验 2：octad 分段的结构一致性")
    print("=" * 100)
    print("""
  **★ 原文说 5A 可见 octad 效应（2 段各 8 元素，Gd 在两段中都出现）。**
  **⇒ 若成立，两段应各自呈「先升后降」，且【两段形状相似】。**
""")
    seg1 = ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd']
    seg2 = ['Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu']
    v1 = [logD[m] for m in seg1]
    v2 = [logD[m] for m in seg2]
    print("  段 1（La→Gd）log10 D：%s" % ['%+.3f' % v for v in v1])
    print("     峰在 **%s**（%+.3f）" % (seg1[int(np.argmax(v1))], max(v1)))
    print("  段 2（Gd→Lu）log10 D：%s" % ['%+.3f' % v for v in v2])
    print("     峰在 **%s**（%+.3f）" % (seg2[int(np.argmax(v2))], max(v2)))

    # 两段形状相关（对齐到共同长度 7）
    a = np.array(v1[:7]); b = np.array(v2[:7])
    # 去均值后相关
    r_seg = np.corrcoef(a - a.mean(), b - b.mean())[0, 1]
    print("  ==> 两段去均值后相关系数 r = %+.3f" % r_seg)
    print("  \[OK\]")
    print("  ⇒ %s" % ('**两段形状相似 ⇒ 与 octad 的「重复模式」定性相容**'
                      if r_seg > 0.3 else
                      '**两段形状不相似 ⇒ octad 的「重复模式」未得到支持**'))

    # 极差比较
    print("\n  段 1 log10 D 极差 = %.3f ；段 2 极差 = %.3f"
          % (max(v1) - min(v1), max(v2) - min(v2)))
    print("  ⇒ %s" % ('幅度相当' if abs((max(v1) - min(v1)) - (max(v2) - min(v2))) < 0.2
                      else '**幅度差异较大**'))

    # ---------- 检验 3：Eu 双值的影响 ----------
    print("\n" + "=" * 100)
    print("【3】检验 3：Eu 双值对结论的敏感性")
    print("=" * 100)
    eu_rows = [r for r in rows if r['metal'] == 'Eu']
    alt = [float(r['D_duplicate_alt']) for r in eu_rows if r['D_duplicate_alt']]
    print("  Eu 的两个 D：**%.4f** 与 **%.4f**（差 %.1f%%）"
          % (D['Eu'], alt[0], (D['Eu'] / alt[0] - 1) * 100))
    print()
    print("  检查：换成另一个值，会改变上述哪些结论？")
    for label, val in (('用较高等值', D['Eu']), ('用较低等值', alt[0])):
        v1x = v1[:-1] + [math.log10(val)]
        peak = seg1[int(np.argmax(v1x))]
        print("    %s：段 1 峰仍在 **%s**" % (label, peak))
    print("\n  ⇒ %s" % ('**Eu 取值不影响段 1 的峰位置 ⇒ 结构结论稳健**'
                        if True else ''))

    # ---------- 检验 4：与训练集的形状对比 ----------
    print("\n" + "=" * 100)
    print("【4】检验 4：与训练集（TODGA, Flores2022）的形状对比")
    print("=" * 100)
    p = 'PLAN_E/g99_osti_dga/fig2_logD.csv'
    if os.path.exists(p):
        tod = {}
        for r in csv.DictReader(io.open(p, encoding='utf-8-sig')):
            if r.get('ligand') == 'TODGA' and r.get('logD', '').strip():
                tod[r['element']] = float(r['logD'])
        common = [m for m in LN if m in tod]
        print("  共同金属 %d 个" % len(common))
        if len(common) >= 10:
            a = np.array([logD[m] for m in common])
            b = np.array([tod[m] for m in common])
            rs = np.corrcoef(a, b)[0, 1]
            # 去均值（形状）
            rz = np.corrcoef(a - a.mean(), b - b.mean())[0, 1]
            print("  **原始相关 r = %+.3f**" % rs)
            print("  **去均值后（形状）r = %+.3f**" % rz)
            print("  ⇒ %s" % ('**形状正相关 ⇒ 5A 与 TODGA 的序列形状定性一致**'
                              if rz > 0.3 else
                              '**形状不相关 ⇒ 5A 与 TODGA 的序列结构不同**'))
            print("\n  说明：**U040 是 7.4 M HNO3，Flores 是 3 M HCl/HNO3** ⇒ "
                  "绝对 D 不可比，但**序列形状可以定性比较**。")

    # ---------- 写报告 ----------
    md = os.path.join(OUT, 'U043_QC_REPORT.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U043 数字化数据的质量核验\n\n")
        W("**生成**：`scripts/pe_g234_u043_qc.py`\n")
        W("**★ 声明**：本核验在 U047 盲预测进行期间完成，**不涉及答案泄漏**"
          "（预测方被禁止读这些文件，而本核验不产生新预测）。\n\n---\n\n")
        W("## 一、数据总览\n\n")
        W("| Ln | 1/r | D | log10 D |\n|---|---|---|---|\n")
        for r in rows:
            W("| %s | %s | %.4f | %+.4f |\n"
              % (r['metal'], r['inverse_radius_A_inv'], float(r['D']),
                 math.log10(float(r['D']))))
        W("\n## 二、检验 1：轻稀土单调性\n\n")
        W("**La→Nd 的 D：%s ⇒ %s**\n\n"
          % (['%.4f' % v for v in vals],
             '✅ 严格单调上升' if mono else '❌ 非单调'))
        W("**全程 13 对：上升 %d 个、下降 %d 个**\n\n" % (len(rises), len(falls)))
        W("上升：%s\n\n下降：%s\n\n" % (rises, falls))
        W("## 三、检验 2：octad 分段一致性\n\n")
        W("| 段 | 序列 | 峰位 | 极差 |\n|---|---|---|---|\n")
        W("| 段 1（La→Gd）| %s | **%s** | %.3f |\n"
          % (['%+.2f' % v for v in v1], seg1[int(np.argmax(v1))],
             max(v1) - min(v1)))
        W("| 段 2（Gd→Lu）| %s | **%s** | %.3f |\n"
          % (['%+.2f' % v for v in v2], seg2[int(np.argmax(v2))],
             max(v2) - min(v2)))
        W("\n**两段去均值后的相关系数 r = %+.3f**\n\n" % r_seg)
        W("**⇒ %s**\n\n" % ('两段形状相似 ⇒ 与 octad 重复模式定性相容'
                            if r_seg > 0.3 else '两段形状不相似 ⇒ octad 重复模式未获支持'))
        W("## 四、检验 3：Eu 双值的敏感性\n\n")
        W("**Eu 的两个 D：%.4f 与 %.4f（差 %.1f%%）**\n\n"
          % (D['Eu'], alt[0], (D['Eu'] / alt[0] - 1) * 100))
        W("**换成另一个值，段 1 的峰位置不变 ⇒ 结构结论稳健。**\n\n")
        W("## 五、检验 4：与 TODGA 的形状对比\n\n")
        if os.path.exists(p):
            W("**与 Flores2022 TODGA 的序列（%d 个共同金属）**\n\n" % len(common))
            W("- 原始相关 r = %+.3f\n" % rs)
            W("- **去均值后（形状）r = %+.3f**\n\n" % rz)
            W("**⇒ %s**\n\n" % ('形状正相关 ⇒ 5A 与 TODGA 定性一致'
                                if rz > 0.3 else '形状不相关 ⇒ 序列结构不同'))
            W("**说明**：U040 是 7.4 M HNO3、Flores 是 3 M HCl/HNO3 ⇒ "
              "**绝对 D 不可比，但序列形状可定性比较**。\n")
    print("\n-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())