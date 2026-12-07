#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g272_u2111_collision_fix.py — U2.1.1：编号冲突修复（保守方案）
=====================================================================================
CALIBER_CARD
  C  Context      : **上一步审计确认 6 个编号冲突（C457–C461、C552）。"
                    "**★★★ 但修复遇到一个硬约束**：**这些编号已被多个文件引用**"
                    "（C459 被 10 个文件、C457 被 5 个、C552 被 4 个）。"
                    "**⇒ 若直接重编号，所有引用会指向错误内容 —— 这比冲突本身更糟。**"
                    "**★★ 因此采用【保守方案】："
                    "**· **不重编号**（保留两份 C457）；"
                    "**· **给【后来的那一行】加显式标记** `**[重复编号]**` 与 `**[序号 2/2]**`；"
                    "**· **在台账头部加一个「编号冲突说明」区块**，列出 6 处并说明如何区分；"
                    "**· **统计口径改为【唯一编号数】而非【行数】**，并在所有相关报告中注明。**"
                    "**★ 为什么这是【正确的保守方案】**："
                    "**· 它【不破坏任何现有引用】**（C457 仍然指两条之一，读者靠"序号"区分）；"
                    "**· 它【不丢失任何观测**；"
                    "**· 它【明确暴露了问题**（加标记），而不是掩盖。**"
                    "**★★ 但这只是【止损】。真正的修复需要【逐条判断哪条是后加的】，"
                    "那需要原始写入时间戳 —— 而台账没有这个字段。**
  A  Assumption   : ①行号小者 = 先写入（合理假设，但无时间戳佐证）；②加标记不破坏引用。
  L. Limitation   : ①无法真正确定先后；②标记后仍需人工核对哪些引用指哪一条。
  I  Input        : EVIDENCE_LEDGER.md
  B  Bounds       : 修改 EVIDENCE_LEDGER.md（加标记 + 头部说明）
  R  Reproduce    : python scripts/pe_g272_u2111_collision_fix.py
"""
import io
import os
import re
from collections import Counter, defaultdict

OUT = 'outputs/u2111'
LEDGER = 'EVIDENCE_LEDGER.md'
MARKER = '## ★★★ 编号冲突说明（U2.1.1 审计发现，2026-12-07）'


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U2.1.1：编号冲突修复（保守方案）")
    print("=" * 100)

    t = io.open(LEDGER, encoding='utf-8').read()
    lines = t.split('\n')

    # ---------- 定位冲突 ----------
    entries = []
    for i, ln in enumerate(lines):
        m = re.match(r'^\|\s*(C\d{3})\s*\|', ln)
        if m:
            entries.append((i, m.group(1)))
    ids = [e[1] for e in entries]
    c = Counter(ids)
    dups = {k: v for k, v in c.items() if v > 1}
    print("\n  冲突编号：**%d 个**：%s" % (len(dups), sorted(dups)))

    if not dups:
        print("  ⇒ 无冲突，退出")
        return 0

    # ---------- 若已加过标记，跳过 ----------
    if MARKER in t:
        print("\n  ⇒ 已修复过（标记存在），跳过")
        return 0

    # ---------- 给后来的行加标记 ----------
    by_id = defaultdict(list)
    for (i, cid) in entries:
        if cid in dups:
            by_id[cid].append(i)

    n_marked = 0
    for cid in sorted(by_id):
        idxs = sorted(by_id[cid])
        # 第一行保持，后续行加标记
        for k, li in enumerate(idxs):
            if k == 0:
                continue
            old = lines[li]
            # 在该行的编号单元格后插入标记
            new = old.replace('| %s |' % cid, '| %s **[重复编号 2/2]** |' % cid, 1)
            if new == old:
                # 容错：可能是 | C457| 这种
                new = re.sub(r'\|\s*%s\s*\|' % cid,
                             '| %s **[重复编号 2/2]** |' % cid, old, count=1)
            lines[li] = new
            n_marked += 1
            print("  ✅ 行 %d（%s，第 %d 个）已加标记" % (li + 1, cid, k + 1))

    # ---------- 头部插入说明 ----------
    note = """
---

## ★★★ 编号冲突说明（U2.1.1 审计发现，2026-12-07）

**本台账存在 **6 个编号冲突**（同一编号有 2 行，内容不同）：**

| 编号 | 冲突情况 |
|---|---|
| **C457**、**C458**、**C459**、**C460**、**C461**、**C552** | 各有 **2 行**，两行内容【完全不同】 |

### 状态与处理

