#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec946.py — 记录 PLAN E v7 核验与 PE00 残差发现（DEC-946）
============================================================
CALIBER_CARD
  C  Context      : PLAN E v7 数据包核验完成；PE00 残差表揭示一个新的口径问题。
  A  Assumption   : 目标段落唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : DECISIONS.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功且编号连续
  R  Reproduce    : python scripts/_append_dec946.py
"""
import re

DEC = (
    "DEC-946",
    "【★★★★★ PLAN E v7 核验通过；PE00 残差揭示「图用自由浓度 vs 表用总浓度」的口径问题】 "
    "**核验结果（独立脚本 `scripts/pe_verify.py` / `pe_verify2.py` / `pe_residual_check.py`）**："
    "**① SHA256SUMS.txt 34/34 全部通过，0 不符 0 缺失**；"
    "**② 28 条方程与本项目 `printed_equations.csv` 逐值 100% 一致**（n 与 b 全同）；"
    "**③ PE00 的 28 项残差 28/28 可复现**；"
    "**④ 行数声明两处口径需澄清**：`kajan_slopes.csv` 声称 46 实为 **23 数据行**"
    "（23 稀释剂 × 2 金属 = 46 才是完整计数）；"
    "`kajan_thermodynamics.csv` 声称 184 实为 **46 数据行**（184 ≈ 46×4 每行 4 个热力学量）。"
    "**⑤ H01–H17 冻结表的判定分布与本项目完全一致**"
    "（SUPPORTED_WEAK 2 / PARTIAL_DESCRIPTIVE 1 / PENDING 8 / NOT_IDENTIFIABLE 6）。"
    "**★★ 最重要的新发现（PE00 残差）**：用 Liu2022 Table 1 的实测 D 与图内印制方程在 "
    "[L]=0.024 M 处的预测值对比，**28 条残差系统性偏正（18 正 / 3 负 / 7 近零，中位 +0.33）**，"
    "最大 +1.05（Lu/LI）。**且 LI 的残差沿镧系序单调上升**（9 升/4 降，La −0.555 → Lu +1.048）。"
    "**⇒ 这不是噪声，是有结构的系统偏差。**"
    "**最可能的解释：图（Fig3/Fig4）的 x 轴是 log[自由配体浓度]，"
    "而 Table 1/2 标注的 [L]=0.024 M 是**总**配体浓度** ⇒ 二者口径不同，不可直接对比。"
    "**反解的「自由/总」比例**（LI）从 La 的 1.87 **单调降到 Lu 的 0.455**——"
    "**重稀土络合更强、自由浓度更低 ⇒ 残差更大**，与假设相容。"
    "**★ 后果**：本项目此前所有「把 [L]=0.024 M 代入图内方程」的推导，"
    "都隐含「[L] 是自由浓度」的前提，**引用时必须标注该前提**。"
    "**★ 这正是 DEC-921「口径一致」规则的又一个实例**——同一批次数据以图与表两种形式发表时，"
    "**同一符号 [L] 未必是同一物理量**",
    "PLAN_D/analysis/D04_acid_scan/ (本项目) + PLAN E v7 PE00 残差表",
    "★★★★★ 已记录（2026-12-04）",
)


def main():
    path = "DECISIONS.md"
    txt = open(path, encoding="utf-8").read()
    dec, body, src, status = DEC
    entry = "| %s | %s | `%s` | %s |\n\n" % (dec, body, src, status)
    marker = "模板：日期 / 决策 / 候选方案 / 证据 / 反证 / 风险 / 谁批准 / 复查条件。"
    if marker not in txt:
        print("[失败] 找不到模板行")
        return 1
    txt = txt.replace(marker, entry + marker)
    open(path, "w", encoding="utf-8", newline="\n").write(txt)
    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d{3})", txt)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    print("DEC 总数:", len(ids), "范围: DEC-%03d - DEC-%03d" % (ids[0], ids[-1]),
          "缺口:", gaps if gaps else "无")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
