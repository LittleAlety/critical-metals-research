#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1115.py — 记录 Kajan 2021 的「只变稀释剂」隔离（DEC-1115~1117）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 第二个单变量隔离案例（维度 = 稀释剂），且比酸根案例更强 ——
                    它连「化学计量 n」及其「金属依赖性」都改变了。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账
  R  Reproduce    : python scripts/_append_dec1115.py
"""
import re

DECS = [
    ("DEC-1115",
     "【★★★★★★ ★★★ ★★ 第二个「只变一个维度」的隔离案例（维度 = 稀释剂）："
     "Kajan 2021 —— **同一 TODGA / 同一 4 M HNO₃ / 同一 298 K，只变稀释剂，"
     "n 从 2.43 变到 3.70（1.52×）**】 "
     "**★ 文献**：I. Kajan, M. Florianová, C. Ekberg, A. V. Matyskin, *RSC Adv.* **2021, "
     "11(58), 36707–36718**，`10.1039/D1RA07534A`（**开放获取**，Europe PMC PMC9043636）。"
     "**★ 条件（表 1 逐字）**：**TODGA**；**4 mol L⁻¹ HNO₃**；温度 **288/298/308 K**；"
     "稀释剂家族 **Alkanes（C6–C10）、Primary alcohols（C5–C10）、"
     "Secondary alcohols（C5–C10）、Secondary ketones（C5–C10）** "
     "⇒ **配体、酸、温度全部固定，只变稀释剂**。"
     "**★ 斜率 n（298 K，4 M HNO₃）逐稀释剂**："
     "**烷烃**：Hexane 3.40±0.05、Heptane 3.7±0.1、Octane 3.7±0.1、Nonane 3.5±0.1、"
     "Decane 3.3±0.1（Eu；Am 同值，Nonane 为 3.4）；"
     "**仲醇**：2-Pentanol 2.82/2.46、2-Hexanol 2.81/2.43、2-Heptanol 2.80/2.44、"
     "2-Octanol 2.80/2.44、2-Nonanol 2.83/2.46、2-Decanol 2.82/2.53（Eu/Am）"
     "⇒ **n 跨度 2.43（2-Hexanol, Am）→ 3.70（Heptane, Eu）= 1.52×**。"
     "**★ ⇒ 这是比「酸根隔离」更强的单变量案例**：它不仅改变选择性的**大小**，"
     "还改变**化学计量**本身。",
     "PLAN_E/g108_kajan_diluent/KAJAN_N_DILUENT.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1116",
     "【★★★★★★ ★★★ ★★ 「n 是否依赖金属」本身依赖稀释剂 —— 一个「稀释剂 × 金属」的二阶交互】 "
     "**★ 数据（n(Eu) − n(Am)，逐稀释剂）**："
     "**烷烃**：Hexane +0.00、Heptane +0.00、Octane +0.00、Nonane +0.10、Decane +0.00 "
     "（**平均 +0.02，范围 +0.00…+0.10，均在不确定度内**）；"
     "**仲醇**：2-Pentanol +0.36、2-Hexanol +0.38、2-Heptanol +0.36、2-Octanol +0.36、"
     "2-Nonanol +0.37、2-Decanol +0.29 "
     "（**平均 +0.35，范围 +0.29…+0.38，全部远超不确定度 ±0.02–0.04**）。"
     "**★ ⇒ 结论**：**烷烃中 Eu 与 Am 的 n 几乎相同；仲醇中 Eu 与 Am 的 n 明显不同。** "
     "**⇒ 「n 是否依赖金属」本身依赖稀释剂** ⇒ "
     "**存在一个「稀释剂 × 金属」的二阶交互项** —— "
     "**不是「n 有固定值」，也不是「n 只随稀释剂平移」，"
     "而是「n 的金属依赖性在部分稀释剂中出现、在另一些中消失」。**"
     "**★ 这是本项目迄今观察到的最高阶交互**（此前的交互都是「两维同时变则排序变」，"
     "而这里是一个**参数之间的关系本身**随第三维改变）。"
     "**★ 方法学意义**：**检测这种二阶交互需要「在同一稀释剂内比较两种金属」+"
     "「跨多个稀释剂重复」** —— 单一稀释剂或单一金属的设计**都无法发现它**。",
     "PLAN_E/g108_kajan_diluent/KAJAN_N_DILUENT.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1117",
     "【★★★★★★ ★★ 对 H08 的直接影响：**「n 是代表配位数的结构性常数」这一假设被直接否证** —— "
     "且该否证**不依赖「是否聚集」**】 "
     "**★ 本项目此前的立场（DEC-969/973）**：引用「n = 配位数」时**必须附带"
     "「该解释依赖萃取剂不聚集」这一声明**；"
     "**即本项目只质疑了「n → 配位数」这一步，默认「n 本身是一个结构常数」。**"
     "**★ Kajan 2021 直接否证了后半步**：**同一配体、同一酸、同一温度，"
     "仅改变稀释剂，n 就从 2.43 变到 3.70（1.52×）**；"
     "**且 n 的金属依赖性也随稀释剂出现/消失（DEC-1116）** "
     "⇒ **不论是否聚集，「n」都不是一个可以代表配位数的结构性常数** —— "
     "**它本身是介质依赖的量。**"
     "**★ ⇒ H08 的表述必须更新为**："
     "**「n（表观斜率）既不是配位数（依赖不聚集前提），也不是结构常数"
     "（依赖稀释剂，1.52× 变化，且其金属依赖性随稀释剂出现/消失）⇒ "
     "n 只能作为「在该介质下的表观化学计量」使用，不可跨介质迁移。」**"
     "**★ 附带的正面意义**：这一否证**削弱了「n 与选择性有定量映射」的可行性** "
     "（本项目此前记录「n 与选择性只解释 31%」，现再加一条更根本的理由）"
     "—— **但这不削弱 H08 本身**：H08 的核心（1:2/1:3 物种竞争）**依赖的是"
     "「不同条件下物种分布会变」**，而 Kajan 的数据**支持**这一点（n 从 2.43 到 3.7 正是物种分布改变的标志）。",
     "PLAN_E/g108_kajan_diluent/KAJAN_N_DILUENT.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C590",
     "★★★ **第二个单变量隔离案例（维度 = 稀释剂）**：Kajan 2021（*RSC Adv.* 11(58), "
     "36707–36718，开放获取）—— 同一 TODGA / 同一 4 M HNO₃ / 同一 298 K，只变稀释剂："
     "**n 从 2.43（2-Hexanol, Am）到 3.70（Heptane, Eu）= 1.52×**；"
     "烷烃内 n 随链长非单调（Eu C6 3.40 → C7 3.70 → C8 3.70 → C9 3.50 → C10 3.30）",
     "OBSERVED（XML 表格逐格提取，含不确定度）",
     "PLAN_E/g108_kajan_diluent/KAJAN_N_DILUENT.md; DEC-1115",
     "★★ 比「酸根隔离」更强：不仅改变选择性大小，还改变化学计量本身"),
    ("C591",
     "★★★ **「稀释剂 × 金属」二阶交互**：n(Eu)−n(Am) 在**烷烃平均 +0.02（范围 0…0.10，均在不确定度内）**，"
     "而在**仲醇平均 +0.35（范围 0.29…0.38，全部远超不确定度）** ⇒ "
     "**「n 是否依赖金属」本身依赖稀释剂** ⇒ "
     "**本项目迄今观察到的最高阶交互**（一个参数的关系随第三维改变）",
     "DERIVED（逐稀释剂差值 + 不确定度判据）",
     "PLAN_E/g108_kajan_diluent/KAJAN_N_DILUENT.md; DEC-1116",
     "★★ 检测它需要「同稀释剂内两种金属」+「跨多稀释剂重复」，单一设计无法发现"),
    ("C592",
     "★★ **H08 的假设被直接否证**：「n 是代表配位数的结构性常数」不成立 —— "
     "**不论是否聚集，n 本身随介质改变（1.52×）**；"
     "⇒ 更新表述：**「n 只是该介质下的表观化学计量，不可跨介质迁移」**；"
     "**但 H08 本身不受损**（其核心是「物种分布随条件改变」，而 Kajan 的 n 变化正是该点的标志）",
     "DERIVED（判定更新）",
     "PLAN_E/g108_kajan_diluent/KAJAN_N_DILUENT.md; DEC-1117",
     "★★ 削弱「n 与选择性定量映射」的可行性；★ 不削弱 H08 的核心命题"),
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
    for cid, claim, kind, src, note in ROWS:
        add2 += "| %s | %s | %s | %s | %s |\n" % (cid, claim, kind, src, note)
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