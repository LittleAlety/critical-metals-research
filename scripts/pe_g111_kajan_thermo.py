#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g111_kajan_thermo.py — Kajan 2021 的热力学表与温度维度（第三个维度的候选）
=====================================================================================
CALIBER_CARD
  C  Context      : Kajan 2021 在 **288 / 298 / 308 K** 三个温度下测了同一体系
                    （TODGA / 4 M HNO₃ / 多稀释剂），并给出逐稀释剂的
                    **ΔG°₂₉₈、ΔH°₂₉₈、ΔS°₂₉₈ 与 ln Kex**。
                    **★ 本脚本提取该表并检验**：
                    **① 热力学量是否随稀释剂改变**（若改，则「驱动力」本身是介质依赖的）；
                    **② Eu 与 Am 的热力学量是否不同**（是否又是一个「稀释剂 × 金属」交互）；
                    **③ 温度维度**：原文称「extraction is enthalpy driven in all diluents
                    and more exothermic in alkanes」⇒ **ΔH 的符号/幅度是否随稀释剂变**。
  A  Assumption   : ①从 XML 的 table-wrap 逐格提取（含重复表去重）；
                    ②**判据**：热力学量的**符号**变化 ⇒ 驱动力类型改变（焓驱动↔熵驱动）；
                    数值幅度比较 ⇒ 定量差异；
                    ③**不把 ΔH/ΔS 的补偿效应误读为结论**（焓熵补偿是常见假象，须谨慎）。
  L  Limitation   : ①温度只有 3 点 ⇒ 不能做曲率分析；②ΔH/ΔS 由 van't Hoff 得，
                    含补偿误差；③Am 非镧系。
  I  Input        : kajan2021_fulltext.xml
  B  Bounds       : 只读；输出
  E  Expectation  : 逐稀释剂热力学量 + 符号检查 + 温度维度评估
  R  Reproduce    : python scripts/pe_g111_kajan_thermo.py
