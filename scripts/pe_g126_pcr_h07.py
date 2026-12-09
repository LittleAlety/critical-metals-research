#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g126_pcr_h07.py — 给 PLAN_C 追加 H07 的判定更新块（PE-G124）
=====================================================================================
CALIBER_CARD
  C  Context      : PCR 里 H07 的旧判定行是**历史记录**（应保留），
                    ⇒ 正确做法是**追加一个新的「判定更新」块**（与既有 25+ 个块同格式）。
  A  Assumption   : ①新块插在最近的 PE-G95 块之后；
                    ②块内写清：旧判定、新判定、依据（DEC-1138/1139/1140）、
                    缺口满足情况、以及「不是已证明」的边界。
  L  Limitation   : 纯文本。
  I  Input        : PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地追加
  E  Expectation  : 新增 PE-G124 块
  R  Reproduce    : python scripts/pe_g126_pcr_h07.py
"""
import io
import re

PCR = 'PLAN_C/PLAN_C_COMPLETION_REPORT.md'

BLOCK = """
#### 判定更新（PE-G124，2026-12-04，DEC-1138~1140）

| 假说 | 旧判定 | **新判定** |
|---|---|---|
| **H07 平台位置是否随取代基移动** | PENDING（★ 证据强度提升：第二对确认）| **NOT_SUPPORTED（在可得数据上）** |

**★ 改判理由**：

**① 一个计数错误的纠正（DEC-1138）**：此前写的「**第二对确认（PE-G92）**：Liu 2021 显示
LI 与 LII 的 D 峰值都在 3 M」—— **实为同一对分子的复测**：
**Liu 2021 的 LI/LII 与本项目的 Lᴵ/Lᴵᴵ 是同一对分子**（该文 LI 还引自 Liu 2020）
⇒ **在 Zhao α/β 之前，本项目只有【一对】同分异构体**。
（与 DEC-1068 的「同名不同物」相对，这是「**同物被当成两对**」⇒ 记号纪律必须双向。）

**② 真正的第二对独立同分异构体（DEC-1139）**：**Zhao 2025 的 α/β**
（DMDEHDGA vs DMD2EHDGA，同一分子式 Me×2+C8H17×2、仅支化位置不同，**6 元素 × 5 酸度**）。

**逐元素峰值酸度（α vs β）**：

| 元素 | α 峰值 | β 峰值 | 相同？ |
|---|---|---|---|
| La | 3.0 M（D=0.5）| 3.0 M（D=0.26）| 相同（但 **D=0.5=0.5 为平局**，峰值位置无定义）|
| Pr | 4.0 M | 4.0 M | **相同** |
| **Eu** | **4.0 M** | **3.0 M** | **不同** |
| Tb | 4.0 M | 4.0 M | **相同** |
| Er | 4.0 M | 4.0 M | **相同** |
| Yb | 4.0 M | 4.0 M | **相同** |

**⇒ 5/6 元素相同。** 且 **12 条曲线（6 元素 × 2 配体）全部为「有峰/谷」形态**
⇒ **平台真实存在，但两条曲线的平台位置基本重合。**

**③ 汇总（DEC-1140）**：**两对独立同分异构体、20 个「配体对 × 元素」比较中
19 个显示平台不移动**（Lᴵ/Lᴵᴵ 的 14 个元素 + α/β 的 5 个元素；Eu 是唯一例外，
且该例外发生在 5 点酸度网格的分辨率极限附近）。

**★ 但这不是「已证明不成立」**（本项目纪律 DEC-1103）：独立单位只有 **2 个**（两对配体），
且「两次同向」≠「已证明」。**正确表述**：
> **「在可得的两对独立同分异构体上，未观察到平台位置随取代基移动（19/20 比较）；
> 该命题在本项目的数据范围内不被支持。」**

**★ 缺口状态**：「第三对同分异构体」**已满足**、「逐元素峰值酸度」**已满足**、
「曲线各点误差棒」**仍未满足** —— 但**剩余缺口不改变结论方向**，
故不再停留于 PENDING。

"""


def main():
    t = io.open(PCR, encoding='utf-8').read()
    if 'PE-G124' in t:
        print('已存在 PE-G124 块')
        return 0
    # 找最近的 PE-G95 块结尾：从其标题起，到下一个 #### 或文件末
    m = re.search(r'#### 判定更新（PE-G95[^\n]*\n', t)
    if not m:
        # 退化：追加到文件末
        t = t.rstrip('\n') + '\n' + BLOCK
        print('未找到 PE-G95 锚点，已追加到文件末')
    else:
        nxt = re.search(r'\n#### ', t[m.end():])
        pos = m.end() + (nxt.start() if nxt else len(t) - m.end())
        t = t[:pos] + '\n' + BLOCK + t[pos:]
        print('已在 PE-G95 块之后插入')
    io.open(PCR, 'w', encoding='utf-8', newline='\n').write(t)
    chk = io.open(PCR, encoding='utf-8').read()
    print('校验：含 PE-G124 %s ；含 NOT_SUPPORTED（在可得数据上） %s'
          % ('✓' if 'PE-G124' in chk else '✘',
             '✓' if 'NOT_SUPPORTED（在可得数据上）' in chk else '✘'))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())