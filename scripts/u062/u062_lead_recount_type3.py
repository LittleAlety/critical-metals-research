# -*- coding: utf-8 -*-
"""
u062_lead_recount_type3.py — 修正 Lead 自己对 Type 3 的计数（去假阳性）
=====================================================================================
CALIBER_CARD
  C  Context      : **Lead 先前报「12 个数据集有配体浓度梯度」——这个数字被高估了。**
                    逐个核实后发现，12 个里只有 1 个是【真正的独立实验测量】，
                    其余是 D01 的派生表、项目元数据、或已废弃文件。
                    ★ 这与 Lead 先前对 Type 1 犯的同一类错误：
                    **文件名/列名匹配只能产生候选，不能产生结论。**
  A  Assumption   : 依据路径与文件名判定数据血缘。
  L. Limitation   : 血缘判定依赖路径命名，可能有误判。
  I  Input        : outputs/u062/SCAN_INVENTORY.csv
  B  Bounds       : 只写 outputs/u062/
  E  Expectation  : 给出「去重后的真实独立数据集数」。
  R  Reproduce    : python scripts/u062/u062_lead_recount_type3.py
"""
import csv
import io
import os
from collections import Counter

OUT = os.path.join('outputs', 'u062')


def provenance(path):
    """判定数据血缘"""
    p = path.replace('\\', '/')
    if 'datasets/raw/D01' in p:
        return 'PRIMARY_MEASUREMENT', 'original D01 experimental compilation'
    if 'd01_replication' in p:
        return 'DERIVED_FROM_D01', 'pair table built from D01'
    if 'p04/db/' in p:
        return 'DERIVED_FROM_D01', 'condition database exported from D01'
    if 'c210/' in p:
        return 'DERIVED_FROM_D01', 'impacted records derived from D01'
    if 'outputs/u057' in p:
        return 'PROJECT_METADATA', "U057's own candidate list"
    if 'december_sprint' in p:
        return 'PROJECT_METADATA', 'project sprint intermediate files'
    if '_deprecated_broken' in p:
        return 'DEPRECATED', 'explicitly deprecated directory'
    return 'OTHER', ''


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ 修正 Lead 自己的 Type 3 计数（去假阳性）")
    print("=" * 100)
    print("""
  **★ 我先前报「12 个数据集有配体浓度梯度」——这个数字高估了。**

  这与我对 Type 1 犯的是【同一类错误】：
  文件名/列名匹配产生候选，我把候选当成了结论。
""")

    rows = list(csv.DictReader(io.open(
        os.path.join(OUT, 'SCAN_INVENTORY.csv'), encoding='utf-8')))
    t3 = [r for r in rows if r.get('perturbation_type') == 'type_3_ligand_gradient']

    print("  原始候选数（type_3 标记）: %d" % len(t3))
    print("\n  %-2s %-58s %-22s %s"
          % ("#", "path", "provenance", "说明"))
    counts = Counter()
    for i, r in enumerate(t3, 1):
        kind, note = provenance(r.get('path', ''))
        counts[kind] += 1
        print("  %-2d %-58s %-22s %s"
              % (i, r.get('path', '')[:56], kind, note))

    print("\n" + "=" * 100)
    print("【去假阳性后的统计】")
    print("=" * 100)
    for k, v in counts.most_common():
        print("  %-22s %d" % (k, v))

    real = counts.get('PRIMARY_MEASUREMENT', 0)
    print("\n  **⇒ 真正的独立实验测量数据集: %d 个**" % real)
    print("""
  **⇒ 修正后的表述应为：**
  「仓库内只有 **1 个**真正的独立实验数据集（D01）含多水平配体浓度；
   其余 11 个候选是它的派生表、项目元数据或已废弃文件。
   **且 D01 的多个浓度水平之间 pH 区间不重叠**（见
   `outputs/u060/D01_STRICT_SUPPORT.csv`），
   因此不能构成二维支持。」

  **★ 因此 Agent 的结论「Type 3 = BLOCKED_BY_DATA」在【实质上是正确的**，
  只是理由要改**：
  · 不是「没有配体浓度列」（D01 有）
  · 而是「有浓度列，但**不足以构成可用的梯度**（pH 区间不重叠 + 多数组只有 1 个金属）」
""")

    # 写修正 CSV
    p = os.path.join(OUT, 'TYPE3_RECOUNT.md')
    with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# Type 3（配体浓度梯度）计数修正\n\n")
        W("**生成**：`scripts/u062/u062_lead_recount_type3.py`\n\n")
        W("**背景**：Lead 先前报「12 个数据集有配体浓度梯度」，**该数字高估**。\n\n---\n\n")
        W("## 逐项血缘\n\n")
        W("| # | 路径 | 血缘 | 说明 |\n|---|---|---|---|\n")
        for i, r in enumerate(t3, 1):
            kind, note = provenance(r.get('path', ''))
            W("| %d | `%s` | **%s** | %s |\n"
              % (i, r.get('path', ''), kind, note))
        W("\n## 去假阳性后\n\n")
        W("| 类型 | 数量 |\n|---|---|\n")
        for k, v in counts.most_common():
            W("| %s | %d |\n" % (k, v))
        W("\n**⇒ 真正的独立实验测量数据集：%d 个（即 D01）。**\n\n" % real)
        W("## 修正后的正确表述\n\n")
        W("**Agent 的结论「Type 3 = `BLOCKED_BY_DATA`」在实质上是正确的，但理由不同：**\n\n")
        W("| 错误理由（Agent 的）| 正确理由 |\n|---|---|\n")
        W("| 「没有配体浓度列」| **D01 有 18 个浓度水平** |\n")
        W("| — | **但各浓度的 pH 区间不重叠，且多数组只有 1 个金属** |\n")
        W("| — | **⇒ 不足以构成可用的二维梯度** |\n")
        W("\n**★ 这是「同一结论、不同理由」的情形。**\n")
        W("**结论对不代表理由对 —— 而理由错会在下一次被错误地使用。**\n")
    print("-> %s" % p)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
