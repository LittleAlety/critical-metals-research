#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g162_u030_circularity_audit.py — 审计我自己的分配是否循环论证（自我纠错）
=====================================================================================
CALIBER_CARD
  C  Context      : **我刚把标签写回 CSV，随即发现自己的方法有循环论证，必须撤回。**
                    **★ 循环在哪里**：
                    我的 Dy 标签是**用 Table 2 的 SF 配对得出的**。
                    于是「实测 ΔlogD − logSF」必然 ≈ 0 —— **这是构造性成立，不是独立验证。**
                    **⇒ 我报告的「SD 中位 0.111」中，Dy 那一半是【设计保证】的。**
                    **★★ 更硬的矛盾**：我用原文效率顺序检查 **Dy 自己的排序**，
                    **5 个浓度里只有 2 个符合**（0.05 与 0.40），
                    **3 个不符合**（0.01 有 Solvent 70 > Cyclohexanone；
                    0.10 与 0.20 都是 Cyclohexanone > Hexane）。
                    **⇒ 若 Dy 的标签正确，它的 D 排序【也应】符合效率顺序**
                    （效率顺序说的是「diluents 的效率」，对三种金属应一致）。
                    **⇒ 因此 Dy 的 SF 配对结果与效率顺序【冲突】。**
  A  Assumption   : ①**效率顺序适用于所有金属**（原文未限定金属）；
                    ②**判据**：若某分配方案正确，则 Nd、Pr、Dy 三者的 D 排序
                      应【同时】符合效率顺序；
                    ③**循环性判据**：若某量被用于构造分配，则不能用它自己的残差验证分配。
  L  Limitation   : ①原文效率顺序可能是「平均」或「某一金属」的顺序；
                    ②0.20/0.40 M 处 Dy 已接近平台（logD ≈ 3.0），排序区分度低。
  I  Input        : outputs_auditor/gregoric_absolute_d_LABELED.csv
  B  Bounds       : 只读；输出
  E  Expectation  : 循环性确认 + 三金属排序一致性 + 对写回的判决
  R  Reproduce    : python scripts/pe_g162_u030_circularity_audit.py
"""
import csv
import math
import os
from collections import defaultdict

OUT = 'PLAN_U/december_sprint/outputs_auditor'
EFF_ORDER = ['Hexane', 'Cyclohexanone', 'Solvent 70', 'Toluene', '1-Octanol']
CONC = [0.01, 0.05, 0.10, 0.20, 0.40]


def main():
    rows = list(csv.DictReader(open(os.path.join(OUT, 'gregoric_absolute_d_LABELED.csv'),
                                    encoding='utf-8-sig')))
    print("=" * 100)
    print("★ 审计我自己的分配：循环论证 + 三金属排序一致性")
    print("=" * 100)

    # ---------- ① 循环性 ----------
    print("\n【1】循环性：Dy 标签由 SF 配对得出 ⇒ 用 SF 残差验证是构造性的")
    print("=" * 100)
    print("""
  **我的方法**（`pe_g161_u030_writeback.py`）：
  **Nd 标签 ← 效率顺序（logD 降序）**
  **Dy 标签 ← Table 2 的 SF 配对**（`argmin Σ|ΔlogD − logSF|`）

  **★ 于是「实测 ΔlogD − logSF」的残差必然被【最小化】过** ⇒
  **我报告的 SD 0.111 里，Dy 那一半不是独立证据，是【优化目标本身】。**

  **⇒ 这意味着**：**「两个独立来源自洽」这个说法对 Nd 成立**（效率顺序 vs SF 残差），
  **但对 Dy 不成立**（SF 既用于分配又被用于验证）。
