#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g119_gap_audit.py — 「缺口 × 已有数据」匹配审计
=====================================================================================
CALIBER_CARD
  C  Context      : PE-G117/G118 发现 H02 的缺口**早已被本项目自己的数据回答**
                    （Stamberga Table 1 的 4/5/6），而我此前写「家族不存在」。
                    **⇒ 必须系统性地把「每个假说的缺口」与「本项目全部数据文件」对照**，
                    找出还有哪些缺口**已被自己的数据回答**。
                    **本项目有 100+ 个 PLAN_E 结构化数据文件，此前只深入用过一部分。**
  A  Assumption   : ①**缺口清单**取自终态总表（`TABLE_hypothesis_terminal.csv` 的
                    `what_is_missing` 字段）；
                    ②**数据清单**取自 PLAN_E 下全部 `.csv`/`.json`（文件 + 列名 + 行数）；
                    ③**匹配方式**：为每个缺口定义**关键词集**，在数据文件的**文件名 + 列名 +
                    前 3 行内容**中检索；
                    ④**输出**为「缺口 → 候选数据文件」清单，**供逐条人工判定**
                    （自动匹配只作筛选，不作判定 —— 这是本项目的既有纪律）。
  L  Limitation   : ①关键词匹配会有假阳性与假阴性；②只扫列名与前 3 行，
                    不扫全部内容（数据量大）⇒ **可能漏掉「文件里有但不是前几行」的情况**；
                    ③本审计**不做判定**，只产出候选。
  I  Input        : outputs/HYPOTHESIS_TERMINAL_TABLE.md（或 CSV）
                    + PLAN_E/**/*.csv, *.json
  B  Bounds       : 只读；输出
  E  Expectation  : 每个缺口的候选数据文件清单
  R  Reproduce    : python scripts/pe_g119_gap_audit.py
