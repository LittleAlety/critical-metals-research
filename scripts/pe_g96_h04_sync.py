#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g96_h04_sync.py — 修复 H04 升级的跨文档同步 + 补 H04 条目正文
=====================================================================================
CALIBER_CARD
  C  Context      : H04 已升级为 SUPPORTED_WEAK（DEC-1100），判定表已更新，
                    但**汇总报告的标题与正文仍是 PENDING** ⇒ 跨文档不一致。
                    **★ 门禁没抓到**：现有 selfcheck 只检查「计数小节 vs 条目实际分布」，
                    **不检查「汇总报告条目 vs 判定表条目」** ⇒ 这是检查盲区。
  A  Assumption   : ①标题改为 SUPPORTED_WEAK；②正文补入升级依据；③计数小节同步。
  L  Limitation   : 只修 H04；其他假说的跨文档一致性由新增的门禁项持续检查。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md
  B  Bounds       : 就地修改
  E  Expectation  : H04 标题与正文同步；计数 5/7/1/4
  R  Reproduce    : python scripts/pe_g96_h04_sync.py
"""
import io
import re

P = 'outputs/H01_H17_CONSOLIDATED_REVIEW.md'
t = io.open(P, encoding='utf-8').read()

# ---------- 1) 标题 ----------
old_h = '### H04 正构链长的最优区间 —— PENDING'
new_h = '### H04 正构链长的最优区间 —— SUPPORTED_WEAK（★ 2026-12-04 升级，PE-G95）'
if old_h in t:
    t = t.replace(old_h, new_h, 1)
    print('标题已更新')
else:
    m = re.search(r'### H04[^\n]*', t)
    print('标题实际写法：%s' % (m.group(0) if m else '未找到'))
    if m:
        t = t[:m.start()] + new_h + t[m.end():]
        print('标题已按正则更新')

# ---------- 2) 正文补升级块 ----------
m = re.search(r'### H04[^\n]*\n', t)
if m:
    start = m.end()
    nxt = t.find('\n### ', start)
    if nxt < 0:
        nxt = len(t)
    body = t[start:nxt]
    NEW = """
**★★★★★ 2026-12-04 PE-G95：判定升级 PENDING → SUPPORTED_WEAK**

**★ 触发**：**Mowafy 2014 Table 1 的原文级逐格验证**（80 值：79 一致 + 1 处转录误差已修正
TODGA Nd 1.56→1.57）后发现：**原文表格本身即给出「最优区间」**。

**★ 验证后的 D 序列（第一组：正构，甲苯 / 1.5 M HNO₃ / 0.1 M）**

| 金属 | C4 | C6 | C8 | C12 | 形态 |
|---|---|---|---|---|---|
| La | 0.95 | 0.88 | 0.75 | **0.81** | C8 下探、C12 回升 |
| Nd | 2.61 | 2.31 | 1.57 | 1.41 | **唯一严格单调下降** |
| Sm | 3.11 | **3.72** | 2.32 | 1.12 | **C6 峰** |
| Eu | 3.01 | **3.41** | 2.53 | 2.26 | **C6 峰** |
| Gd | 3.20 | **4.11** | 2.16 | 1.21 | **C6 峰** |
| Dy | 5.12 | **5.62** | 4.32 | **4.78** | **C6 峰** + C8 下探、C12 回升 |
| Er | 5.81 | **6.12** | 5.12 | **5.33** | **C6 峰** + C8 下探、C12 回升 |
| Lu | 6.71 | **6.95** | 5.31 | **6.21** | **C6 峰** + C8 下探、C12 回升 |

**★ ⇒ 8 金属中 7 个的 D 序列非单调**（6 个 C6 峰 + La 的下探-回升）；
**Dy/Er/Lu 还出现「C8 下探、C12 回升」的二段非单调**；**唯一例外是 Nd**
⇒ **最优链长 = C6（多数金属）**。

**★ 与本项目 SF 序列的并列关系（关键，不可混淆）**
- 本项目 **SF(Nd/Dy)** 修正后：C4 0.5098 → C6 0.4110 → C8 **0.3634** → C12 0.2950（**严格单调下降**）
- 而 **Nd 的 D 峰在 C4、Dy 的 D 峰在 C6** ⇒ **SF 单调下降与 D 的 C6 峰不矛盾**
  （分子分母各自达峰，比值仍可单调）

**★ ⇒ 精确表述**
> **「萃取能力（D）存在最优链长（C6，多数金属）；分离能力（SF）在同区间单调变化
> —— 二者是不同的响应。」**

**★ 独立印证**：Sasaki 2001（n-dodecane，1 M HNO₃）中 **C6→C8 平坦（−0.05 log）、
C8→C10 下降（−0.42 log）** ⇒ 两套文献、两种稀释剂都支持「非单调/平坦段」。

**★ 边界**：①只有 4 个链长点（C4/C6/C8/C12）⇒ C6 峰的形状细节未知；
②8 金属（非全镧系）；③单一稀释剂（甲苯）、单一酸度（1.5 M）；
④**稀释剂改变函数形状**（toluene 单调 vs n-dodecane 平坦）⇒
**「最优区间」必须在特定稀释剂内陈述（DEC-921）**。

**★ 两处修正**
- **Mowafy 表注豁免列表笔误**：原文「Except for La(III) and Sm(III)」，
  但数据显示 **La 与 Nd** 下降、**Sm 实际上升** ⇒ 引用须注明该笔误
- **本项目转录 TODGA Nd 1.56→1.57**（SF C8 0.3611→0.3634，不改变任何结论）
"""
    if 'PE-G95' not in body:
        t = t[:nxt] + NEW + t[nxt:]
        print('H04 正文已补升级块')

# ---------- 3) 计数小节 ----------
sec = re.search(r'(## 一、判定计数)(.*?)(\n## )', t, re.S)
if sec:
    body = sec.group(2)
    nb = body
    nb = re.sub(r'(\|\s*\*\*SUPPORTED_WEAK\*\*\s*\|\s*)\d+', r'\g<1>5', nb)
    nb = re.sub(r'(\|\s*\*\*PENDING\*\*\s*\|\s*)\d+', r'\g<1>7', nb)
    # 假说清单同步
    nb = nb.replace('H01, H06, H08, H15', 'H01, **H04**, H06, H08, H15')
    nb = nb.replace('H02, H03, H04, H07, H10, H13, H14, H16',
                    'H02, H03, H07, H10, H13, H14, H16')
    if nb != body:
        t = t[:sec.start(2)] + nb + t[sec.end(2):]
        print('计数小节已更新')
    else:
        print('计数小节无需改动（或格式不同）')
        print('  实际内容片段：%s' % ' '.join(body.split())[:300])

io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('\n验证：')
print('  H04 标题含 SUPPORTED_WEAK:', 'H04 正构链长的最优区间 —— SUPPORTED_WEAK' in chk)
print('  H04 正文含 PE-G95:', 'PE-G95' in chk)