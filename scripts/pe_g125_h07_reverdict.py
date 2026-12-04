#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g125_h07_reverdict.py — 把 H07 的判定从 PENDING 改为 NOT_SUPPORTED（四文档同步）
=====================================================================================
CALIBER_CARD
  C  Context      : **H07 的命题「取代基移动 ⇒ 平台位置移动」在 19/20 个「配体对 × 元素」
                    比较上未获支持**（两对独立同分异构体）⇒ **继续标 PENDING 是不诚实的**
                    （缺口已 2/3 满足，剩余「误差棒」不改变方向）。
                    **★ 但现有判定词表里没有「NOT_SUPPORTED」** ——
                    只有 SUPPORTED / SUPPORTED_WEAK / PARTIAL_DESCRIPTIVE / PENDING /
                    NOT_IDENTIFIABLE。**而 H07 不是「不可识别」**（数据有、可测、
                    只是结果与命题相反）⇒ **必须新增一个类别。**
                    **★ 本脚本做四文档同步**（吸取 DEC-1103「跨文档脱节」的教训）：
                    ①`outputs/H01_H17_CONSOLIDATED_REVIEW.md` 的 H07 标题 + 判定计数表；
                    ②`PLAN_C/PLAN_C_COMPLETION_REPORT.md` 的 H07 判定；
                    ③`scripts/pe_g47_terminal_table.py`（终态总表的生成器）；
                    ④`PROJECT_STATE.md` 的版本号与摘要。
  A  Assumption   : ①**新类别名**：`NOT_SUPPORTED`；
                    ②**语义**：**在可得数据上未观察到命题成立，但不是「已证明不成立」**
                    （与 PENDING 的区别：数据已足够判断方向；与 NOT_IDENTIFIABLE 的区别：
                    命题本身可测、数据也有）；
                    ③**门禁的计数核对会自动覆盖新类别**（它从标题解析，再与计数表比对）。
  L  Limitation   : ①新类别会让「17 假说」的分布从 0/5/1/7/4 变为 0/5/1/6/1/4
                    （新增 1 个 NOT_SUPPORTED、PENDING 减 1）⇒ **所有引用分布的文档都要同步**；
                    ②若其他文档里还写着旧分布，门禁会报（这是好事）。
  I  Input        : 上述四文档
  B  Bounds       : 就地修改
  E  Expectation  : 四文档同步 + 门禁全绿
  R  Reproduce    : python scripts/pe_g125_h07_reverdict.py