"""
import csv
import glob
import json
import os
import re
from collections import defaultdict

OUT_DIR = 'PLAN_E/g119_gap_audit'

# 每个缺口的关键词集（用于匹配文件名/列名/内容片段）
GAP_KEYWORDS = {
    'H01': ['isomer', 'DMDODGA', 'unsym', 'asym', 'equilib', '均衡',
            'SF_Lu', 'SF_Sm', 'isomer pair', '同分异构'],
    'H02': ['branch', 'position', '支化', 'beta', 'delta', 'epsilon',
            'isomer', 'positional'],
    'H03': ['C/O', 'CO ratio', 'carbon to oxygen', 'C/O 比', 'solubility',
            'lipophil', '亲脂', 'dielectric'],
    'H04': ['chain length', '链长', 'C14', 'C16', 'C10', 'TDDGA', 'TDOPDA',
            'homolog', '正构'],
    'H06': ['deformation', 'strain', 'MBO', 'bond length', 'preorg',
            '预组织', 'NBO', 'coordination geometry'],
    'H07': ['peak', 'peak acid', '平台', 'plateau', 'acid scan', '酸度扫描',
            'crossover', '交叉'],
    'H08': ['slope', '斜率', 'stoichiometr', '化学计量', 'n =', 'ESI-MS',
            'species'],
    'H10': ['water', '水', 'Karl Fischer', 'TGA', '内球', 'inner sphere',
            '共萃取'],
    'H13': ['feed', '进料', 'complexant', '络合剂', 'aqueous composition'],
    'H14': ['detection limit', '检出限', 'DL', 'third phase', '三相',
            'LOC', 'CAC'],
    'H16': ['crossover', '交叉', 'cross', 'intersect', 'isomer',
            '逐元素', 'SF_'],
    'H17': ['solubility', '溶解度', 'aggregat', '聚集', 'DLS', 'SAXS'],
}

# 各假说的缺口文本（从终态总表读，但这里直接给定以便独立核对）
GAP_TEXT = {
    'H01': '同一配体族内的第二对同分异构体；跨族外推的充分反例集',
    'H02': '干净的「β→δ→ε 同碳数位置序列」；该对照的 14 镧系 D 序列',
    'H03': '本介质下的同 C/O 比系列；「位阻固定时亲脂性单独作用」的另一半',
    'H04': '更密的链长点（C5/C7/C10 甲苯体系）；C14/C16；多金属对',
    'H06': '「结合增益」一侧的同体系定量值与本项目 SF 的定量对应',
    'H07': '第三对同分异构体 + 逐元素峰值酸度 + 曲线各点误差棒',
    'H08': '「不聚集」前提的直接检验；n 与选择性的定量映射',
    'H10': '有机相总水含量（内球水一侧已排除）',
    'H13': '改变进料组成的对照扫描 + 「结构效应分相解释」',
    'H14': '本项目的实际检测限；「改变辛醇含量时三相边界如何移动」',
    'H16': '第二对同分异构体在同一介质下的逐元素交叉区间',
    'H17': '同条件下的溶解度 × 聚集 × 选择性配对数据',
}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # ---------- 数据文件清单 ----------
    files = []
    for pat in ('PLAN_E/**/*.csv', 'PLAN_E/**/*.json'):
        for f in glob.glob(pat, recursive=True):
            if 'g119_gap_audit' in f:
                continue
            try:
                sz = os.path.getsize(f)
            except OSError:
                continue
            if sz > 5_000_000:
                continue
            files.append(f)
    print("=" * 100)
    print("★ 数据文件清单：%d 个（PLAN_E 下的 .csv/.json）" % len(files))
    print("=" * 100)

    # 建立每个文件的「可检索文本」：文件名 + 列名 + 前 3 行
    index = []
    for f in files:
        txt = os.path.basename(f).lower()
        nrow = 0
        try:
            if f.endswith('.csv'):
                with open(f, encoding='utf-8-sig', errors='ignore') as fh:
                    rd = csv.reader(fh)
                    try:
                        head = next(rd)
                    except StopIteration:
                        head = []
                    txt += ' ' + ' '.join(h.lower() for h in head)
                    for i, row in enumerate(rd):
                        if i >= 3:
                            break
                        txt += ' ' + ' '.join(c.lower() for c in row)
                    # 计行数
                    fh.seek(0)
                    nrow = sum(1 for _ in fh) - 1
            else:
                with open(f, encoding='utf-8', errors='ignore') as fh:
                    j = json.load(fh)
                s = json.dumps(j, ensure_ascii=False)[:1500]
                txt += ' ' + s.lower()
                nrow = len(j) if isinstance(j, list) else 1
        except Exception:
            continue
        index.append((f, txt, nrow))

    print("\n  可检索文件：%d 个" % len(index))

    # ---------- 逐缺口匹配 ----------
    print("\n" + "=" * 100)
    print("★ 逐假说的「缺口 → 候选数据文件」匹配")
    print("=" * 100)
    results = {}
    for hid in sorted(GAP_KEYWORDS):
        kws = GAP_KEYWORDS[hid]
        hits = defaultdict(int)
        for f, txt, nrow in index:
            score = sum(1 for k in kws if k.lower() in txt)
            if score >= 2:
                hits[f] = score
        top = sorted(hits.items(), key=lambda kv: -kv[1])[:8]
        results[hid] = top
        print("\n  【%s】缺口：%s" % (hid, GAP_TEXT.get(hid, '—')[:80]))
        if not top:
            print("     ★ 无候选（≥2 个关键词命中）")
        for f, sc in top:
            print("     %2d  %s" % (sc, f.replace('\\', '/')))

    # ---------- 输出 ----------
    fp = os.path.join(OUT_DIR, 'gap_to_data_candidates.json')
    with open(fp, 'w', encoding='utf-8') as f:
        json.dump({k: [[a.replace('\\', '/'), b] for a, b in v]
                   for k, v in results.items()}, f, ensure_ascii=False, indent=2)
    print("\n-> %s" % fp)

    md = os.path.join(OUT_DIR, 'GAP_DATA_AUDIT.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# 「缺口 × 已有数据」匹配审计\n\n")
        f.write("**生成**：`scripts/pe_g119_gap_audit.py`\n\n")
        f.write("**方法**：为每个假说的缺口定义关键词集，在 PLAN_E 下全部 "
                "`.csv`/`.json` 的**文件名 + 列名 + 前 3 行**中检索，"
                "**≥2 个关键词命中**者列为候选。\n\n")
        f.write("**★ 本审计只产出候选，不作判定**（自动匹配会有假阳性/假阴性）。\n\n")
        f.write("| 假说 | 缺口 | 候选数 | 最强候选 |\n|---|---|---|---|\n")
        for hid in sorted(results):
            top = results[hid]
            f.write("| %s | %s | %d | %s |\n"
                    % (hid, GAP_TEXT.get(hid, '—')[:60], len(top),
                       ("`%s`（%d 关键词）" % (top[0][0].replace('\\', '/'),
                                              top[0][1])) if top else "—"))
        f.write("\n## 逐条候选\n\n")
        for hid in sorted(results):
            f.write("### %s\n\n**缺口**：%s\n\n" % (hid, GAP_TEXT.get(hid, '—')))
            if not results[hid]:
                f.write("- ★ 无候选\n\n")
                continue
            for fpath, sc in results[hid]:
                f.write("- `%s`（%d 个关键词命中）\n" % (fpath.replace('\\', '/'), sc))
            f.write("\n")
    print("-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())