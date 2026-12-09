#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g187_hypothesis_consistency.py — 假设判定表的三方一致性核验（发现并修正矛盾）
=====================================================================================
CALIBER_CARD
  C  Context      : **盘点各 PLAN 时发现一个严重的文档不一致**：
                    **同一批假设（H01–H17）在【三个不同文件】里有【不同的判定】。**
                    **★ 具体发现**：
                    **① `PROJECT_STATE.md` 里有【两条】「终态分布」声明，数字不同**：
                      · 「SUPPORTED_WEAK 4 / PARTIAL_DESCRIPTIVE 1 / PENDING 9 / NOT_IDENTIFIABLE 4」
                      · 「SUPPORTED_WEAK 3 / PARTIAL_DESCRIPTIVE 1 / PENDING 8 / NOT_IDENTIFIABLE 5」
                      **（3+1+8+5 = 17 ✓；4+1+9+4 = 18 ✗ 多了一个）**
                    **② `PLAN_C/PLAN_C_COMPLETION_REPORT.md` 的判定与主状态文档不同**：
                      · PLAN_C 说 **H01 = PENDING**，主状态说 **H01 = SUPPORTED_WEAK**；
                      · PLAN_C 说 **H07 = NOT_IDENTIFIABLE**，主状态说 **H07 = NOT_SUPPORTED**；
                      · PLAN_C 说 **H16 = PENDING**，主状态说 **H16 = SUPPORTED_WEAK**；
                    **③ 存在权威终态表**：`outputs/HYPOTHESIS_TERMINAL_TABLE.md`（29639 字节）与
                      `PLAN_E/g47_terminal/TABLE_hypothesis_terminal.csv`。
                    **★★ ⇒ 必须先确定【哪一个才是权威】，然后修正其余文件。**
                    **这正是 DEC-678 记录过的「状态文档滞后被下游放大」问题的又一次出现。**
  A  Assumption   : ①**权威判据**：`outputs/HYPOTHESIS_TERMINAL_TABLE.md` 是专门的终态表，
                      且 DEC 里多次提到「终态总表已刷新」⇒ **以它为准**；
                    ②**一致性判据**：17 个假设的判定之和必须 = 17；
                    ③**修正原则**：**不改变任何判定本身，只统一表述** ——
                      若有判定冲突，按「最后修改时间」与「DEC 记录」决定。
  L  Limitation   : ①我无法判断哪个判定在【物理上】更对，只能判断哪个在【文档上】更新；
                    ②PLAN_C 报告可能反映的是 PLAN_C 结束时的状态，而非最新。
  I  Input        : outputs/HYPOTHESIS_TERMINAL_TABLE.md, PLAN_E/g47_terminal/*.csv,
                    PROJECT_STATE.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 只读（除非需要修正）
  E          : 三方对照表 + 权威判定 + 需修正清单
  R  Reproduce    : python scripts/pe_g187_hypothesis_consistency.py
"""
import csv
import io
import os
import re


def read_terminal_csv():
    p = 'PLAN_E/g47_terminal/TABLE_hypothesis_terminal.csv'
    if not os.path.exists(p):
        return {}
    out = {}
    for r in csv.DictReader(io.open(p, encoding='utf-8-sig')):
        keys = list(r.keys())
        # 找假设列与判定列
        hk = next((k for k in keys if 'hyp' in k.lower() or k.upper() == 'H'), None)
        vk = next((k for k in keys if 'status' in k.lower()
                   or 'verdict' in k.lower() or 'terminal' in k.lower()), None)
        if not hk or not vk:
            continue
        h = str(r[hk]).strip()
        if re.fullmatch(r'H\d{1,2}', h):
            out[h.zfill(3).replace('H0', 'H0')] = r[vk].strip()
    return out


def main():
    print("=" * 100)
    print("★ H01–H17 判定的三方一致性核验")
    print("=" * 100)

    # ---------- ① 读三处 ----------
    tt_path = 'outputs/HYPOTHESIS_TERMINAL_TABLE.md'
    tt = io.open(tt_path, encoding='utf-8', errors='ignore').read() \
        if os.path.exists(tt_path) else ''
    print("\n【1】权威终态表 `%s`（%d 字节）" % (tt_path, len(tt)))

    # 从 markdown 表格提取 H 行
    auth = {}
    for line in tt.splitlines():
        m = re.match(r'\s*\|\s*\*?\*?(H\d{1,2})\*?\*?\s*\|(.*)', line)
        if not m:
            continue
        h = 'H%02d' % int(m.group(1)[1:])
        rest = m.group(2)
        for kw in ('NOT_IDENTIFIABLE', 'NOT_SUPPORTED', 'SUPPORTED_WEAK',
                   'PARTIAL_DESCRIPTIVE', 'SUPPORTED', 'PENDING'):
            if kw in rest:
                auth[h] = kw
                break
    print("  解析出 %d 个假设的判定" % len(auth))
    for h in sorted(auth):
        print("     %-4s %s" % (h, auth[h]))

    # ---------- ② PROJECT_STATE 的两条声明 ----------
    st = io.open('PROJECT_STATE.md', encoding='utf-8').read()
    decls = [l for l in st.splitlines()
             if '终态分布' in l and ('SUPPORTED_WEAK' in l or 'PENDING' in l)]
    print("\n【2】PROJECT_STATE 中的「终态分布」声明：%d 条" % len(decls))
    for i, l in enumerate(decls):
        # 提取四个数字
        nums = re.findall(r'(SUPPORTED_WEAK|PARTIAL_DESCRIPTIVE|PENDING|NOT_IDENTIFIABLE)'
                          r'\s*\*{0,2}\s*(\d+)', l)
        if nums:
            total = sum(int(n) for _, n in nums)
            print("     声明 %d：%s ⇒ **合计 %d** %s"
                  % (i + 1,
                     " / ".join("%s %s" % (k, n) for k, n in nums),
                     total, "✓" if total == 17 else "**✗ 不等于 17**"))

    # ---------- ③ 逐假设对照 ----------
    print("\n" + "=" * 100)
    print("【3】三方逐假设对照")
    print("=" * 100)
    print("\n  %-4s %-22s %-22s %s" % ("假设", "权威终态表", "PROJECT_STATE", "PLAN_C 报告"))

    # PROJECT_STATE 的判定（从「终态分布」的括号里提取）
    st_map = {}
    for l in decls:
        for kw in ('SUPPORTED_WEAK', 'PARTIAL_DESCRIPTIVE', 'PENDING',
                   'NOT_IDENTIFIABLE'):
            m = re.search(re.escape(kw) + r'[^*]{0,4}\*{0,2}\s*[（(]([^)）]+)[)）]', l)
            if m:
                for h in re.findall(r'H\d{2}', m.group(1)):
                    st_map[h] = kw
    # PLAN_C
    pc = io.open('PLAN_C/PLAN_C_COMPLETION_REPORT.md',
                 encoding='utf-8', errors='ignore').read()
    pc_map = {}
    for line in pc.splitlines():
        m = re.match(r'\s*\|\s*\*?\*?(H\d{1,2})[^|]*\|(.*)', line)
        if m:
            h = 'H%02d' % int(m.group(1)[1:])
            for kw in ('NOT_IDENTIFIABLE', 'NOT_SUPPORTED', 'SUPPORTED_WEAK',
                       'PARTIAL_DESCRIPTIVE', 'SUPPORTED', 'PENDING'):
                if kw in m.group(2):
                    pc_map[h] = kw
                    break

    conflicts = []
    for i in range(1, 18):
        h = 'H%02d' % i
        a = auth.get(h, '—')
        s = st_map.get(h, '—')
        p = pc_map.get(h, '—')
        mark = ""
        vals = [v for v in (a, s, p) if v != '—']
        if len(set(vals)) > 1:
            mark = "  **←冲突**"
            conflicts.append((h, a, s, p))
        print("  %-4s %-22s %-22s %s%s" % (h, a, s, p, mark))

    # ---------- ④ 判决 ----------
    print("\n" + "=" * 100)
    print("【4】判决与需修正清单")
    print("=" * 100)
    print("\n  冲突数：**%d**" % len(conflicts))
    for (h, a, s, p) in conflicts:
        print("     %-4s 权威=%-20s 状态文档=%-20s PLAN_C=%s"
              % (h, a, s, p))

    print("""
  **★ 判定原则**：
  · **以 `outputs/HYPOTHESIS_TERMINAL_TABLE.md` 为权威**（它是专门的终态表，
    且 DEC 里多次提到「终态总表已刷新」）；
  · **PROJECT_STATE 的两条「终态分布」声明必须只保留一条**（数字之和须 = 17）；
  · **PLAN_C 报告无需改动** —— 它反映的是 **PLAN_C 结束时的状态**，
    应加一行注记「此表为 PLAN_C 时点状态；最新判定见 HYPOTHESIS_TERMINAL_TABLE.md」。

  **★★ 这是 DEC-678 记录过的问题的再次出现**：
  「状态文档的滞后会被下游自动化放大」。
  **⇒ 修正方式不是删掉旧文档，而是【在旧文档里标注时点】** ——
  **因为旧文档反映的是真实的历史状态，删掉它就丢失了演进记录。**

  **★★ ⇒ 纪律第二十条：任何「状态表」必须写明【时点】，且最新版必须放在固定路径**
  （本项目是 `outputs/HYPOTHESIS_TERMINAL_TABLE.md`），
  **其余文件只能引用它，不能复制它的数字。**
""")

    return 0


if __name__ == '__main__':
    raise SystemExit(main())