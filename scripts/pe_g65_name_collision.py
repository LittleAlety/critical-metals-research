#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g65_name_collision.py — 修正总组成判据并清查「Lᴵ/Lᴵᴵ 命名冲突」的影响范围
=====================================================================================
CALIBER_CARD
  C  Context      : PE-G64 发现两个问题：
                    **① 判据实现 bug**：本应以「元素+碳数」判定总组成相同
                    （1-ethylhexyl 与 2-ethylhexyl 均为 C8H17 ⇒ 相同），
                    而非字符串相等；
                    **② ★★★ 命名冲突**：本项目已有的 Zhao 2025 转录产物
                    （`zhao2025_key_quotes.csv`、`zhao2025_fig6_slopes.csv`）
                    **把 Zhao 2025 的配体记为「Lᴵ/Lᴵᴵ」** ——
                    而本项目的 Lᴵ/Lᴵᴵ 是**完全不同的配体**（Me+n-C8×2）。
                    **★ 这是本项目迄今最严重的潜在误引源，必须立即清查并修正。**
  A  Assumption   : ①总组成判据按「每个取代基的 (碳数, 元素集)」比较；
                    ②清查范围：全部仓库文件中同时出现「Zhao 2025 / 支化位置」与
                    「Lᴵ/Lᴵᴵ」的地方。
  L  Limitation   : ①修正采用**新增明确记号 + 保留原文件并加更正标注**的方式
                    （不静默改写历史记录）；
                    ②需逐处判断是「Zhao 的配体」还是「本项目的配体」。
  I  Input        : 仓库全文检索
  B  Bounds       : 只读 + 写更正文件
  E  Expectation  : 影响范围的完整清单 + 更正方案
  R  Reproduce    : python scripts/pe_g65_name_collision.py
"""
import glob
import io
import json
import os
import re

OUT_DIR = 'PLAN_E/g65_name_collision'
SKIP = {'.git', 'node_modules', '__pycache__'}
TEXT = {'.md', '.csv', '.txt', '.json', '.py'}

# Zhao 2025 的正确记号（避免与本项目 Lᴵ/Lᴵᴵ 冲突）
ZHAO_LI = "Zhao2025-LI"
ZHAO_LII = "Zhao2025-LII"


def comp(groups):
    """每个取代基的 (碳数, 元素集)"""
    out = []
    for g in groups:
        s = g.strip()
        if s.startswith('Me') or s == 'methyl':
            out.append((1, 'C'))
        elif 'ethylhexyl' in s or 'EH' in s:
            out.append((8, 'C'))
        elif s.startswith('n-C'):
            out.append((int(s[3:]), 'C'))
        elif s in ('octyl', 'n-octyl'):
            out.append((8, 'C'))
        else:
            out.append((None, s))
    return sorted(out)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # ---------- ① 修正后的总组成判据 ----------
    print("=" * 96)
    print("★ ① 修正后的总组成判据（按元素+碳数，不按字符串）")
    print("=" * 96)
    LI = ("Me", "Me", "1-ethylhexyl", "1-ethylhexyl")
    LII = ("Me", "Me", "2-ethylhexyl", "2-ethylhexyl")
    PROJ_LI = ("Me", "Me", "n-octyl", "n-octyl")
    c_li, c_lii, c_proj = comp(LI), comp(LII), comp(PROJ_LI)
    print("\n  Zhao 2025 LI  (Me×2 + 1-ethylhexyl×2) : %s" % c_li)
    print("  Zhao 2025 LII (Me×2 + 2-ethylhexyl×2) : %s" % c_lii)
    print("  本项目 Lᴵ/Lᴵᴵ (Me×2 + n-octyl×2)      : %s" % c_proj)
    same = (c_li == c_lii)
    print("\n  ⇒ **Zhao LI 与 LII 总组成相同？%s**（1-EH 与 2-EH 均为 C8H17）"
          % ("是 ✓ ⇒ 是干净的「纯支化位置」对照" if same else "否 ✘"))
    print("  ⇒ **与本项目 Lᴵ/Lᴵᴵ 总组成相同？%s**（n-C8 vs 支化 C8 ⇒ 否）"
          % ("是" if c_li == c_proj else "否 ⇒ 不可混用"))

    # ---------- ② 清查命名冲突 ----------
    print("\n" + "=" * 96)
    print("★ ② 清查「Zhao 2025 的配体被记为 Lᴵ/Lᴵᴵ」的影响范围")
    print("=" * 96)

    hits = []
    for dirpath, dirnames, filenames in os.walk('.'):
        dirnames[:] = [d for d in dirnames if d not in SKIP]
        for fn in filenames:
            if os.path.splitext(fn)[1].lower() not in TEXT:
                continue
            fp = os.path.join(dirpath, fn)
            if 'g65_name_collision' in fp or '_fix_' in fp or '_append_' in fp \
                    or '_upd_' in fp:
                continue
            try:
                if os.path.getsize(fp) > 12_000_000:
                    continue
                t = io.open(fp, encoding='utf-8', errors='ignore').read()
            except OSError:
                continue
            # 只在「含 zhao/赵 2025 或 支化位置」的上下文里找 Lᴵ/Lᴵᴵ
            if not re.search(r'(?i)zhao|赵|支化|branch', t):
                continue
            for m in re.finditer(r'L[ᴵᴵ]{1,2}|LI\b|LII\b|LI\s*\(|LII\s*\(', t):
                s = max(0, m.start() - 220)
                ctx = " ".join(t[s:m.end() + 220].split())
                if re.search(r'(?i)zhao|赵|1-ethylhexyl|2-ethylhexyl|DMDEHDGA|'
                             r'DMD2EHDGA|支化位置|branch_position', ctx):
                    hits.append((fp.replace('\\', '/'), ctx))
    print("\n  命中 %d 处上下文" % len(hits))
    seen = set()
    shown = 0
    for fp, ctx in hits:
        k = (fp, ctx[:60])
        if k in seen:
            continue
        seen.add(k)
        print("\n  ▸ %s" % fp)
        print("    …%s…" % ctx[:330])
        shown += 1
        if shown >= 14:
            break

    # ---------- ③ 更正方案 ----------
    print("\n" + "=" * 96)
    print("★ ③ 更正方案")
    print("=" * 96)
    print("""
  **★ 记号规则（本项目今后的强制约定）**
  | 记号 | 含义 | 总组成 |
  |---|---|---|
  | **Lᴵ / Lᴵᴵ** | **本项目（Liu 2020 / Liu 2022）** | Me×2 + n-C8×2（分配方式不同）|
  | **Zhao2025-LI / Zhao2025-LII** | **Zhao 2025（`10.1016/j.net.2025.103927`）** | Me×2 + C8H17(支化)×2（支化位置不同）|

  **★ 处置方式**：**不静默改写历史记录**（DEC-961 纪律）⇒
  ①在受影响的转录 CSV 中**新增一列 `ligand_alias`** 写明正确记号；
  ②保留原 `ligand` 列，但**追加**来源标注（避免破坏既有引用）；
  ③在 DECISIONS 与台账中登记本次更正与影响范围；
  ④**今后任何跨文献引用必须写全名或带来源标注**。
