#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g113_chalmers_sf.py — Chalmers 520335 的 SF 表（配体浓度维度，本项目元素对 Nd/Dy）
=====================================================================================
CALIBER_CARD
  C  Context      : **★ 检索命中一个可能含「SF(Dy/Nd) 与 SF(Dy/Pr) 随 TODGA 浓度」数值表的
                    开放获取全文**（Chalmers research publication 520335）。
                    检索片段显示表头为 `c(TODGA)/M | SFDy/Nd | SFDy/Pr`，
                    首行 `0.01 → 39.0 ± 1.1 | 51.7 ± 2.1`、`0.05 → 6.2 ± …`
                    ⇒ **这正好是本项目的 Nd/Dy 元素对，且带不确定度**
                    ⇒ **可能是「第三个单变量隔离（维度 = 配体浓度）」，且带选择性数值。**
                    **★ 本脚本先做完整审计（身份/条件/图注限定），再提取该表。**
  A  Assumption   : ①**先核对身份与条件**（配体是否 TODGA、酸度、稀释剂、金属集）；
                    ②**提取 SF 表**（含不确定度）；
                    ③**自校验**：SF 应随浓度单调下降（若浓度升 ⇒ D 升但重端更早饱和 ⇒ SF 降）。
  L  Limitation   : ①该文主题可能是「SOLVENT 70」等工业溶剂体系 ⇒ 与本项目介质不同；
                    ②若 SF 的定义（Dy/Nd）与本项目 SF(Nd/Dy) 相反，须换算并标注。
  I  Input        : chalmers520335_TODGA_SF.pdf
  B  Bounds       : 只读；输出
  E  Expectation  : 身份/条件 + SF 表 + 是否可作为第三个隔离案例
  R  Reproduce    : python scripts/pe_g113_chalmers_sf.py
"""
import glob
import io
import os
import re

import pymupdf

OUT_DIR = 'PLAN_E/g113_chalmers_sf'

LIMIT = [
    r'assum', r'\bonly\b', r'\bexcept\b', r'however', r'whereas',
    r'approximately', r'detection limit', r'third phase', r'differs',
    r'not\s+(?:observed|determined|possible)', r'qualif', r'caveat',
]
RELEVANT = [
    r'TODGA', r'SF', r'separation factor', r'Dy', r'Nd', r'Pr',
    r'diluent', r'solvent', r'HNO3', r'nitric',
]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob('F:/偷偷做点东西/scihub/chalmers520335*.pdf')[0]
    doc = pymupdf.open(pdf)
    print("=" * 98)
    print("★ Chalmers 520335 审计：%d 页" % doc.page_count)
    print("=" * 98)

    full = " ".join(" ".join(p.get_text() for p in doc).split())
    print("\n【标题区】%s" % full[:900])

    # ---------- 1) 身份与条件 ----------
    print("\n" + "=" * 98)
    print("【1】配体 / 酸 / 稀释剂 / 金属")
    print("=" * 98)
    for key in ['TODGA', 'SOLVENT 70', 'Solvent 70', 'HNO3', 'nitric acid',
                'kerosene', 'dilu', 'Dy', 'Nd', 'Pr', 'separation factor',
                'SF']:
        idxs = [m.start() for m in re.finditer(re.escape(key), full)]
        if not idxs:
            continue
        i = idxs[0]
        seg = ' '.join(full[max(0, i - 200):i + 300].split())
        print("\n  【%s】（%d 处）…%s…" % (key, len(idxs), seg[:460]))

    # ---------- 2) SF 表定位与提取 ----------
    print("\n" + "=" * 98)
    print("【2】SF 表提取")
    print("=" * 98)
    # 找含 'SF' 与数字的表格块
    for pi in range(doc.page_count):
        t = doc[pi].get_text()
        if 'SF' in t and ('Dy' in t or 'Nd' in t):
            print("\n  --- p%d 含 SF 与 Dy/Nd ---" % (pi + 1))
            # 打印该页所有含 SF 的行
            for ln in t.split('\n'):
                if re.search(r'SF|Dy|Nd|Pr|TODGA', ln):
                    s = ln.strip()
                    if s:
                        print("     %s" % s[:150])

    # ---------- 3) 图注审计 ----------
    print("\n" + "=" * 98)
    print("【3】图注/表注审计")
    print("=" * 98)
    for pi in range(doc.page_count):
        lines = doc[pi].get_text().split('\n')
        for j, ln in enumerate(lines):
            s = ln.strip()
            if re.match(r'^(Fig(?:ure)?\.?\s*\d|Table\s*\d)', s, re.I):
                buf = [s]
                k = j + 1
                while k < len(lines) and len(buf) < 10:
                    nxt = lines[k].strip()
                    if not nxt or re.match(r'^(Fig(?:ure)?\.?\s*\d|Table\s*\d)',
                                           nxt, re.I):
                        break
                    buf.append(nxt)
                    k += 1
                c = ' '.join(buf)
                hq = [x for x in LIMIT if re.search(x, c, re.I)]
                rq = [x for x in RELEVANT if re.search(x, c, re.I)]
                flag = "★" if (hq and rq) else " "
                print("\n  %s p%-3d %s" % (flag, pi + 1, c[:380]))
                if hq and rq:
                    print("       限定：%s" % ', '.join(hq[:4]))


if __name__ == "__main__":
    raise SystemExit(main())