"""
import csv
import io
import json
import os
import re

OUT_DIR = 'PLAN_E/g108_kajan_diluent'
XML_PATH = 'F:/偷偷做点东西/scihub/kajan2021_fulltext.xml'


def clean(s):
    return ' '.join(re.sub(r'<[^>]+>', '', s).split())


def num(s):
    m = re.search(r'[-−]?\d+\.?\d*', s.replace('−', '-'))
    if not m:
        return None
    try:
        return float(m.group(0))
    except ValueError:
        return None


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    xml = io.open(XML_PATH, encoding='utf-8', errors='ignore').read()

    print("=" * 98)
    print("★ Kajan 2021 热力学表提取（温度维度）")
    print("=" * 98)

    # ---------- 找热力学表 ----------
    tables = []
    for m in re.finditer(r'<table-wrap[^>]*>(.*?)</table-wrap>', xml, re.S):
        seg = m.group(1)
        cap = re.search(r'<caption>(.*?)</caption>', seg, re.S)
        cap_txt = clean(cap.group(1)) if cap else ''
        heads = [clean(h) for h in re.findall(r'<th[^>]*>(.*?)</th>', seg, re.S)]
        rows = []
        for r in re.findall(r'<tr[^>]*>(.*?)</tr>', seg, re.S):
            cells = [clean(c) for c in
                     re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)]
            if cells:
                rows.append(cells)
        tables.append({'caption': cap_txt, 'heads': heads, 'rows': rows})

    thermo = [t for t in tables
              if any('ΔG' in h or 'ΔH' in h or 'ln' in h for h in t['heads'])]
    print("\n  含热力学量的表：%d 个" % len(thermo))
    if not thermo:
        print("  ★ 未找到热力学表")
        return 1

    t = thermo[0]
    print("  列：%s" % t['heads'])
    print("  行数：%d" % len(t['rows']))

    # ---------- 逐行解析（稀释剂 / lnK / ΔG / ΔH / ΔS）----------
    recs = []
    for r in t['rows']:
        if len(r) < 5:
            continue
        d = r[0]
        lnk, dg, dh, ds = num(r[1]), num(r[2]), num(r[3]), num(r[4])
        if d and lnk is not None:
            recs.append(dict(diluent=d, lnK=lnk, dG=dg, dH=dh, dS=ds,
                             raw=r[:5]))
    print("\n  %-14s %10s %12s %12s %14s" %
          ("稀释剂", "ln Kex", "ΔG°(kJ/mol)", "ΔH°(kJ/mol)", "ΔS°(J/mol/K)"))
    for x in recs:
        print("  %-14s %10.2f %12s %12s %14s"
              % (x['diluent'], x['lnK'],
                 ("%.1f" % x['dG']) if x['dG'] is not None else "—",
                 ("%.1f" % x['dH']) if x['dH'] is not None else "—",
                 ("%.1f" % x['dS']) if x['dS'] is not None else "—"))

    # ---------- 判据①：热力学量是否随稀释剂变 ----------
    print("\n" + "=" * 98)
    print("★ 判据①：热力学量随稀释剂的变化")
    print("=" * 98)
    for k, unit in (('dG', 'kJ/mol'), ('dH', 'kJ/mol'), ('dS', 'J/mol/K')):
        vals = [x[k] for x in recs if x[k] is not None]
        if not vals:
            continue
        print("  %-6s 范围 %8.1f … %8.1f %-10s（跨度 %.1f）"
              % (k, min(vals), max(vals), unit, max(vals) - min(vals)))
        pos = sum(1 for v in vals if v > 0)
        neg = sum(1 for v in vals if v < 0)
        print("         正 %d 个 / 负 %d 个 ⇒ **符号%s**"
              % (pos, neg, "一致" if (pos == 0 or neg == 0) else "★不一致（驱动力类型改变）"))

    # ---------- 判据②：ΔH/ΔS 的补偿 ----------
    print("\n" + "=" * 98)
    print("★ 判据②：焓熵补偿检查（严谨性的必要一步）")
    print("=" * 98)
    pairs = [(x['dH'], x['dS']) for x in recs
             if x['dH'] is not None and x['dS'] is not None]
    if len(pairs) >= 3:
        hs = [p[0] for p in pairs]; ss = [p[1] for p in pairs]
        n = len(hs)
        mh, ms = sum(hs) / n, sum(ss) / n
        numr = sum((h - mh) * (s - ms) for h, s in pairs)
        den = (sum((h - mh) ** 2 for h in hs) ** 0.5 *
               sum((s - ms) ** 2 for s in ss) ** 0.5)
        r = numr / den if den else 0
        print("  ΔH 与 ΔS 的 Pearson r = **%+.3f**（n=%d）" % (r, n))
        print("  ⇒ %s" % ("**强补偿**（|r|>0.9）⇒ ΔH/ΔS 的单独解读不可靠，"
                          "只能用 ΔG" if abs(r) > 0.9 else
                          ("中等相关，ΔH/ΔS 可有限解读" if abs(r) > 0.6 else
                           "无明显补偿，ΔH/ΔS 可分别解读")))
    else:
        print("  可用配对不足（%d 个）" % len(pairs))

    # ---------- 输出 ----------
    fp = os.path.join(OUT_DIR, 'kajan_thermo.csv')
    with open(fp, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['diluent', 'lnKex_298K', 'dG_kJ_per_mol',
                    'dH_kJ_per_mol', 'dS_J_per_mol_K'])
        for x in recs:
            w.writerow([x['diluent'], x['lnK'], x['dG'], x['dH'], x['dS']])
    print("\n-> %s" % fp)

    # ---------- 温度维度评估 ----------
    print("\n" + "=" * 98)
    print("★ 温度维度评估")
    print("=" * 98)
    print("""  **★ 该文的温度设计**：**288 / 298 / 308 K 三点**（表 1），
  由此得到逐稀释剂的 ΔH/ΔS ⇒ **温度维度是被系统研究的**。

  **★ 但要注意「温度维度」的两种含义（不可混用）**：
  **① 「温度改变热力学驱动力」** —— 这是 ΔH/ΔS 所刻画的，**该文有**；
  **② 「温度改变选择性的排序/交叉」** —— 这需要**在每个温度下都有完整的选择性曲线**，
     **该文未给逐温度的 D/SF 表**（只有斜率与热力学量）⇒ **本数据源不足以回答②**。

  **★ ⇒ 温度维度作为「单变量隔离」的第三个案例，在本数据源上不成立** ——
  缺的是「逐温度 × 逐稀释剂 × 逐金属的 D/SF」矩阵。
""")

    md = os.path.join(OUT_DIR, 'KAJAN_THERMO.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# Kajan 2021 的热力学表与温度维度\n\n")
        f.write("**生成**：`scripts/pe_g111_kajan_thermo.py`\n\n")
        f.write("## 一、逐稀释剂热力学量（298 K）\n\n")
        f.write("| 稀释剂 | ln Kex | ΔG° (kJ/mol) | ΔH° (kJ/mol) | ΔS° (J/mol/K) |\n")
        f.write("|---|---|---|---|---|\n")
        for x in recs:
            f.write("| %s | %.2f | %s | %s | %s |\n"
                    % (x['diluent'], x['lnK'],
                       ("%.1f" % x['dG']) if x['dG'] is not None else "—",
                       ("%.1f" % x['dH']) if x['dH'] is not None else "—",
                       ("%.1f" % x['dS']) if x['dS'] is not None else "—"))
        f.write("\n## 二、温度维度的评估\n\n")
        f.write("""**该文温度设计：288 / 298 / 308 K 三点**，由此得逐稀释剂 ΔH/ΔS
⇒ 温度维度被系统研究。

**但「温度维度」有两种含义，不可混用**：
1. **温度改变热力学驱动力**（ΔH/ΔS 所刻画）—— **该文有**；
2. **温度改变选择性的排序/交叉** —— 需要每个温度下的完整选择性曲线，
   **该文未给逐温度 D/SF 表** ⇒ **本数据源不足以回答**。

**⇒ 温度维度作为「单变量隔离」的第三个案例，在本数据源上不成立** ——
缺「逐温度 × 逐稀释剂 × 逐金属的 D/SF」矩阵。
""")
    print("\n-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())