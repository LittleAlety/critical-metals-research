#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1197.py — U035 审议：合规性好，但「零敏感」是代数退化（DEC-1197/1198）+ 台账
============================================================
CALIBER_CARD
  C  Context      : literature-scout 交付 U035（UT06 不确定性传播）。
                    合规性完全达标（不制造置信区间），但「稳健性」的论证有一个代数退化问题。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账
  R  Reproduce    : python scripts/_append_dec1197.py
"""
import re

DECS = [
    ("DEC-1197",
     "【★★★★★★ ★★★ ★★ **U035（UT06）审议：合规性完全达标，但「进料零敏感」是【代数退化】，"
     "不是稳健性证据** —— 且由此发现 UT06 在本案例上的**检验力比看起来弱得多**】 "
     "**★ 合规性（做对了，且是本项目最规范的一次）**："
     "**① 明确写「这些数字不是置信区间」**；"
     "**② 区分「5% 分位数 ≠ 95% 置信下限」，并说明「不包含模型不确定度」**；"
     "**③ 情景网格【不给概率权重】，「每个情景是『如果…则…』，不赋予任何概率」**；"
     "**④ 无依据参数（n_min/n_max/θ/L）只做情景，不做概率传播** "
     "⇒ **完全符合包内「不制造置信区间」红线。**"
     "**★★ 但「稳健性」有问题**：它报「进料不确定性对下界影响约 0.00%」、"
     "标准差仅 1.6e−5。**我独立复算发现：这个 0 是【代数恒等式】，不是经验结果** —— "
     "下界 `= n_min·log10[(L2 − n_max·M)/(L1 − n_min·M)]`，"
     "**当 `L2/L1 = n_max/n_min` 时**："
     "`(k·L1 − k·n_min·M)/(L1 − n_min·M) = k` ⇒ **下界 = n_min·log10(k)，与 M 完全无关**。"
     "**本案例恰好 L2/L1 = 0.4/0.2 = 2 且 n_max/n_min = 4/2 = 2 ⇒ 恰好退化** "
     "⇒ **下界恒等于 `2·log10(2) = 0.602060`（正是它所报的「0.6015」附近）。**"
     "**★ 验证**：M 总量从 4.02 mM 变到 80.48 mM（20 倍），(2,4) 列**逐位不变**；"
     "而 (2,3) 列从 0.6111 升到 1.2173（随 M 单调）⇒ **非退化**。"
     "**★ MC 对照**：**(2,4) 跨度 0.000e+00；(2,3) 跨度 4.08e−03；(3,4) 跨度 1.28e−02** "
     "⇒ **只有退化参数下才「零敏感」。**",
     "PLAN_U/december_sprint/outputs/U035/UT06_DEGENERACY.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1198",
     "【★★★★★★ ★★★ ★★ **由此得出一个更重要的推论：UT06 在本案例上的检验力【比看起来弱得多】** —— "
     "因为它实际上没有用到任何进料/浓度信息】 "
     "**★ 推论链**：既然在 (2,4) 退化下 **下界 = 2·log10(2)**、与 M 无关，"
     "那么「**Dy 违反下界**」这个结论"
     "**其实没有用到任何关于进料或金属浓度的信息** —— "
     "**它只依赖「L2/L1 = 2」这个实验设计比值。**"
     "**★ ⇒ 该检验的真实含义是**："
     "**「只要配体浓度翻倍、且 n_max = 2·n_min，则 log D 应至少增长 2·log10(2) = 0.602」** "
     "—— **这是一个关于【实验设计比值】的陈述，不是关于【金属负载】的陈述。**"
     "**★★ 而它之所以被称为「绝对 D 增长下界」，是因为推导中用到了金属库存约束；"
     "但在退化参数下，金属库存项恰好被【完全约掉】** ⇒ "
     "**这个「下界」在 (2,4) 下与金属负载无关 ⇒ 它与「Dy 萃取了 99.9%」这件事没有直接关系。**"
     "**★ ⇒ 要让它成为有检验力的约束，必须用【非退化】组合（如 (2,3) 或 (3,4)）**："
     "**(2,3) 下下界 = 0.6209 且随 M 上升；这次 M 才真正进入结果。**"
     "**★★ ⇒ 对 PLAN U 的建议**：**UT06 应表述为「在非退化参数组合下，下界依赖金属负载；"
     "在退化组合下（L2/L1 = n_max/n_min），下界退化为纯设计比值，失去对金属负载的检验力」。** "
     "**这是对 UT06 适用边界的一个实质性收紧**，"
     "**且它不影响「Dy 的平台异常」这一现象本身** —— 只是说明【不能用这个下界来论证它**。",
     "PLAN_U/december_sprint/outputs/U035/UT06_DEGENERACY.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C672",
     "★★★ **U035（UT06）合规性完全达标**（本项目最规范的一次）：明确写「不是置信区间」、"
     "区分「5% 分位数 ≠ 95% 置信下限」、**情景网格不给概率权重**（「每个情景是『如果…则…』」）、"
     "无依据参数只做情景 ⇒ 符合包内红线；"
     "**但「进料零敏感」是代数退化**：`L2/L1 = n_max/n_min = 2` 时 "
     "`(kL1−k·n_min·M)/(L1−n_min·M) = k` ⇒ **下界 = 2·log10(2) = 0.602060，与 M 无关**；"
     "验证：M 从 4.02 到 80.48 mM（20×），(2,4) 逐位不变、(2,3) 从 0.6111 升到 1.2173；"
     "MC 跨度 (2,4)=0、(2,3)=4.08e−3、(3,4)=1.28e−2",
     "DERIVED（代数推导 + 数值验证）",
     "PLAN_U/december_sprint/outputs/U035/UT06_DEGENERACY.md; DEC-1197",
     "★★★ 零敏感是恒等式，非经验"),
    ("C673",
     "★★★ **UT06 检验力的实质性收紧**：因 (2,4) 退化下 `下界 = 2·log10(2)` 与 M 无关，"
     "「Dy 违反下界」**其实没用任何进料/浓度信息**，只依赖「L2/L1=2」这个设计比值 ⇒ "
     "**该「下界」真实含义是关于【实验设计比值】的陈述，不是关于【金属负载】的陈述**；"
     "**要用非退化组合（(2,3)/(3,4)）才有对金属负载的检验力**；"
     "**不影响「Dy 平台异常」这一现象本身，只是说明不能用这个下界论证它**",
     "DERIVED（适用边界收紧）",
     "PLAN_U/december_sprint/outputs/U035/UT06_DEGENERACY.md; DEC-1198",
     "★★★ UT06 边界实质收紧")
]


def main():
    path = "DECISIONS.md"
    txt = open(path, encoding="utf-8").read()
    marker = "模板：日期 / 决策 / 候选方案 / 证据 / 反证 / 风险 / 谁批准 / 复查条件。"
    assert marker in txt
    add = ""
    for dec, body, src, status in DECS:
        add += "| %s | %s | `%s` | %s |\n\n" % (dec, body, src, status)
    txt = txt.replace(marker, add + marker)
    open(path, "w", encoding="utf-8", newline="\n").write(txt)

    p2 = "EVIDENCE_LEDGER.md"
    t2 = open(p2, encoding="utf-8").read()
    add2 = ""
    for r in ROWS:
        add2 += "| %s | %s | %s | %s | %s |\n" % r
    t2 = t2.rstrip("\n") + "\n" + add2
    open(p2, "w", encoding="utf-8", newline="\n").write(t2)

    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d+)", txt)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    cids = sorted(set(int(m) for m in re.findall(r"^\| C(\d{3})", t2, re.M)))
    cgaps = [n for n in range(cids[0], cids[-1] + 1) if n not in cids]
    print("DEC: %d 条 DEC-%03d..DEC-%03d 缺口 %s"
          % (len(ids), ids[0], ids[-1], gaps if gaps else "无"))
    print("台账: %d 条 C%03d..C%03d 缺口 %s"
          % (len(cids), cids[0], cids[-1], cgaps if cgaps else "无"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())