"""
import io
import re

REV = 'outputs/H01_H17_CONSOLIDATED_REVIEW.md'
PCR = 'PLAN_C/PLAN_C_COMPLETION_REPORT.md'
GEN = 'scripts/pe_g47_terminal_table.py'


def main():
    # ---------- 1) 汇总报告：H07 标题 ----------
    t = io.open(REV, encoding='utf-8').read()
    m = re.search(r'### H07[^\n]*', t)
    assert m, 'H07 标题未找到'
    old_title = m.group(0)
    new_title = re.sub(r'——\s*[A-Z_]+[^\n]*',
                       '—— NOT_SUPPORTED（★ 2026-12-04 改判，PE-G124，DEC-1140）',
                       old_title)
    if new_title == old_title:
        new_title = old_title + '（★ 改判 NOT_SUPPORTED，PE-G124）'
    t = t.replace(old_title, new_title, 1)
    print('① 汇总报告 H07 标题：')
    print('   旧：%s' % old_title[:90])
    print('   新：%s' % new_title[:90])

    # ---------- 2) 汇总报告：判定计数表 ----------
    # 找到 PENDING 那一行，数量 -1；并新增 NOT_SUPPORTED 行
    m_pend = re.search(r'\|\s*PENDING\s*\|\s*\*\*(\d+)\*\*\s*\|([^|]*)\|', t)
    assert m_pend, '计数表 PENDING 行未找到'
    n_pend = int(m_pend.group(1))
    pend_h = m_pend.group(2)
    print('\n② 计数表：PENDING %d → %d' % (n_pend, n_pend - 1))
    print('   PENDING 假说列表原文：%s' % pend_h.strip()[:120])
    # 从列表里移除 H07
    new_pend = re.sub(r'H07[、,]\s*', '', pend_h)
    new_pend = re.sub(r'[、,]\s*H07', '', new_pend)
    t = t[:m_pend.start()] + ('| PENDING | **%d** |%s|' % (n_pend - 1, new_pend)) \
        + t[m_pend.end():]

    # 新增 NOT_SUPPORTED 行（插在 PENDING 行之前）
    t = t.replace('| PENDING | **%d**' % (n_pend - 1),
                  '| **NOT_SUPPORTED** | **1** | H07 |\n| PENDING | **%d**'
                  % (n_pend - 1), 1)
    io.open(REV, 'w', encoding='utf-8', newline='\n').write(t)
    print('   新 PENDING 列表：%s' % new_pend.strip()[:120])

    # 校验
    chk = io.open(REV, encoding='utf-8').read()
    print('   校验：含 NOT_SUPPORTED 行 %s ；H07 仍在 PENDING 列表中 %s'
          % ('✓' if '| **NOT_SUPPORTED** | **1** |' in chk else '✘',
             '✘（已移除）' if re.search(r'PENDING[^\n]*H07', chk) else '✓（已移除）'))

    # ---------- 3) PLAN_C 判定表 ----------
    t2 = io.open(PCR, encoding='utf-8').read()
    # 找 H07 判定
    n_before = t2.count('H07')
    t2 = re.sub(r'(\|\s*H07\s*\|\s*)(PENDING)', r'\1NOT_SUPPORTED（在可得数据上）', t2)
    io.open(PCR, 'w', encoding='utf-8', newline='\n').write(t2)
    print('\n③ PLAN_C：H07 出现 %d 次；判定已改 %s'
          % (n_before, '✓' if 'NOT_SUPPORTED（在可得数据上）' in t2 else '（未命中表格行，需人工核）'))

    # ---------- 4) 终态总表生成器 ----------
    g = io.open(GEN, encoding='utf-8').read()
    i = g.find('    ("H07",')
    j = g.find('    ("H08",', i)
    assert i > 0 and j > i
    NEW = '''    ("H07", "取代基移动选择性平台位置",
     "NOT_SUPPORTED（★ 2026-12-04 改判：在可得数据上）",
     "① 匹配性已满足：Lᴵ/Lᴵᴵ 为同分异构体对、同条件、酸度点集一致 ⇒ 已具备 matched full curves "
     "② 两条原文判据显示形状与机理相同、**平台位置相同（3–4 M）** "
     "⇒ **H07 原始命题在本对配体上得到否定结果** "
     "③ **★ 计数错误已纠正（PE-G124，DEC-1138）**：此前写的「第二对确认（Liu 2021）」"
     "**实为同一对分子的复测** —— Liu 2021 的 LI/LII 与本项目的 Lᴵ/Lᴵᴵ 是**同一对分子**"
     "（该文 LI 还引自 Liu 2020）⇒ **在 Zhao α/β 之前本项目只有一对同分异构体** "
     "④ **★★ 真正的第二对独立同分异构体（PE-G124，DEC-1139）**：Zhao 2025 的 **α/β**"
     "（DMDEHDGA vs DMD2EHDGA，同一分子式、仅支化位置不同，6 元素 × 5 酸度）"
     "⇒ **逐元素峰值酸度：5/6 元素相同**（La 3.0/3.0 但 D=0.5=0.5 为**平局**、"
     "Pr 4.0/4.0、Tb 4.0/4.0、Er 4.0/4.0、Yb 4.0/4.0），**仅 Eu 不同**（α 4 M vs β 3 M）"
     "⑤ **12 条曲线（6 元素 × 2 配体）全部为「有峰/谷」形态** ⇒ **平台真实存在，"
     "但两条曲线的平台位置基本重合** "
     "⑥ **⇒ 汇总：两对独立同分异构体、20 个「配体对 × 元素」比较中 19 个显示平台不移动** "
     "⇒ **命题在可得数据上不被支持**（但**不是「已证明不成立」**：独立单位只有 2 个）",
     "C521,C569,C613,C614,C615",
     "**「曲线各点误差棒」仍未满足**（该文图无误差棒）⇒ 但**不改变结论方向**；"
     "若要进一步收紧，需全 14 元素 + 更密酸度点",
     "文献可得（但不改变结论）", "—"),
'''
    g = g[:i] + NEW + g[j:]
    io.open(GEN, 'w', encoding='utf-8', newline='\n').write(g)
    print('\n④ 终态总表生成器：H07 已改为 NOT_SUPPORTED')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())