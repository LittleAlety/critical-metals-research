#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g109_kajan_tables.py — Kajan 2021 的逐表提取（稀释剂 × n × 热力学）
=====================================================================================
CALIBER_CARD
  C  Context      : Kajan 2021 的 XML 含 6 个结构化表格，其中与本项目最相关的是：
                    **① 稀释剂家族与条件表**（5 行）；**② 斜率表**（Eu:TODGA 与 Am:TODGA，
                    7 行）；**③ 热力学表**（ΔG/ΔH/ΔS，24 行）。
                    **★ 关键结构**：**同一配体（TODGA）、同一酸（4 M HNO₃）、只变稀释剂，
                    而斜率 n 与热力学量都随之改变** ⇒ 这是比「酸根隔离」**更强**的
                    单变量案例：**连「萃合物的化学计量」都是条件依赖的**。
                    **★ 对本项目 H08 的直接意义**：本项目引用「n = 配位数」时的解读
                    依赖「不聚集」前提（DEC-969/973）；**Kajan 证明 n 本身随稀释剂从
                    3.7 变到 2.74** ⇒ **「n 是一个结构性常数」这一假设被直接否证**。
  A  Assumption   : ①**逐表逐行**解析 XML（`<tr>`/`<td>`）；
                    ②数值字段转为 float，非数值保留原串；
                    ③**自校验**：n 的范围须落在 2.5–4.0（与项目已记录的 2.74–3.7 一致）。
  L  Limitation   : ①D 与 SF 的逐稀释剂数值**不在表中**（只在摘要定性陈述 + 图）；
                    ②XML 的表格可能跨页重复（热力学表出现两次）。
  I  Input        : kajan2021_fulltext.xml
  B  Bounds       : 只读；输出
  E  Expectation  : 稀释剂家族、n 逐稀释剂、热力学逐稀释剂
  R  Reproduce    : python scripts/pe_g109_kajan_tables.py
"""
import csv
import io
import json
import os
import re

OUT_DIR = 'PLAN_E/g108_kajan_diluent'
XML_PATH = 'F:/偷偷做点东西/scihub/kajan2021_fulltext.xml'


def clean(s):
    s = re.sub(r'<[^>]+>', '', s)
    return ' '.join(s.split())


def tables(xml):
    out = []
    for m in re.finditer(r'<table-wrap[^>]*>(.*?)</table-wrap>', xml, re.S):
        seg = m.group(1)
        cap = re.search(r'<caption>(.*?)</caption>', seg, re.S)
        cap_txt = clean(cap.group(1)) if cap else ''
        heads = [clean(h) for h in re.findall(r'<th[^>]*>(.*?)</th>', seg, re.S)]
        rows = []
        for r in re.findall(r'<tr[^>]*>(.*?)</tr>', seg, re.S):
            cells = [clean(c) for c in re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)]
            if cells:
                rows.append(cells)
        out.append({'caption': cap_txt, 'heads': heads, 'rows': rows})
    return out


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    xml = io.open(XML_PATH, encoding='utf-8', errors='ignore').read()
    T = tables(xml)
    print("=" * 98)
    print("★ Kajan 2021 逐表提取（共 %d 个 table-wrap）" % len(T))
    print("=" * 98)

    for i, t in enumerate(T):
        print("\n" + "-" * 98)
        print("  表 %d：%s" % (i + 1, t['caption'][:150]))
        print("  列：%s" % t['heads'])
        print("  行数：%d" % len(t['rows']))
        for r in t['rows'][:26]:
            print("    %s" % r[:9])

    # ---------- 斜率表（含 Eu:TODGA / Am:TODGA）----------
    print("\n" + "=" * 98)
    print("★ 斜率表（n 随稀释剂）与其自校验")
    print("=" * 98)
    slope_rows = []
    for t in T:
        if any('TODGA' in h for h in t['heads']) and \
                any('Eu' in h for h in t['heads']):
            for r in t['rows']:
                # 每行可能是 6 列（两个稀释剂并列）
                for j in range(0, len(r), 3):
                    if j + 2 < len(r):
                        slope_rows.append((r[j], r[j + 1], r[j + 2]))
            break
    print("  %-16s %14s %14s" % ("稀释剂", "Eu:TODGA", "Am:TODGA"))
    vals = []
    for d, e, a in slope_rows:
        print("  %-16s %14s %14s" % (d[:16], e, a))
        for v in (e, a):
            try:
                vals.append(float(v))
            except ValueError:
                pass
    if vals:
        print("\n  ⇒ 斜率范围：%.2f – %.2f（%d 个数值）" % (min(vals), max(vals), len(vals)))
        ok = 2.4 <= min(vals) and max(vals) <= 4.2
        print("  ⇒ 自校验（应在 2.5–4.0 附近）：%s"
              % ("通过 ✓" if ok else "★ 超出预期范围，需核对解析"))

    # ---------- 稀释剂家族表 ----------
    print("\n" + "=" * 98)
    print("★ 稀释剂家族与条件（表 1）")
    print("=" * 98)
    if T and 'Diluent family' in T[0]['heads']:
        print("  %s" % T[0]['heads'])
        for r in T[0]['rows']:
            print("  %s" % r)

    # ---------- 输出 ----------
    fp = os.path.join(OUT_DIR, 'kajan_slopes.csv')
    with open(fp, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['diluent', 'slope_Eu_TODGA', 'slope_Am_TODGA'])
        for d, e, a in slope_rows:
            w.writerow([d, e, a])
    print("\n-> %s" % fp)

    with open(os.path.join(OUT_DIR, 'kajan_tables.json'), 'w', encoding='utf-8') as f:
        json.dump(T, f, ensure_ascii=False, indent=1)
    print("-> %s" % os.path.join(OUT_DIR, 'kajan_tables.json'))


if __name__ == "__main__":
    raise SystemExit(main())