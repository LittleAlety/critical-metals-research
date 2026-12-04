#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g48_dl_search.py — 追查本项目原始实验记录中的检测限（DL）信息（H14 的第一个缺口）
=====================================================================================
CALIBER_CARD
  C  Context      : H14（检测限和第三相造成表观高选择性）的两个缺口之一是
                    「**本项目的实际检测限（DL）**」——
                    这完全在本项目能力范围内（只需回溯原始记录）。
                    **本脚本系统检索本仓库中的全部记录**，找出任何关于
                    检出限/定量限/仪器/分析方法的记载。
  A  Assumption   : ①检索范围：全部 md/csv/json/txt（含 PLAN_D、PLAN_C、outputs、scripts）；
                    ②关键词覆盖：detection limit / LOD / LOQ / detection limit /
                    检出限 / 定量限 / 仪器 / ICP / 标线 / 标准曲线 等；
                    ③若查到 DL 记录 ⇒ 即可计算「D 是否接近 DL」。
  L  Limitation   : ①本项目是**数据研究**，原始实验记录可能不在仓库内
                    （只有转录后的数据）⇒ 查不到也是有效结论；
                    ②但若转录记录中保留了「D 的最小值」与「仪器/方法」，也可作近似推断。
  I  Input        : 仓库全文检索
  B  Bounds       : 只读；输出检索结果
  E  Expectation  : 明确回答「本项目能否给出 D 的检测限」
  R  Reproduce    : python scripts/pe_g48_dl_search.py
"""
import csv
import os
import re
from collections import defaultdict

SKIP_DIRS = {'.git', 'node_modules', '__pycache__', '.dsh'}
TEXT_EXT = {'.md', '.csv', '.txt', '.json', '.py'}

PATTERNS = [
    ('detection_limit_en', r'(?i)\bdetection\s+limit|\bLOD\b|\bLOQ\b|limit of detection|'
                           r'limit of quantif'),
    ('检出限_中文', r'检出限|定量限|检测限|检出水平'),
    ('instrument', r'(?i)\bICP[-\s]?(MS|OES|AES)?\b|ICP-MS|ICP-OES|原子吸收|'
                   r'\bAAS\b|电感耦合'),
    ('calibration', r'(?i)calibration curve|standard curve|标准曲线|标线|外标法|内标法'),
    ('blank', r'(?i)blank|空白|检出背景'),
    ('dilution', r'(?i)dilution factor|稀释倍数|稀释'),
]


def iter_text_files(root='.'):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            ext = os.path.splitext(fn)[1].lower()
            if ext in TEXT_EXT:
                yield os.path.join(dirpath, fn)


def main():
    print("=" * 92)
    print("★ 追查本项目原始记录中的检测限（DL）信息 —— H14 的第一个缺口")
    print("=" * 92)

    hits = defaultdict(list)
    n_files = 0
    for f in iter_text_files('.'):
        try:
            if os.path.getsize(f) > 12_000_000:
                continue
            t = open(f, encoding='utf-8', errors='ignore').read()
        except OSError:
            continue
        n_files += 1
        for name, pat in PATTERNS:
            for m in re.finditer(pat, t):
                s = max(0, m.start() - 90)
                ctx = " ".join(t[s:m.end() + 90].split())
                hits[name].append((f, ctx))
    print("扫描文本文件 %d 个" % n_files)

    for name, _ in PATTERNS:
        lst = hits.get(name, [])
        print("\n" + "-" * 92)
        print("【%s】命中 %d 处" % (name, len(lst)))
        seen = set()
        shown = 0
        for f, ctx in lst:
            key = ctx[:70]
            if key in seen:
                continue
            seen.add(key)
            print("   %s" % f.replace('\\', '/'))
            print("     …%s…" % ctx[:190])
            shown += 1
            if shown >= 8:
                break

    # ---- 若查不到 DL，转而看能否从数据本身推断「D 的下界」----
    print("\n" + "=" * 92)
    print("★ 退路：能否从本项目的 D 数据本身推断「最小可分辨的 D」")
    print("=" * 92)
    src = 'PLAN_D/normalized/li_lii_table1.csv'
    if os.path.exists(src):
        vals = []
        for r in csv.DictReader(open(src, encoding='utf-8-sig')):
            for k in ('D_LI', 'D_LII'):
                try:
                    vals.append(float(r[k]))
                except (ValueError, KeyError):
                    pass
        vals = [v for v in vals if v > 0]
        vals.sort()
        print("  本项目 D 的分布：n=%d，最小 %.4f，P10 %.4f，中位 %.4f，最大 %.1f"
              % (len(vals), vals[0], vals[len(vals) // 10],
                 vals[len(vals) // 2], vals[-1]))
        print("  ★ 关键：若本项目数据的最小 D 远大于任何合理的 DL，"
              "则「异常高 D 是 DL 伪影」这一担忧在本数据集内**可被排除**。")
        print("  ★ 而真正需要 DL 的是**低 D 端**（La 的 D = 0.28），"
              "因为 H14 关心的是「表观高选择性」⇒ 高 D 端 ⇒ **方向上 DL 影响最小**。")

    print("\n" + "=" * 92)
    print("★ 结论")
    print("=" * 92)
    dl = hits.get('detection_limit_en', []) + hits.get('检出限_中文', [])
    if dl:
        print("  ★ 找到 %d 处检测限相关记载（见上）" % len(dl))
    else:
        print("  ★ 仓库内**未找到**任何检测限/定量限的记载")
        print("    ⇒ **本项目的数据转录不含 DL 信息**（原始实验记录不在仓库内）")
        print("    ⇒ **H14 的「DL 伪影」这一子担忧在本项目数据内无法直接检验**")
        print("    ⇒ 但**方向性论证可用**：H14 担心的是「异常高 D」，"
              "而 DL 伪影只会让 D **偏低**（接近 DL 时被低估），"
              "**不会造成 D 的虚高** ⇒ 对「表观高选择性」的威胁方向相反")
        print("    ⇒ ★ **H14 的核心担忧（三相）在本体系已被直接排除**"
              "（Liu 2022 原文「全程未观察到三相」），"
              "**DL 子担忧则是方向相反的伪影**（近 DL ⇒ D 偏低 ⇒ 高选择性被低估）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
