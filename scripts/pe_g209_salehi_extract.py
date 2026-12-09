#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g209_salehi_extract.py — Salehi 2025 数据提取（本轮成功获取的 PDF）
=====================================================================================
CALIBER_CARD
  C  Context      : **Week 1 检索中，Salehi 2025 PDF 成功获取（1,476,978 字节、14 页、54,443 字符）。**
                    **★ 该文是 PLAN U 2.0 `source_registry.csv` 中的 `SRC-SALEHI-2025`，"
                    "`data_available` 写「Open-access article plus two DOCX supplementary files""
                    "（3.75 MB 和 1.45 MB），**补充文件尚未下载**」。"
                    **★★ 本轮状态**：**PDF 正文已获取；两个 DOCX 补充文件【仍未获取】。**
                    **★ 从正文可提取的信息**：
                    **① 体系：1 M HCl，REEs 混合氧化物（来自废 Ni-MH 电池）溶解；**
                    **② 萃取剂：Cyanex 272 / Cyanex 572 / Cyanex 923 / PC 88A + TBP（相改性剂）；**
                    **③ 金属：La / Ce / Pr / Nd / Sm（**轻稀土**，非全序列）；**
                    **④ 分析：ICP-OES（Optima7000 与 Avio）与 ICP-MS（Nexion5000），均为 PerkinElmer；**
                    **⑤ **给出了分离因子**：**β(Ce/La)=12、β(Nd/La)=87、β(Pr/La)=127**；**
                    **⑥ 条件：pH ≤ 2 时 La 亲和力低；pH ≥ 3.5 时 La 可与其余元素分离。**
  A  Assumption   : ①**该数据可用于什么**：**轻稀土的相邻/非相邻对分离因子** ⇒
                      可**独立检验** PLAN U 1.0 关于「SF 与效率排序」的讨论；
                    ②**该数据不能用于什么**：**不是全序列（只有 5 个金属，且都是轻稀土）**
                      ⇒ **不能进 G5 的锁箱**，也不能做跨镧系形状分析。
  L  Limitation   : ①**只提取到正文的定性/少量定量结论**，没有完整数据表（表在 DOCX SI 里）；
                    ②**未获取 DOCX** ⇒ 无法得到逐条件 D 值。
  I  Input        : scihub/salehi2025_raremetals.pdf（本轮下载）
  B  Bounds       : 只读；输出提取结果
  R  Reproduce    : python scripts/pe_g209_salehi_extract.py
"""
import io
import os
import re

import pymupdf

OUT = 'PLAN_U_2_0/week1'
PDF = 'F:/偷偷做点东西/scihub/salehi2025_raremetals.pdf'


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ Salehi 2025 数据提取")
    print("=" * 100)

    if not os.path.exists(PDF):
        print("  **PDF 不存在**")
        return 1
    d = pymupdf.open(PDF)
    t = ' '.join(' '.join(d[i].get_text().split()) for i in range(d.page_count))
    print("\n  文件：%s" % PDF)
    print("  页数 %d ；字符 %d" % (d.page_count, len(t)))

    # ---------- 提取分离因子 ----------
    print("\n【1】分离因子（正文报告值）")
    print("=" * 100)
    sf = {}
    for m in re.finditer(r'β\s*([A-Za-z]{1,2})\s*/\s*([A-Za-z]{1,2})\s*=\s*(\d+(?:\.\d+)?)',
                         t):
        sf[(m.group(1), m.group(2))] = float(m.group(3))
    if not sf:
        # 尝试 a/b 形式
        for m in re.finditer(r'[βb]\s*([A-Z][a-z]?)\s*/\s*([A-Z][a-z]?)\s*=\s*(\d+(?:\.\d+)?)', t):
            sf[(m.group(1), m.group(2))] = float(m.group(3))
    for (a, b), v in sf.items():
        print("  β(%s/%s) = **%.1f**" % (a, b, v))
    if sf:
        print("\n  ⇒ 共 %d 个分离因子" % len(sf))

    # ---------- 金属覆盖 ----------
    print("\n【2】金属覆盖")
    print("=" * 100)
    metals = sorted(set(re.findall(r'\b(La|Ce|Pr|Nd|Sm|Eu|Gd|Tb|Dy|Ho|Er|Tm|Yb|Lu)\b', t)))
    print("  正文出现的镧系：%s（%d 个）" % (metals, len(metals)))
    print("  ⇒ %s" % ("**轻稀土为主，不是全序列**" if len(metals) <= 6
                       else "覆盖较多"))

    # ---------- 体系条件 ----------
    print("\n【3】体系条件")
    print("=" * 100)
    for kw, label in [(r'(\d+(?:\.\d+)?)\s*M\s*HCl', 'HCl 浓度'),
                      (r'Cyanex\s*\d+', '萃取剂'),
                      (r'PC\s*88A', 'PC88A'),
                      (r'TBP', 'TBP'),
                      (r'ICP-OES', 'ICP-OES'),
                      (r'ICP-MS', 'ICP-MS')]:
        found = sorted(set(re.findall(kw, t, re.I)))
        if found:
            print("  %-14s %s" % (label, found[:6]))

    # ---------- 判定 ----------
    print("\n" + "=" * 100)
    print("★ 这份数据能用于什么、不能用于什么")
    print("=" * 100)
    print("""
  **★ 能用于**：
  **· 独立的「轻稀土相邻对分离因子」数据**（βCe/La=12、βNd/La=87、βPr/La=127）
    ⇒ 可作为**关于 SF 量级的外部参照**；
  **· 确认了「Cyanex 572 + PC88A + TBP 组合优于单一萃取剂」**（原文结论）。

  **★★ 不能用于**：
  **· G5 的锁箱** —— 只有 5 个金属且都是轻稀土，**不是全序列**；
  **· 跨镧系形状分析** —— 缺中重稀土；
  **· 浓度序列分析** —— 本文主要是 pH 与萃取剂组合的筛选，不是配体浓度扫描。

  **★★ ⇒ 对 PLAN U 2.0 的贡献：**
  **它是【第 3 个可用于「轻稀土 SF 量级参照」的独立来源】（前两个是 Turgeon 的 P507 跨文献 SF、
  Zhang 2020 的相邻对 SF 综述），但它【不能】把 G5 从「不可行」变成「可行」。**
