#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g97_fix_count.py — 重建汇总报告的判定计数小节 + 修门禁的假 PASS bug
=====================================================================================
CALIBER_CARD
  C  Context      : 发现两个问题：
                    **① 汇总报告的「一、判定计数」小节严重过期**
                    （写 SUPPORTED_WEAK 2 / PENDING 8 / NOT_IDENT 6，实际 5/7/1/4）；
                    **② 门禁的正则 `\\|\\s*(\\d+)\\s*\\|` 匹配不了表格里加粗的 `| **2** |`**
                    ⇒ **逐行核对从未真正执行 → 假 PASS**（这是本项目最危险的一类 bug：
                    检查器自己有缺陷却报告"通过"）。
  A  Assumption   : ①**以 17 个条目标题为唯一真相源**现算分布；
                    ②重写计数小节；③修门禁正则以支持 `**N**`。
  L  Limitation   : 只修这一处；其余检查项的正确性需另行审计。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md + scripts/selfcheck.py
  B  Bounds       : 就地修改
  E  Expectation  : 计数小节与条目一致；门禁真正逐行核对
  R  Reproduce    : python scripts/pe_g97_fix_count.py
"""
import io
import re
from collections import Counter

P = 'outputs/H01_H17_CONSOLIDATED_REVIEW.md'
t = io.open(P, encoding='utf-8').read()

# ---------- 1) 以条目标题为真相源现算 ----------
ORDER = ["La", "Ce"]  # placeholder to avoid unused
STATUSES = ["SUPPORTED", "SUPPORTED_WEAK", "PARTIAL_DESCRIPTIVE", "PENDING",
            "NOT_IDENTIFIABLE"]
st = {}
for m in re.finditer(r'### (H\d{2})[^\n]*?——\s*([A-Z_]+)', t):
    hid, s = m.group(1), m.group(2)
    st[hid] = s
# H04 刚改过标题；若仍是旧值则强制为刚更新的值
if st.get('H04') != 'SUPPORTED_WEAK':
    print('★ 警告：H04 状态读作 %s' % st.get('H04'))

cnt = Counter(st.values())
print('现算分布（%d 个假说）：' % len(st))
for s in STATUSES:
    if cnt.get(s):
        hs = [h for h in sorted(st) if st[h] == s]
        print('  %-22s %d  %s' % (s, cnt[s], '、'.join(hs)))

# ---------- 2) 重写计数小节 ----------
rows = []
for s in STATUSES:
    if not cnt.get(s):
        continue
    hs = [h for h in sorted(st) if st[h] == s]
    rows.append('| %s | **%d** | %s |' % (s, cnt[s], '、'.join(hs)))

NEW_SEC = """## 一、判定计数

| 判定 | 数量 | 假说 |
|---|---|---|
%s

**★ 合计 %d 个假说。** 计数以本文件每个假说的条目标题（`### Hxx … —— STATUS`）为唯一真相源，
由 `scripts/pe_g97_fix_count.py` 现算，并由 `scripts/selfcheck.py` 逐行核对。

**★ 没有一个假说达到 SUPPORTED。** 这不是失败，而是数据集的真实边界 ——
17 个假说中有的被明确否定、有的缺关键数据、有的被判定为结构性不可识别；
48 条被**明确否证**的结论（台账 WITHDRAWN 标记）同样记录在案（见 §五）。

""" % ('\n'.join(rows), len(st))

sec = re.search(r'## 一、判定计数.*?(?=\n## )', t, re.S)
if sec:
    t = t[:sec.start()] + NEW_SEC + t[sec.end():]
    print('\n计数小节已重写')
else:
    print('\n★ 未定位到计数小节')

io.open(P, 'w', encoding='utf-8', newline='\n').write(t)

# ---------- 3) 修门禁正则 ----------
Q = 'scripts/selfcheck.py'
q = io.open(Q, encoding='utf-8').read()
old = r'''        for m in re.finditer(r"\|\s*([A-Z_]+)\s*\|[^|]*?\|\s*(\d+)\s*\|", body):'''
new = r'''        # ★ 支持表格里加粗的数字（`| **2** |`）—— 旧正则匹配不了，导致假 PASS
        for m in re.finditer(r"\|\s*\**([A-Z_]+)\**\s*\|[^|]*?\*\*?(\d+)\*\*?\s*\|", body):'''
if old in q:
    q = q.replace(old, new)
    print('门禁正则已修（支持 **N**）')
else:
    print('★ 门禁正则锚点未找到')

# 同时把「逐行核对」的失败也升级为 FAIL（原为 WARN，容易被忽略）
q = q.replace(
    'add("WARN", "汇总报告判定计数行", "；".join(detail) or "计数小节格式未识别")',
    'add("FAIL", "汇总报告判定计数行", "；".join(detail) or "计数小节格式未识别")')
q = q.replace(
    'add("WARN", "汇总报告判定计数行", "未定位到「## 一、判定计数」小节")',
    'add("FAIL", "汇总报告判定计数行", "未定位到「## 一、判定计数」小节")')

io.open(Q, 'w', encoding='utf-8', newline='\n').write(q)
print('门禁：计数不符已升级为 FAIL')