#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_review_h07h14.py — 同步汇总报告的 H07/H14，并加入「表述强度修订」
============================================================
CALIBER_CARD
  C  Context      : Liu2022 的两条原文判据（H07 平台实测、H14 无三相）需同步，
                    且「独立验证」的表述强度需下调。
  A  Assumption   : 锚点唯一。
  L  Limitation   : 纯文本替换。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md
  B  Bounds       : 就地修改
  E  Expectation  : H07/H14 同步
  R  Reproduce    : python scripts/_upd_review_h07h14.py
"""
import sys

PATH = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"

FIXES = [
    # H07
    ("""- **★ 平台位置存在且在 3–4 M**（Zhao 2025 的 D_Ln 先升后降）""",
     """- **★ 平台位置存在且在 3–4 M**（Zhao 2025 的 D_Ln 先升后降）"""),
    # H07 局限段追加
    ("""**局限**
- **条件效应（8×）可能淹没取代基效应** ⇒ 两个变量在现有数据上无法分离""",
     """**★ 本介质直接实测（2026-12-04 PE-G19，Liu 2022 印刷 p.792）**
- 「The variation trends of the distribution ratio of Ln(iii) with acidity in the range of
  **0.5 M to 6 M HNO₃** … **D_Ln increases and then slightly decreases**, and the
  **maximum value of D_Ln appears at about 3.0 M or 4.0 M HNO₃**」
- 机理解释：**盐析（NO₃⁻）+ H⁺ 竞争**
- **★ 与本项目「n 对酸度不敏感」（DEC-950）相容 ⇒ 平台的成因是自由配体浓度/竞争，
  而非配位数变化** ⇒ H07 的两个要素（平台存在、平台成因）现已齐备

**局限**
- **条件效应（8×）可能淹没取代基效应** ⇒ 两个变量在现有数据上无法分离"""),
    # H14 局限段追加
    ("""- **★ 仍缺**：镧系体系的三相数据；检测限（DL）仍完全缺失""",
     """- **★ 本体系被直接排除（2026-12-04 PE-G19，Liu 2022 印刷 p.792）**
  「**Third phase formation was not observed during all the extraction processes**」（0.5–6 M HNO₃）
  ⇒ **本项目的 9.47× 不可能是三相伪影**
  ⇒ **剩余缺口明确为**：「**改变辛醇含量时三相边界如何移动**」的实测
- **★ 仍缺**：镧系体系的三相数据；检测限（DL）仍完全缺失"""),
]

# 表述强度修订：追加到「五、数据基础与它的边界」
REVISE = """
### ★ 表述强度修订（2026-12-04 PE-G19）

**Liu 2022 的 Table 1 与 Liu 2020 是同一次实验的两种呈现**，不构成独立验证：

```
实验批次（3 M HNO₃ / 40-60 辛醇-煤油 / O:A=1:1 / [L]=0.024 M / [Ln]=3 mM）
  ├── Liu 2020 (J Radioanal Nucl Chem 295:1283) —— 呈现形式：**图 1/2**（曲线）
  │     ├── Lᴵ = DMDODGA 的全镧系 D
  │     └── 斜率分析（图 3，印有方程）→ 本项目 28 条印制方程
  └── Liu 2022 (RSC Adv 12:790) —— 呈现形式：**Table 1（印刷表格）**
        ├── Lᴵ 列 标 'Literature: 16' ⇒ 引用 Liu 2020
        └── Lᴵᴵ 列 标 'Previous study' ⇒ 同前作
```

**⇒ 三点后果：**
1. **Liu 2022 不是 LI 数据的独立验证源**（它的 LI 列就是 LI 数据的来源之一）
2. **Lᴵ 与 Lᴵᴵ 的 9.47× 对照，其两个数据点来自同一批次、同一张实验表**
   ⇒ 是「**一次实验中的两组配体对比**」，而非「两次独立实验的对比」
   ⇒ **数值本身不受影响**（仍是同条件直接对照），但「经独立实验交叉验证」的表述强度需下调
3. **独立批次结构**（精确化）：
   - DGA-镧系分支：**1 个独立批次**（LI 与 LII 两列同批次）
   - Kajan-镧系分支：**1 个独立批次**（Eu/Am × 23 稀释剂）
   ⇒ 全项目仍是 **2 个独立批次**，但分属两个不同配体家族与实验体系

**★ 注**：此项 **PC01 审计的 CL-001 已记录**（「Liu2022 的 LI 列 = Liu2020 转录 ⇒ 独立批次 = 2，不是 3」），
本条为**高精度复核与精化**（28 个值偏差 0.0000，并补上「Lᴵᴵ 列亦同源」这一此前未记的环节），
**不是新发现**。
"""


def main():
    txt = open(PATH, encoding="utf-8").read()
    n = 0
    for old, new in FIXES:
        if old in txt:
            if old != new:
                txt = txt.replace(old, new, 1)
                n += 1
        else:
            print("[跳过] %s" % old.split("\n")[0][:44])
    # 追加表述强度修订小节
    if "### ★ 表述强度修订" not in txt:
        anchor = "## 六、下一步：维度隔离表给出的路线图"
        if anchor in txt:
            txt = txt.replace(anchor, REVISE.strip() + "\n\n---\n\n" + anchor, 1)
            n += 1
        else:
            print("[跳过] 修订小节锚点")
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("已更新 %d 处" % n)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
