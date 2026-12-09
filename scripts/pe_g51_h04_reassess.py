#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g51_h04_reassess.py — H04 的重新评估：本项目的链长序列实际状况与 Ravi 2016 能补什么
=====================================================================================
CALIBER_CARD
  C  Context      : 原计划用 Ravi 2016 的 C6/C8/C14 补 H04 的链长点。
                    **核查后发现该假设有误**：Ravi 2016 的 Fig.1/2 是
                    「5 个**同 C/O 比**配体的 D vs 酸度」，
                    **只含 TODGA(C8)、D²DHDGA(C10+C6)、DEHDODGA(C8+EH)、
                    DBD³DGA(C4+C12)、TEHDGA(C8+EH)**，
                    **不含纯链长序列的 THDGA(C6)/TDDGA(C14) 的 D 曲线**
                    （其 THDGA/TDDGA 出现在三相与 LOC/CAC 图中）。
                    **本脚本转向：核查本项目自己的链长数据到底有多完整，
                    并明确 H04 的真实缺口。**
  A  Assumption   : ①从 Mowafy 2014 的转录表统计**每个配体的链长与支化位置**；
                    ②据此画出「本项目实际拥有的链长序列」；
                    ③区分「正构链长序列」与「混合系列」；
                    ④H04 的 `new_data_required` = 「additional matched chain length series」。
  L  Limitation   : ①Mowafy 的介质/溶剂与本项目其他数据可能不同（口径按 DEC-921 处理）；
                    ②不含 D 值以外的完整 SF 序列。
  I  Input        : PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv
                    + PLAN_E/H01_H17_PLAN_D_frozen.csv
  B  Bounds       : 只读；输出
  E  Expectation  : 本项目链长序列的真实完整度 + H04 的精确缺口
  R  Reproduce    : python scripts/pe_g51_h04_reassess.py
