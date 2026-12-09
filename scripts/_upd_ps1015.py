#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps1015.py — 把 PE-G23/G24 的成果与撤销写入 PROJECT_STATE.md
============================================================
CALIBER_CARD
  C  Context      : Ellis 2020（H06 目标文献）与一次重要的自我纠错需写入状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps1015.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    ">   **★ 可复用判据：当图中有印刷表格给出同一位置的值时，应当用「刻度定位 + 表格值锚定」，",
]

NEW = """>   **★ 可复用判据：当图中有印刷表格给出同一位置的值时，应当用「刻度定位 + 表格值锚定」，
>   **㉞ ★★★ PE-G23：取得 H06 的目标文献 Ellis 2020 (Inorg. Chem.) —— 应变 vs 协调能的竞争（DEC-1017）**。
>   `10.1021/acs.inorgchem.6b02156`（ORNL + 阿贡 + 匹兹堡）：「"Straining" to Separate the
>   Rare Earths: How the Lanthanide Contraction Impacts Chelation by Diglycolamide Ligands」。
>   **★ 方法**：液-液萃取 + **溶液相 XAS** + **DFT**，跨镧系系列。
>   **★ 关键判据**：
>   **① Figure 5b：TMDGA 配体的应变能 ΔΔE_strain 对离子半径呈「二次依赖」**；
>   **② Figure 5a：预测的水相选择性 ΔΔG_aq(La/Ln) 对 1/r**（La 0 → Lu ~8.8 kcal/mol）；
>   **③ 机制原文**：「A steeper increase in ΔΔE_strain for smaller Ln(III) is consistent with
>   the predicted nonlinear increase in the Ln(III) binding affinity with decreasing the size
>   of the metal ion and **diminished ability of DGA to separate this group of Ln(III)**」；
>   **④ Table 2（NBO，L2）**：每个配体的总相互作用能 **La 148.4 → Eu 164.8 → Lu 183.4 kcal/mol**
>   （收缩的**结合增益 +35.0 kcal/mol**），而 **Ln 上电荷反而 +2.19 → +2.07**；
>   **⑤ 该文用 TODGA 与 TMDGA（不是本项目 LI）⇒ 数值不可直接比较，机理与形状可参照**。
>   **㉟ ★★ PE-G24：★ 自我纠错 —— 撤销 DEC-1008/1009 的错误前提（DEC-1015/1016）**。
>   **★ 错误**：DEC-1008/1009 称「配体 3/9/10 的取代基总数完全相同（2×Me+2×n-C8），
>   仅分配方式不同」，据此把 H15 的「效应可能非单调」升级为 SUPPORTED。
>   **★ 核查**（`scripts/pe_g24_composition_check.py`，把臂内逗号**展开**后统计多重集）：
>   **配体 3 = Me×1+Oct×1**（**二取代基 DGA**）、**9 = Me×2+Oct×2**、**10 = Me×1+Oct×2**
>   ⇒ **三者总组成互不相同，不存在「同一集合、不同分配」的配体对**。
>   **★ ⇒ 「分布不均衡实测强烈非单调（D_Nd 跨 2410×、先降后升）」已撤销**；
>   **H15 的升级已撤回**（非单调性改由**支化位置**系列 B 32→211→97 支持，
>   H15 整体仍 SUPPORTED_WEAK）。
>   **★ 由此确立的普适纪律（DEC-1016）**：判断两个分子是否构成 matched 对照，
>   **必须比较「总取代基组成多重集」（臂内逗号须展开），而不是比较「臂」** ——
>   这是 DEC-921（口径一致）在结构对照场景下的具体化。
>   **★ 直接后果：已取得文献中真正的「同总组成异构体对」为零**
>   ⇒ **H01 的「matched N substitution arrangements」在现有文献中不可得**
>   ⇒ **H15 的「分布不均衡」子主张缺 matched 对照**。"""

if __name__ == "__main__":
    txt = open(PATH, encoding="utf-8").read()
    hit = None
    for a in ANCHORS:
        if a in txt:
            hit = a
            break
    if hit is None:
        print("[失败] 锚点未找到", file=sys.stderr)
        sys.exit(1)
    txt = txt.replace(hit, NEW, 1)
    for old, new in (("已到 **DEC-1014**", "已到 **DEC-1017**"),
                     ("2026-12-04 09:10 更新", "2026-12-04 09:45 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