""")

    # ---------- 写输出 ----------
    import csv
    fp = os.path.join(OUT, 'salehi_2025_extracted.csv')
    with io.open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['pair', 'separation_factor', 'source', 'data_status',
                    'note'])
        for (a, b), v in sf.items():
            w.writerow(['%s/%s' % (a, b), v, 'SRC-SALEHI-2025',
                        'reported_table_value',
                        'from PDF body text; supplementary DOCX not retrieved'])
    print("\n-> %s" % fp)

    md = os.path.join(OUT, 'SALEHI_2025.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# Salehi 2025 提取结果（PLAN U 2.0 Week 1）\n\n")
        W("**生成**：`scripts/pe_g209_salehi_extract.py`\n")
        W("**来源**：`scihub/salehi2025_raremetals.pdf`（1,476,978 字节，14 页，54,443 字符）\n")
        W("**获取状态**：**PDF 正文 ✅ / 两个 DOCX 补充文件 ❌ 未获取**\n\n---\n\n")
        W("## 一、体系\n\n")
        W("- **1 M HCl**，REEs 混合氧化物（来自废 Ni-MH 电池）溶解\n")
        W("- 萃取剂：**Cyanex 272 / Cyanex 572 / Cyanex 923 / PC 88A** + **TBP**（相改性剂）\n")
        W("- 分析：**ICP-OES（Optima7000、Avio）+ ICP-MS（Nexion5000）**，均为 PerkinElmer\n\n")
        W("## 二、分离因子（正文报告值）\n\n")
        W("| 对 | β |\n|---|---|\n")
        for (a, b), v in sf.items():
            W("| %s/%s | **%.1f** |\n" % (a, b, v))
        W("\n## 三、金属覆盖\n\n")
        W("**%s（%d 个）** ⇒ **轻稀土为主，不是全序列**\n\n" % (metals, len(metals)))
        W("## 四、能用于什么 / 不能用于什么\n\n")
        W("**能用于**：\n\n")
        W("- 独立的「轻稀土相邻对 SF」外部参照；\n")
        W("- 确认「Cyanex 572 + PC88A + TBP 组合优于单一萃取剂」（原文结论）。\n\n")
        W("**不能用于**：\n\n")
        W("- **G5 锁箱**（只有 5 个轻稀土，非全序列）；\n")
        W("- 跨镧系形状分析（缺中重稀土）；\n")
        W("- 浓度序列分析（本文是 pH 与萃取剂组合筛选）。\n\n")
        W("## 五、对 2.0 的贡献\n\n")
        W("**它是第 3 个可用于「轻稀土 SF 量级参照」的独立来源，但【不能】把 G5 从「不可行」变成「可行」。**\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())