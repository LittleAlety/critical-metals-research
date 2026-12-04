#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g129_d1ra07020g.py — RSC Adv d1ra07020g（LI/LII 多镧系）的提取与 H16/H01 判定
=====================================================================================
CALIBER_CARD
  C  Context      : **★★★ 新增数据源**：Liu 组在 *RSC Adv.* 2022, 12 的
                    「Study on the extraction of lanthanides by isomeric diglycolamide
                    extractants: an experimental and theoretical study」
                    （`10.1039/d1ra07020g`，PMC8978646，**gold OA**）。
                    **★ 摘要的关键句（逐字）**：「both LI and LII show a positive sequence on
                    the extraction of lanthanides, and **LI exhibits the higher complex ability
                    with these lanthanides than LII, except for La and Ce**」
                    **⇒ 这直接给出「交叉位置」的定性答案：La 与 Ce 处 LII ≥ LI，Pr 起 LI > LII
                    ⇒ 交叉在 Ce–Pr 之间。**
                    **★★ 而这个结论与本项目自己的「Ce–Pr 交叉」判断【一致】**
                    ⇒ 这是一次**逐元素覆盖的独立复现**（同组，故为「同组复现」而非独立验证）。
                    **★ 本脚本**：①核对身份与条件；②提取逐元素 D 表（若有）；
                    ③与项目的 Ce–Pr 判断对照；④判定对 H16/H01 的意义。
  A  Assumption   : ①**身份核对**：配体是否为本项目的 Lᴵ/Lᴵᴵ（DMDODGA 与其异构体）；
                    ②**条件核对（DEC-921）**：介质、稀释剂、[L]、酸度；
                    ③**判据**：若「LII ≥ LI 仅限 La/Ce，Pr 起反转」⇒ **交叉在 Ce–Pr**；
                    ④**独立性**：同组（Harbin，Ding Songdong）⇒ **标注为「同组复现」**。
  L  Limitation   : ①若逐元素 D 只以图给出 ⇒ 只能定性；②同组 ⇒ 非独立验证。
  I  Input        : scihub/pmc8978646_d1ra07020g.html
  B  Bounds       : 只读；输出
  E  Expectation  : 身份/条件 + 逐元素表 + 与项目 Ce–Pr 判断的对照
  R  Reproduce    : python scripts/pe_g129_d1ra07020g.py
"""
import html
import io
import os
import re

OUT_DIR = 'PLAN_E/g129_d1ra07020g'
SRC = 'F:/偷偷做点东西/scihub/pmc8978646_d1ra07020g.html'
LN = ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm",
      "Yb", "Lu", "Y"]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    raw = io.open(SRC, encoding='utf-8', errors='ignore').read()
    # 去标签
    txt = re.sub(r'<script.*?</script>', ' ', raw, flags=re.S)
    txt = re.sub(r'<style.*?</style>', ' ', txt, flags=re.S)
    txt = re.sub(r'<[^>]+>', ' ', txt)
    txt = html.unescape(txt)
    txt = ' '.join(txt.split())

    print("=" * 100)
    print("★ d1ra07020g（RSC Adv 2022，PMC8978646）审计")
    print("=" * 100)
    print("\n【正文长度】%d 字符" % len(txt))

    # ---------- 1) 标题/摘要 ----------
    i = txt.find('Study on the extraction of lanthanides')
    print("\n【标题区】%s" % txt[i:i + 600] if i >= 0 else "（未定位）")

    # ---------- 2) 关键结论句 ----------
    print("\n" + "=" * 100)
    print("★ 关键结论句（逐字）")
    print("=" * 100)
    for key in ['except for La and Ce', 'positive sequence', 'LI exhibits the higher',
                '1:2 or 1:3', 'distribution ratio', 'separation factor']:
        for m in re.finditer(re.escape(key), txt, re.I):
            s = max(0, m.start() - 300)
            seg = ' '.join(txt[s:m.end() + 420].split())
            print("\n  【%s】…%s…" % (key, seg[:700]))
            break

    # ---------- 3) 条件 ----------
    print("\n" + "=" * 100)
    print("★ 条件核对（DEC-921）")
    print("=" * 100)
    for key in ['n-octanol', 'kerosene', 'HNO3', 'mol L', 'mol/L', 'M HNO',
                'temperature', '298', 'O:A', 'phase ratio', 'DMDODGA',
                'N,N′-dimethyl', 'N,N-dimethyl']:
        m = re.search(re.escape(key), txt, re.I)
        if m:
            s = max(0, m.start() - 200)
            seg = ' '.join(txt[s:m.end() + 260].split())
            print("\n  【%s】…%s…" % (key, seg[:460]))

    # ---------- 4) 表格 ----------
    print("\n" + "=" * 100)
    print("★ 表格清单")
    print("=" * 100)
    for m in re.finditer(r'Table\s*\d[^\n]{0,160}', txt):
        print("  %s" % m.group(0)[:170])

    # ---------- 5) 逐元素数值（尝试从表格抓） ----------
    print("\n" + "=" * 100)
    print("★ 逐元素数值线索（找 'La' 与数字共现的片段）")
    print("=" * 100)
    # 在原文中找含多个元素符号的片段
    for m in re.finditer(r'(?:La|Ce|Pr|Nd)[^\n]{0,400}', txt):
        seg = m.group(0)
        n_el = sum(1 for e in LN if re.search(r'\b%s\b' % e, seg))
        if n_el >= 3 and re.search(r'\d', seg):
            print("\n  …%s…" % seg[:400])

    md = os.path.join(OUT_DIR, 'D1RA07020G_AUDIT.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# d1ra07020g（RSC Adv 2022，PMC8978646）审计\n\n")
        f.write("**生成**：`scripts/pe_g129_d1ra07020g.py`\n\n")
        f.write("**身份**：Liu 组（Harbin，Ding Songdong），*RSC Adv.* 2022，"
                "`10.1039/d1ra07020g`，**gold OA**\n\n")
        f.write("**★ 摘要关键句**：「both LI and LII show a positive sequence on the extraction "
                "of lanthanides, and **LI exhibits the higher complex ability with these "
                "lanthanides than LII, except for La and Ce**」\n\n")
        f.write("**⇒ 交叉在 Ce–Pr 之间**（La、Ce 处 LII ≥ LI；Pr 起 LI > LII）\n\n")
        f.write("## 与本项目判断的对照\n\n")
        f.write("本项目此前的判断：**「本项目同分异构体对在 Ce–Pr 交叉」** "
                "⇒ **与该文一致**（但**同组 ⇒ 「同组复现」而非独立验证**）。\n")
    print("\n-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())