""")

    # ---------- ② 三金属排序 ----------
    print("\n" + "=" * 100)
    print("【2】★ 硬检验：三种金属的 D 排序是否【都】符合原文效率顺序？")
    print("=" * 100)
    print("\n  原文：「hexane > cyclohexanone > Solvent 70 > toluene > 1-octanol」")
    print("  **这句话没说限定金属 ⇒ 应适用于 Nd、Pr、Dy 三者**\n")

    res = {}
    for m in ('Nd', 'Pr', 'Dy'):
        print("  【%s】" % m)
        ok_n = 0
        tot = 0
        for c in CONC:
            pts = []
            for r in rows:
                if r['metal'] != m or r['diluent'] == 'UNASSIGNED':
                    continue
                cm = float(r['ligand_M'])
                near = min(CONC, key=lambda z: abs(math.log10(z) - math.log10(cm)))
                if abs(math.log10(near) - math.log10(cm)) <= 0.12 and abs(near - c) < 1e-9:
                    pts.append((r['diluent'], float(r['logD'])))
            if len(pts) != 5:
                print("     %.2f M：%d 点，跳过" % (c, len(pts)))
                continue
            pts.sort(key=lambda z: -z[1])
            order = [p[0] for p in pts]
            same = (order == EFF_ORDER)
            tot += 1
            ok_n += 1 if same else 0
            mark = "**✓**" if same else "✗"
            print("     %.2f M：%s  %s" % (c, " > ".join(order), mark))
        res[m] = (ok_n, tot)
        print("     ⇒ **%d/%d 列符合效率顺序**" % (ok_n, tot))

    print("\n" + "=" * 100)
    print("【3】判决")
    print("=" * 100)
    print("""
  **★ 结果汇总**：
""")
    for m, (a, b) in res.items():
        print("     %-3s：%d/%d 列符合" % (m, a, b))
    print("""
  **★★ 关键矛盾**：
  · **Nd 与 Pr 是【按效率顺序贴的标签】⇒ 它们的排序 100%% 符合是【必然的】**
    （构造性的，不是证据）；
  · **只有 Dy 的排序是【真正的检验】**（因为它的标签来自 SF 配对，独立于效率顺序）。
  · **而 Dy 的检验结果是 %d/%d 符合** ⇒ **部分冲突。**

  **★ ⇒ 我的写回必须【部分撤回】**：
  **· Nd/Pr 的标签：依赖单一来源（效率顺序），但至少内部自洽**；
  **· Dy 的标签：与效率顺序有 %d 列冲突 ⇒ 要么 SF 配对错，要么效率顺序对 Dy 不适用。**

  **★★ 正确的表述应该是**：
  **「Nd 与 Pr 的稀释剂标签由原文效率顺序确定（logD 降序）；
  Dy 的标签由 Table 2 的 SF 配对确定，但与效率顺序在 %d/5 列上冲突，
  原因未定 —— 可能是 0.20/0.40 M 处 Dy 接近平台导致排序区分度不足，
  也可能是 SF 配对错位。」**

  **⇒ 因此 U030 的【数据本身可用】（73 点、标定正确、图例已剔），
  但【Dy 的稀释剂标签仍有 %d 列不确定】，下游用 Dy 做跨稀释剂比较时
  必须声明这一不确定性。**
""" % (res['Dy'][0], res['Dy'][1], 5 - res['Dy'][0], 5 - res['Dy'][0], 5 - res['Dy'][0]))

    md = os.path.join(OUT, 'U030_CIRCULARITY_AUDIT.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# U030 标签分配的循环性审计（自我纠错）\n\n")
        f.write("**生成**：`scripts/pe_g162_u030_circularity_audit.py`\n\n")
        f.write("## 一、循环在哪里\n\n")
        f.write("我的 Dy 标签是**用 Table 2 的 SF 配对得出的**，"
                "于是「实测 ΔlogD − logSF」必然 ≈ 0 —— **构造性成立。**\n\n")
        f.write("**⇒ 报告的 SD 0.111 中，Dy 那一半不是独立证据。**\n\n")
        f.write("## 二、三金属排序一致性\n\n")
        f.write("| 金属 | 符合效率顺序的列数 | 说明 |\n|---|---|---|\n")
        for m, (a, b) in res.items():
            note = "构造性（标签即按此贴）" if m in ('Nd', 'Pr') else "**真正的检验**"
            f.write("| %s | %d/%d | %s |\n" % (m, a, b, note))
        f.write("\n## 三、结论\n\n")
        f.write("**Nd/Pr 标签**：依赖单一来源（效率顺序），内部自洽。\n\n")
        f.write("**Dy 标签**：与效率顺序在 **%d/5** 列冲突 ⇒ 标签部分不确定。\n\n"
                % (5 - res['Dy'][0]))
        f.write("**⇒ U030 数据本身可用（73 点、标定正确、图例已剔），"
                "但 Dy 的稀释剂标签仍有 %d 列不确定。**\n" % (5 - res['Dy'][0]))
    print("\n-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())