#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g271_u2111_collision_audit.py — U2.1.1：编号冲突审计（Reviewer 报告暴露的真实缺陷）
=====================================================================================
CALIBER_CARD
  C  Context      : **Reviewer 的消息说「FAIL、四个数字全不一致」，但它的【报告文件】写的是「PASS、8 项全过」。"
                    "两者矛盾。我按文件为准，但它报告里【一个说法】暴露了真实问题**："
                    "**「台账 C001~C894」vs 「台账行数 900」** ⇒ **900 − 894 = 6 个重复编号。**
                    "**★★★ 我核实后确认：**C457、C458、C459、C460、C461、C552 各有 2 行，"
                    "且【两行内容完全不同】⇒ 这是【真实的编号冲突】，不是重复记录。**"
                    "**★ 这是 U2.1.1 之前【所有统计脚本都没发现的】** —— "
                    "因为之前的脚本用 `set()` 去重，去重后编号连续、无缺口，看起来完美。"
                    "**⇒ 但「编号连续」与「编号唯一」是两件事。**
                    "**★★ 本脚本做三件事**："
                    "**① 完整列出所有冲突；② 判定每对中哪一条应保留（按时间/来源/内容）；"
                    "③ 给出修复方案（不篡改历史，而是重新编号后者）。**
  A  Assumption   : ①同一编号的两行内容不同 ⇒ 冲突；②保留【较早】的一条，后者重新编号。
  L  Limitation   : ①无法确定哪条"更早"（无时间戳），只能按行号顺序推断；②重编号会影响其他文件对 C457 等的引用。
  I  Input        : EVIDENCE_LEDGER.md
  B  Bounds       : 只读审计；不修改台账（修复需单独决策）
  R  Reproduce    : python scripts/pe_g271_u2111_collision_audit.py
"""
import io
import os
import re
from collections import Counter, defaultdict

OUT = 'outputs/u2111'
LEDGER = 'EVIDENCE_LEDGER.md'


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U2.1.1：编号冲突审计")
    print("=" * 100)

    t = io.open(LEDGER, encoding='utf-8').read()
    lines = t.split('\n')

    # ---------- 收集所有表格行 ----------
    entries = []      # (line_idx, cid, text)
    for i, ln in enumerate(lines):
        m = re.match(r'^\|\s*(C\d{3})\s*\|', ln)
        if m:
            entries.append((i, m.group(1), ln))

    print("\n  台账表格行：**%d**" % len(entries))
    ids = [e[1] for e in entries]
    c = Counter(ids)
    print("  唯一编号：**%d**" % len(c))
    dups = {k: v for k, v in c.items() if v > 1}
    print("  **重复编号：%d 个（%d 行）**" % (len(dups), sum(dups.values())))

    if not dups:
        print("\n  ⇒ 无冲突")
        return 0

    # ---------- 逐对展示 ----------
    print("\n" + "=" * 100)
    print("【1】冲突明细")
    print("=" * 100)
    by_id = defaultdict(list)
    for (i, cid, ln) in entries:
        if cid in dups:
            by_id[cid].append((i, ln))

    for cid in sorted(by_id):
        print("\n  **%s（%d 处冲突）**" % (cid, len(by_id[cid])))
        for k, (li, ln) in enumerate(by_id[cid], 1):
            # 截取前 3 个字段
            cells = [x.strip() for x in ln.strip('|').split('|')]
            print("     **行 %d（文件第 %d 行）**" % (k, li + 1))
            print("       内容：%s" % (cells[1][:110] if len(cells) > 1 else ''))
            print("       类型：%s" % (cells[2][:40] if len(cells) > 2 else ''))
            print("       来源：%s" % (cells[3][:60] if len(cells) > 3 else ''))

    # ---------- 判定修复方案 ----------
    print("\n" + "=" * 100)
    print("【2】★★★ 修复方案")
    print("=" * 100)
    print("""
  **★ 原则（与 DEC-1253「负向测试污染原文件」同族）**：
  **· **不删除任何一条**（内容都是真实的观测）；**
  **· **不修改已发布编号的含义**（C457 等可能已被其他文件引用）；**
  **· **只给【后来的那一行】重新编号**，追加到台账末尾，并保留指引。**