"""
import csv
import os
from collections import defaultdict

OUT_DIR = 'PLAN_E/g51_h04'

# 各配体的两臂取代基（R1, R2）
ARMS = {
    "TODGA": ("n-C8", "n-C8", "正构", 8),
    "TEHDGA": ("2-EH", "2-EH", "全支化", 8),
    "THDGA": ("n-C6", "n-C6", "正构", 6),
    "TDDGA": ("n-C12", "n-C12", "正构", 12),
    "TDdDGA": ("n-C12", "n-C12", "支化", 12),
    "TBDGA": ("n-C4", "n-C4", "正构", 4),
    "TIBDGA": ("i-C4", "n-C4", "一端支化", 4),
    "T2EHDGA": ("2-EH", "2-EH", "全支化", 8),
    "DHDODGA": ("n-C6", "n-C8", "不对称", None),
    "DEHDODGA": ("2-EH", "n-C8", "不对称", None),
    "DMDODGA": ("Me", "n-C8", "不对称", None),
    "DODODGA": ("n-C8", "n-C8", "正构", 8),
    "D2DODGA": ("n-C10", "n-C8", "不对称", None),
    "D3DODGA": ("n-C12", "n-C8", "不对称", None),
    "D4DODGA": ("n-C12", "n-C8", "不对称", None),
    "DIHDODGA": ("n-C6", "n-C8", "不对称", None),
    "TMDODGA": ("Me", "n-C12", "不对称", None),
    "DMDODGA2": ("Me", "n-C12", "不对称", None),
    "TEHDODGA": ("2-EH", "n-C8", "不对称", None),
    "TIDODGA": ("i-C4", "n-C8", "不对称", None),
    "TEHDODGA2": ("2-EH", "n-C12", "不对称", None),
}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    src = 'PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv'
    rows = list(csv.DictReader(open(src, encoding='utf-8-sig')))
    print('Mowafy 2014 转录表列：%s' % list(rows[0].keys()))

    # 收集配体 → {metal: D}
    lig = defaultdict(dict)
    for r in rows:
        lig[r['normalized_ligand']][r['metal']] = float(r['D'])

    print('\n本项目实际拥有的配体数：%d' % len(lig))

    # ---- 正构链长序列 ----
    print('\n' + '=' * 92)
    print('★ 本项目实际拥有的「正构链长序列」')
    print('=' * 92)
    chain = []
    for name, (a1, a2, kind, c) in sorted(ARMS.items(), key=lambda kv: (kv[1][3] or 0)):
        if kind != '正构' or name not in lig:
            continue
        chain.append((c, name))
    seen = set()
    for c, name in chain:
        if name in seen:
            continue
        seen.add(name)
        print('  C%-3d %-10s' % (c, name))
    cs = sorted({c for c, n in chain if n in lig})
    print('\n  ⇒ **正构链长点：%s**（共 %d 个）' % (cs, len(cs)))
    gaps = []
    for i in range(len(cs) - 1):
        if cs[i + 1] - cs[i] > 2:
            gaps.append((cs[i], cs[i + 1]))
    print('  ⇒ **链长间隔 >2 的缺口：%s**' % (gaps if gaps else '无'))
    print('  ⇒ **H04 的 `new_data_required`（additional matched chain length series）'
          '要的正是补上这些缺口**')

    # ---- 各类系列统计 ----
    print('\n' + '=' * 92)
    print('★ 本项目拥有的各类系列（按「两臂性质」分类）')
    print('=' * 92)
    cats = defaultdict(list)
    for name, (a1, a2, kind, c) in ARMS.items():
        if name in lig:
            cats[kind].append((name, c))
    for k, v in sorted(cats.items()):
        print('  %-10s (%d 个)：%s' % (k, len(v),
                                      ", ".join("%s(C%s)" % (n, c) for n, c in v)))

    # ---- SF 序列（本项目已有的正构 SF(Nd/Dy)）----
    print('\n' + '=' * 92)
    print('★ 本项目的正构 SF(Nd/Dy) 序列（现算）')
    print('=' * 92)
    pts = []
    for c, name in chain:
        if name in seen and name in lig:
            d = lig[name]
            if 'Nd' in d and 'Dy' in d:
                sf = d['Nd'] / d['Dy']
                pts.append((c, name, sf))
    pts.sort()
    for c, name, sf in pts:
        print('  C%-3d %-10s SF(Nd/Dy) = %.4f' % (c, name, sf))
    if len(pts) >= 2:
        vals = [p[2] for p in pts]
        inc = all(b >= a for a, b in zip(vals, vals[1:]))
        dec = all(b <= a for a, b in zip(vals, vals[1:]))
        rng = max(vals) / min(vals)
        print('\n  ⇒ 单调非降=%s 非升=%s ⇒ %s；跨度 %.3f×'
              % (inc, dec, '单调' if (inc or dec) else '非单调', rng))

    # ---- Ravi 2016 能补什么 ----
    print('\n' + '=' * 92)
    print('★ Ravi 2016 实际能补什么（核查后修正原计划）')
    print('=' * 92)
    print("""  **原计划**：用 Ravi 2016 的 C6/C8/C14 补本项目的链长点
  **★ 核查结果**：Ravi 2016 的 **Fig.1/2 只含 5 个「同 C/O 比」配体的 D vs 酸度**
  （TODGA(C8)、D²DHDGA(C10+C6)、DEHDODGA(C8+EH)、DBD³DGA(C4+C12)、TEHDGA(C8+EH)），
  **不是纯链长序列**；其 **THDGA(C6) 与 TDDGA(C14) 出现在三相与 LOC/CAC 图**，
  而非 D-vs-酸度 曲线。
  ⇒ **它补不了「链长序列的 D/SF」**，但它提供另一类有用数据：
  **① 每个配体的 D vs 酸度完整曲线**（可用于「平台位置」类问题，H07 已用）；
  **② 三相形成与 LOC/CAC 的配体比较**（H12/H14 相关）；
  **③ 5 个同 C/O 比配体的 Am 与 Eu 双金属数据**（可用于 L1 层的配对检验）。
  ⇒ **★ 因此 H04 的真实缺口不是「数据不存在」，而是「本项目的正构链长点太稀
  （间隔 >2）且缺少更长的链（C14/C16）」。""")

    fp = os.path.join(OUT_DIR, 'h04_reassessment.md')
    with open(fp, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# H04 的重新评估\n\n")
        f.write("**生成**：`scripts/pe_g51_h04_reassess.py`\n\n")
        f.write("## 一、本项目实际拥有的正构链长序列\n\n")
        f.write("| 链长 | 配体 |\n|---|---|\n")
        for c, name in chain:
            f.write("| C%d | %s |\n" % (c, name))
        f.write("\n**链长点：%s**；间隔 >2 的缺口：%s\n\n"
                % (cs, gaps if gaps else '无'))
        f.write("## 二、本项目的正构 SF(Nd/Dy) 序列\n\n")
        f.write("| 链长 | 配体 | SF(Nd/Dy) |\n|---|---|---|\n")
        for c, name, sf in pts:
            f.write("| C%d | %s | %.4f |\n" % (c, name, sf))
        f.write("\n## 三、Ravi 2016 能补什么（核查后修正原计划）\n\n")
        f.write("Ravi 2016 的 Fig.1/2 **只含 5 个「同 C/O 比」配体的 D vs 酸度**，"
                "**不是纯链长序列**；其 THDGA(C6)/TDDGA(C14) 出现在三相与 LOC/CAC 图。\n\n"
                "⇒ **它补不了「链长序列的 D/SF」**，但提供 ① 每配体的完整 D-酸度曲线"
                "（H07 已用）、② 三相与 LOC/CAC 的配体比较（H12/H14）、"
                "③ 5 个同 C/O 比配体的 **Am 与 Eu 双金属**数据（可做 L1 层配对检验）。\n\n")
        f.write("**⇒ H04 的真实缺口：本项目的正构链长点太稀（间隔 >2）且缺更长链（C14/C16）。**\n")
    print('\n-> %s' % fp)


if __name__ == "__main__":
    raise SystemExit(main())
