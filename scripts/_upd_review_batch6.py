#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_review_batch6.py — 同步汇总报告的 H01/H07 条目（PE-G06）
============================================================
CALIBER_CARD
  C  Context      : Zhao 2025 提供了 H01 的首个机制层解释与 H07 的平台实测，
                    汇总报告需同步。
  A  Assumption   : 各条目锚点唯一。
  L  Limitation   : 纯文本替换。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条目同步
  R  Reproduce    : python scripts/_upd_review_batch6.py
"""
import sys

PATH = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"

FIXES = [
    # H01
    ("""**局限**
- 只有 **1 对配体**（LI/LII）⇒ 无法建立「取代基均衡度 ↔ 选择性」的曲线""",
     """**★ 首次获得机制层解释（2026-12-04 PE-G06，Zhao et al. 2025 NET，开放获取）**
- Zhao 2025（同 Liu2022 课题组，**条件与本项目基本一致**：40/60 辛醇/煤油、3 M HNO₃、O:A=1:1）
  比较了两个只差**支链位置**的不对称 DGA：
  **Lᴵ = DMDEHDGA（α-乙基己基）**、**Lᴵᴵ = DMD2EHDGA（β-乙基己基）**
- **配体浓度依赖斜率**：**Lᴵᴵ 的 6 个斜率高度整齐（1.76–2.04）**，
  而 **Lᴵ 的 La 斜率 2.31 明显偏离其余（1.94–2.11）**
  ⇒ **与本项目高度对应**：LI 的 n(La)=2.0339、n(Ce)=2.1590、n(Pr)=2.1132
  三个轻稀土各不相同，且 LI/LII 在 La–Pr 之间存在**选择性交叉点**
- **机制（原文 DFT/ESP/Mulliken）**：Lᴵ 两端 O_amide 电荷分布「相对均匀」，
  Lᴵᴵ「不均匀」；Lᴵ 的 O_amide 平均 ESP 更高
  ⇒ **支链位置 ⇒ 两端酰胺氧电荷分布 ⇒ 轻稀土配位几何 ⇒ 选择性**

**局限**
- 只有 **1 对配体**（LI/LII）⇒ 无法建立「取代基均衡度 ↔ 选择性」的曲线"""),
    # H07
    ("""**局限**
- **条件效应（8×）可能淹没取代基效应** ⇒ 两个变量在现有数据上无法分离""",
     """**★ 平台的直接实测（2026-12-04 PE-G06，Zhao 2025）**
- D_Ln 随 [HNO₃] **先升后降，最优萃取在 3–4 M**（Lᴵ 与 Lᴵᴵ 均是）
  ⇒ **平台确实存在**，且本项目主实验的 3 M 恰落在平台上
- 但该文**未给斜率随酸度的变化** ⇒ 「平台是否由配位数变化造成」仍未定
  （本项目已测得 n 对酸度不敏感 ⇒ 倾向于「不是」）

**局限**
- **条件效应（8×）可能淹没取代基效应** ⇒ 两个变量在现有数据上无法分离"""),
]


def main():
    txt = open(PATH, encoding="utf-8").read()
    n = 0
    for old, new in FIXES:
        if old in txt:
            txt = txt.replace(old, new, 1)
            n += 1
        else:
            print("[跳过] %s" % old.split("\n")[0][:44])
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("已更新 %d/%d" % (n, len(FIXES)))
    return 0 if n == len(FIXES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
