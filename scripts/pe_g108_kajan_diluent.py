#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g108_kajan_diluent.py — Kajan 2021 的「只变稀释剂」隔离：SF(Eu/Am) 与 n 的按稀释剂数据
=====================================================================================
CALIBER_CARD
  C  Context      : **★ 本项目已有的 Kajan 2021（`10.1039/D1RA07534A`，PMC9043636）**
                    正是「同一配体（TODGA）、同一酸、只变稀释剂」的隔离案例，
                    且摘要已给出关键结论：
                    「Distribution ratios … showed **high dependence on the diluent type**
                    as well as the carbon chain length within the same type of diluent.
                    The **highest distribution ratios** … as well as the **separation factors
                    of Eu³⁺ over Am³⁺** were observed in the **alkane diluents**」
                    ⇒ **这是统一结论的第二个「单变量」实例（维度 = 稀释剂）**，
                    且**带选择性数据**（SF(Eu/Am)）。
                    **★ 本项目的记录目前只覆盖「n 随稀释剂变化（3.7→2.74）」**，
                    尚未系统提取「SF(Eu/Am) 随稀释剂」与「同系稀释剂碳链长度」两条。
  A  Assumption   : ①从 Europe PMC 全文 XML 提取**按稀释剂的 D_Eu、D_Am、SF(Eu/Am)**；
                    ②提取「同系（如伯醇 C4–C10）内碳链长度」的效应；
                    ③**口径核对**：配体 TODGA（≠ 本项目 Lᴵ）、金属 Eu/Am（Am 是锕系，
                    非镧系）⇒ **只作「单变量」结构证据，不做数值与本项目合并**。
  L  Limitation   : ①Eu/Am 中 Am 非镧系 ⇒ **不能直接支撑「镧系选择性」**，
                    只能支撑「选择性对稀释剂的依赖」这一更一般的命题；
                    ②XML 里的数值可能藏在表格中，需按标签解析。
  I  Input        : Europe PMC 全文 XML（PMC9043636）
  B  Bounds       : 只读；输出
  E  Expectation  : 按稀释剂的 D_Eu/D_Am/SF + 同系碳链效应
  R  Reproduce    : python scripts/pe_g108_kajan_diluent.py
"""
import io
import json
import os
import re
import urllib.request

OUT_DIR = 'PLAN_E/g108_kajan_diluent'
XML_PATH = 'F:/偷偷做点东西/scihub/kajan2021_fulltext.xml'


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # ---------- 取 XML（带缓存）----------
    if not os.path.exists(XML_PATH):
        url = 'https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9043636/fullTextXML'
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        d = urllib.request.urlopen(req, timeout=90).read()
        open(XML_PATH, 'wb').write(d)
        print("已下载 XML：%d 字节" % len(d))
    xml = io.open(XML_PATH, encoding='utf-8', errors='ignore').read()
    print("=" * 98)
    print("★ Kajan 2021 全文 XML：%d 字符" % len(xml))
    print("=" * 98)

    # 去标签取纯文本（保留表格行）
    txt = re.sub(r'<[^>]+>', ' ', xml)
    txt = re.sub(r'\s+', ' ', txt)

    # ---------- 1) 摘要与关键结论 ----------
    print("\n【1】关键结论句")
    for key in ['high dependence on the diluent',
                'highest distribution ratios',
                'separation factors',
                'alkane',
                'carbon chain length',
                'unexpectedly high']:
        for m in re.finditer(re.escape(key), txt, re.I):
            seg = ' '.join(txt[max(0, m.start() - 320):m.start() + 420].split())
            print("\n  【%s】…%s…" % (key, seg[:640]))
            break

    # ---------- 2) 稀释剂清单 ----------
    print("\n" + "=" * 98)
    print("【2】稀释剂清单（从全文中找）")
    print("=" * 98)
    DIL = ['n-heptane', 'n-octane', 'n-decane', 'n-dodecane', 'cyclohexane',
           'toluene', 'xylene', 'chloroform', '1-octanol', '2-octanol',
           '1-hexanol', '1-butanol', '1-pentanol', '2-pentanone', '3-pentanone',
           'MIBK', 'nitrobenzene', 'isooctane', 'Exxal', 'kerosene']
    found = []
    for d in DIL:
        n = len(re.findall(re.escape(d), txt, re.I))
        if n:
            found.append((d, n))
    for d, n in sorted(found, key=lambda kv: -kv[1]):
        print("  %-14s 出现 %d 次" % (d, n))

    # ---------- 3) 表格结构 ----------
    print("\n" + "=" * 98)
    print("【3】表格清单与列名")
    print("=" * 98)
    for m in re.finditer(r'<table-wrap[^>]*>(.*?)</table-wrap>', xml, re.S):
        seg = m.group(1)
        lab = re.search(r'<label>([^<]*)</label>', seg)
        cap = re.search(r'<caption>(.*?)</caption>', seg, re.S)
        cap_txt = re.sub(r'<[^>]+>', ' ', cap.group(1)) if cap else ''
        # 列名
        heads = [re.sub(r'<[^>]+>', '', h).strip()
                 for h in re.findall(r'<th[^>]*>(.*?)</th>', seg, re.S)]
        print("\n  %s %s" % (lab.group(1) if lab else '?',
                             ' '.join(cap_txt.split())[:120]))
        print("     列：%s" % heads[:10])
        # 行数
        rows = re.findall(r'<tr[^>]*>(.*?)</tr>', seg, re.S)
        print("     行数：%d" % len(rows))

    # ---------- 4) 数值提取（表内）----------
    print("\n" + "=" * 98)
    print("【4】表格数值（前 3 行的逐格）")
    print("=" * 98)
    cnt = 0
    for m in re.finditer(r'<table-wrap[^>]*>(.*?)</table-wrap>', xml, re.S):
        seg = m.group(1)
        lab = re.search(r'<label>([^<]*)</label>', seg)
        for r in re.findall(r'<tr[^>]*>(.*?)</tr>', seg, re.S)[:3]:
            cells = [re.sub(r'<[^>]+>', '', c).strip()
                     for c in re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)]
            if cells:
                print("  %s | %s" % (lab.group(1) if lab else '?', cells[:9]))
        cnt += 1
        if cnt >= 4:
            break

    with open(os.path.join(OUT_DIR, 'kajan_diluent_inventory.json'), 'w',
              encoding='utf-8') as f:
        json.dump({'n_tables': len(re.findall(r'<table-wrap', xml)),
                   'diluents_found': found}, f, ensure_ascii=False, indent=2)
    print("\n-> %s" % os.path.join(OUT_DIR, 'kajan_diluent_inventory.json'))


if __name__ == "__main__":
    raise SystemExit(main())