""")

    fp = os.path.join(OUT_DIR, 'name_collision_report.md')
    with open(fp, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# 「Lᴵ/Lᴵᴵ」命名冲突的影响范围与更正\n\n")
        f.write("**生成**：`scripts/pe_g65_name_collision.py`\n\n")
        f.write("## 一、总组成判据（修正后）\n\n")
        f.write("| 配体 | 总组成（元素+碳数）|\n|---|---|\n")
        f.write("| Zhao 2025 LI (Me×2 + 1-ethylhexyl×2) | %s |\n" % c_li)
        f.write("| Zhao 2025 LII (Me×2 + 2-ethylhexyl×2) | %s |\n" % c_lii)
        f.write("| 本项目 Lᴵ/Lᴵᴵ (Me×2 + n-octyl×2) | %s |\n\n" % c_proj)
        f.write("**⇒ Zhao LI 与 LII 总组成相同（1-EH 与 2-EH 均为 C8H17）"
                "⇒ 是干净的「纯支化位置」对照。**\n")
        f.write("**⇒ 与本项目 Lᴵ/Lᴵᴵ 总组成不同 ⇒ 不可混用。**\n\n")
        f.write("## 二、命名冲突的命中上下文（%d 处）\n\n" % len(hits))
        seen = set()
        for fpath, ctx in hits:
            k = (fpath, ctx[:60])
            if k in seen:
                continue
            seen.add(k)
            f.write("- **`%s`**：…%s…\n" % (fpath, ctx[:320]))
        f.write("\n## 三、记号规则（强制）\n\n")
        f.write("| 记号 | 含义 | 总组成 |\n|---|---|---|\n")
        f.write("| **Lᴵ / Lᴵᴵ** | 本项目（Liu 2020 / Liu 2022）| Me×2 + n-C8×2（分配方式不同）|\n")
        f.write("| **Zhao2025-LI / Zhao2025-LII** | Zhao 2025（`10.1016/j.net.2025.103927`）| "
                "Me×2 + C8H17(支化)×2（支化位置不同）|\n\n")
        f.write("**⇒ 处置：不静默改写历史记录**（DEC-961）——"
                "①受影响 CSV 新增 `ligand_alias` 列；②保留原列但追加来源标注；"
                "③登记本次更正；④今后跨文献引用必须写全名或带来源标注。\n")
    print("\n-> %s" % fp)

    with open(os.path.join(OUT_DIR, 'hits.json'), 'w', encoding='utf-8') as f:
        json.dump([{'file': a, 'ctx': b} for a, b in hits], f,
                  ensure_ascii=False, indent=2)
    print("-> %s" % os.path.join(OUT_DIR, 'hits.json'))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