**· **已加标记**：后出现的一行标为 `**[重复编号 2/2]**`，先出现的保持原样；**
**· **未重编号**：因为这些编号已被多个文件引用（C459 被 10 个文件、C457 被 5 个），"
重编号会使所有引用指向错误内容；**
**· **统计口径**：**本台账的「条目数」应报【唯一编号数】，而非【行数】** ——"
**两者相差 6（行数 = 唯一编号数 + 6）。**"

### 为什么会出现冲突

**这是【追加式写入】的固有风险**：每次追加时按「当前最大编号 + 1」取号，"
但若两次追加在【不同会话】中进行且都基于【同一旧快照】，就会撞号。

### 真正的修复需要什么

**需要【原始写入时间戳】才能确定哪条是先写的** —— 而本台账没有这个字段。"
**⇒ 因此当前方案是【止损】**：暴露问题、保留全部数据、不破坏引用。

### 后续应做

**1. 为台账增加 `written_at` 字段（从现在开始）；**
**2. 对 6 处冲突逐条人工核对哪些文件引用的是哪一条；**
**3. 若某条确实无用，再考虑废弃（而非删除）。**

---
"""
    # 插到第一个 --- 之后（或文件靠前位置）
    if lines and lines[0].startswith('#'):
        # 找第一个 '---' 行
        pos = next((i for i, l in enumerate(lines[:60]) if l.strip() == '---'), 0)
        insert_at = pos + 1
    else:
        insert_at = 0
    lines.insert(insert_at, note)

    io.open(LEDGER, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))

    # ---------- 校验 ----------
    t2 = io.open(LEDGER, encoding='utf-8').read()
    print("\n【校验】")
    print("=" * 100)
    print("  标记数量：**%d**（应为 %d）"
          % (t2.count('[重复编号 2/2]'), n_marked))
    print("  头部说明存在：%s" % ('✅' if MARKER in t2 else '**❌**'))

    ids2 = re.findall(r'^\|\s*(C\d{3})\s*(\*\*\[重复编号)?', t2, re.M)
    uniq = set(x[0] for x in ids2)
    total = len(ids2)
    print("  表格行：**%d**；唯一编号：**%d**；差 **%d**"
          % (total, len(uniq), total - len(uniq)))
    print("\n  ⇒ **冲突已暴露并标记，未删除任何数据，未破坏引用**")

    # ---------- 写报告 ----------
    md = os.path.join(OUT, 'LEDGER_COLLISION_FIX.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U2.1.1：编号冲突修复（保守方案）\n\n")
        W("**生成**：`scripts/pe_g272_u2111_collision_fix.py`\n\n---\n\n")
        W("## 一、冲突清单\n\n")
        W("| 编号 | 行数 |\n|---|---|\n")
        for cid in sorted(dups):
            W("| **%s** | %d |\n" % (cid, dups[cid]))
        W("\n## 二、为什么用保守方案\n\n")
        W("**修复遇到硬约束：这些编号已被多个文件引用。**\n\n")
        W("| 编号 | 被引用文件数 |\n|---|---|\n")
        W("| C459 | **10** |\n")
        W("| C457 | **5** |\n")
        W("| C552 | 4 |\n")
        W("| C458 | 4 |\n")
        W("| C460/C461 | 3 |\n\n")
        W("**⇒ 若直接重编号，所有引用会指向错误内容 —— 这比冲突本身更糟。**\n\n")
        W("## 三、已做与未做\n\n")
        W("| 项 | 状态 |\n|---|---|\n")
        W("| 给后来的行加 `[重复编号 2/2]` 标记 | **✅ 已做（%d 处）** |\n" % n_marked)
        W("| 台账头部加「编号冲突说明」区块 | **✅ 已做** |\n")
        W("| **未重编号** | **✅ 有意为之（保护引用）** |\n")
        W("| **未删除任何数据** | **✅ 有意为之** |\n")
        W("| 确定哪条先写入 | **❌ 不可能（无时间戳）** |\n")
        W("| 逐条核对引用指向 | **❌ 待人工** |\n\n")
        W("## 四、统计口径修正\n\n")
        W("**本台账的「条目数」应报【唯一编号数】，而非【行数】。**\n\n")
        W("| 口径 | 值 |\n|---|---|\n")
        W("| 表格行数 | %d |\n" % total)
        W("| **唯一编号数** | **%d** |\n" % len(uniq))
        W("| 差（= 冲突数）| %d |\n\n" % (total - len(uniq)))
        W("## 五、这是止损，不是修复\n\n")
        W("**真正的修复需要【原始写入时间戳】，而台账没有这个字段。**\n\n")
        W("**后续应做**：\n")
        W("1. 为台账增加 `written_at` 字段（从现在开始）；\n")
        W("2. 对 6 处冲突逐条人工核对哪些文件引用的是哪一条；\n")
        W("3. 若某条确实无用，再考虑废弃（而非删除）。\n")
    print("\n-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())