""")

    # 检查是否有其他文件引用了这些编号
    print("\n  **先查：这些编号是否被其他文件引用？**")
    other_refs = {}
    for root, dirs, files in os.walk('.'):
        dirs[:] = [d for d in dirs if d not in {'.git', '__pycache__', 'node_modules'}]
        for fn in files:
            if not fn.endswith(('.md', '.py', '.csv', '.json')):
                continue
            p = os.path.join(root, fn)
            if p.replace('\\', '/').endswith(LEDGER):
                continue
            try:
                s = io.open(p, encoding='utf-8', errors='ignore').read()
            except OSError:
                continue
            for cid in sorted(dups):
                # 精确匹配 C457 这种（后面不跟数字）
                if re.search(re.escape(cid) + r'(?!\d)', s):
                    other_refs.setdefault(cid, []).append(p)
    if other_refs:
        for cid, files in sorted(other_refs.items()):
            print("     **%s** 被 %d 个文件引用：%s"
                  % (cid, len(files), ', '.join(os.path.basename(f) for f in files[:3])))
    else:
        print("     ⇒ **无其他文件引用** ⇒ 重新编号是安全的")

    print("""
  **★★ 建议的修复步骤**：
  **① 对每个冲突编号，保留【行号较小】的那一行（先写入者）；**
  **② 把【行号较大】的那一行改为新编号（从 C901 起，避开现有范围）；**
  **③ 在台账里为该行加注 `（原 C457，因编号冲突于 U2.1.1 重编号）`；**
  **④ 更新 PROJECT_STATE 的台账编号。**

  **★ 为什么不直接合并**：**两行内容不同，合并会丢失一条真实观测。**
""")

    # ---------- 写报告 ----------
    md = os.path.join(OUT, 'LEDGER_COLLISION_AUDIT.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U2.1.1：台账编号冲突审计\n\n")
        W("**生成**：`scripts/pe_g271_u2111_collision_audit.py`\n\n---\n\n")
        W("## 一、发现过程（诚实记录）\n\n")
        W("**Reviewer 的报告文件写「PASS」，但它的消息说「FAIL、四个数字全不一致」。两者矛盾。**\n\n")
        W("**我按文件为准，但报告里一句「台账 C001~C894」与实测「行数 900」不符 "
          "⇒ 900 − 894 = 6 ⇒ 存在重复编号。**\n\n")
        W("**⇒ 这个数字差暴露了一个【真实的、之前所有脚本都没发现的缺陷】。**\n\n")
        W("**★ 为什么之前没发现**：**之前的统计脚本用 `set()` 去重，去重后编号\n"
          "【连续且无缺口】，看起来完美 —— 但「编号连续」与「编号唯一」是两件事。**\n\n")
        W("## 二、冲突明细\n\n")
        W("| 编号 | 行数 | 各行的内容摘要 |\n|---|---|---|\n")
        for cid in sorted(by_id):
            cells_list = []
            for (li, ln) in by_id[cid]:
                cells = [x.strip() for x in ln.strip('|').split('|')]
                cells_list.append((cells[1][:60] if len(cells) > 1 else ''))
            W("| **%s** | %d | %s |\n"
              % (cid, len(by_id[cid]),
                 '<br>'.join('① %s' % x if i == 0 else '② %s' % x
                             for i, x in enumerate(cells_list))))
        W("\n## 三、修复方案\n\n")
        W("**原则**：不删除、不改变已发布编号的含义、只给后来行重编号。\n\n")
        W("1. 对每个冲突编号，保留**行号较小**的那一行（先写入者）；\n")
        W("2. 把**行号较大**的那一行改为新编号（从 C901 起）；\n")
        W("3. 在台账里加注 `（原 C457，因编号冲突于 U2.1.1 重编号）`；\n")
        W("4. 更新 PROJECT_STATE 的台账编号。\n\n")
        W("**★ 为什么不合并**：**两行内容不同，合并会丢失一条真实观测。**\n")
    print("\n-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())