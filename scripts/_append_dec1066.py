#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1066.py — 记录 H02 的重新定位与记号冲突（DEC-1066~1068）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 核实 Zhao 2025 提供了 H02 所需的「纯支化位置对照」，
                    并登记 Lᴵ/Lᴵᴵ 的记号冲突。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 三条 DEC + 三条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1066.py
"""
import re

DECS = [
    ("DEC-1066",
     "【★★★★★★ ★★★ 重大修正：H02 所需的「纯支化位置对照」**存在** —— "
     "Zhao 2025（`10.1016/j.net.2025.103927`）的 DMDEHDGA / DMD2EHDGA "
     "是**同一分子式、仅支化位置不同**的配体对】 "
     "**★ 原文全名（逐字）**：「N,N′-dimethyl-N,N′-di(**1-ethylhexyl**) diglycolamide "
     "(DMDEHDGA, LI) and N,N′-dimethyl-N,N′-di(**2-ethylhexyl**) diglycolamide "
     "(DMD2EHDGA, LII)」。"
     "**★ 变量控制表**："
     "| 变量 | Zhao 对照 | 本项目 Lᴵ/Lᴵᴵ |"
     "|---|---|---|"
     "| 总组成（分子式）| **相同**（Me×2 + C8H17×2）| 相同（Me×2 + n-C8×2）|"
     "| 链长 | **相同**（C8）| 相同（C8）|"
     "| 支化次数 | **相同**（2）| 0 |"
     "| 甲基数 | 相同（2）| 相同（2）|"
     "| **放开的唯一变量** | **支化位置（α vs β）** | 两端取代基的分配方式 |"
     "**★ ⇒ 这是「同一臂类型、同一总链长、同一碳数、仅支化点不同」的配体家族 —— "
     "正是 DEC-1006 判为「目前不存在」的那一个 ⇒ 该判断须修正。**"
     "**★ 条件核对（DEC-921 逐项通过）**：40/60 辛醇-煤油、3 M HNO₃、"
     "3 mM 示踪浓度、3 M 硝酸预平衡、25 °C、三次平行 RSD<5% ⇒ "
     "**与本项目 Liu 2020/2022 的条件几乎完全一致 ⇒ D 序列口径可比。**"
     "**★ 记号冲突（必须登记）**：该文与本项目**都用「Lᴵ/Lᴵᴵ」** 指代配体，"
     "但**所指完全不同**（Zhao: Me×2 + C8H17(支化)×2；本项目: Me×2 + n-C8×2）"
     "⇒ **今后跨文献引用必须写全名或带来源标注**。"
     "**★ 缓解事实**：本项目的转录产物 `zhao2025_fig6_slopes.csv` 与 "
     "`zhao2025_key_quotes.csv` **已带 `ligand_full_name` 与 `branch_position` 列**，"
     "DECISIONS 中亦已写全名 ⇒ **实际误引风险低，但记号本身仍须消歧**。",
     "PLAN_E/g66_h02_reposition/H02_REPOSITION.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1067",
     "【★★★★★★ ★★ H02 的形态再次改变（NOT_IDENTIFIABLE → PENDING），"
     "且给出本项目迄今最强的一条跨体系机制对应】 "
     "**★ H02 原命题**：「支化越靠近酰胺氮，重稀土选择性抑制越强」"
     "（`new_data_required` = 「matched branching position and chain length」）。"
     "**★ 原判定（DEC-1006/1044）**：NOT_IDENTIFIABLE，理由「支化位置与臂身份结构性纠缠，"
     "所需配体家族不存在」⇒ **本轮修正为「该家族存在」**。"
     "**★ 新形态**：**外部存在干净对照，但只覆盖两个位置点 ⇒ "
     "不足以建立「越靠近越强」的单调关系**。"
     "**★ 具体可得的判据（原文）**："
     "**① 方向**：「the Lᴵ (branched chain in the **α-position**) outperforms ligand Lᴵᴵ "
     "(branched chain in the **β-position**) in extraction performance」；"
     "**② 机制**：「In Lᴵ, with an α-ethylhexyl alkyl chain, the **charge distribution "
     "between the two O_amide atoms is relatively uniform**. However, in Lᴵᴵ, with a "
     "β-ethylhexyl alkyl chain, it is **not uniform**」，且 α 位的 **O_amide 平均 ESP 更高**。"
     "**★ ★★ 关键结构发现**：**α 位支化的配体，其两端酰胺氧的电荷分布更均匀** "
     "⇒ **这直接与本项目 H01 的「两端取代基分布均衡」形成机制层对应**："
     "**「分布均衡」在 Zhao 的体系里具体表现为「两端酰胺氧的电荷分布均匀」，"
     "而 Zhao 的 α/β 对照恰恰就是「电荷分布均匀 vs 不均匀」的对照。**"
     "**★ ⇒ 这是本项目迄今最强的一条跨体系机制对应**："
     "本项目 Lᴵ/Lᴵᴵ（分配方式不同 ⇒ 电荷分布不同 ⇒ SF_Lu/La 差 **9.47×**）"
     "与 Zhao 2025 的 α/β 对照（支化位置不同 ⇒ 电荷分布不同 ⇒ 萃取性能不同）"
     "**在「电荷分布均匀性」这一个机制变量上完全对应。**"
     "**★ H02 的最终定位：PENDING** —— 剩余缺口 ①≥3 个位置点以建立单调性；"
     "②该对照的 14 镧系 D 序列（用于与本项目 SF 对接）；"
     "③本项目自身配体的位置对照（化学合成，超出本项目范围）。",
     "PLAN_E/g66_h02_reposition/H02_REPOSITION.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1068",
     "【★★★★★ 方法学：「同一文献内部记号与本项目记号冲突」的处置规范】 "
     "**★ 本轮实例**：Zhao 2025 用「LI/LII」指代自己的 α/β 支化配体，"
     "而本项目用「Lᴵ/Lᴵᴵ」指 Me×2+n-C8×2 的分配异构体 ⇒ **同一记号在两个体系里指不同分子**。"
     "**★ 处置规范（四条）**："
     "**① 记录但不静默改写** —— 保留原始转录（含全名列），"
     "**不修改历史 DEC 的正文**（DEC-961：历史记录不可被无声重写）；"
     "**② 强制全名** —— 凡引用外部配体，一律写全名 + 文献来源；"
     "**③ 建立别名映射** —— 本项目今后用 `Zhao2025-LI` / `Zhao2025-LII` 这类"
     "**带来源前缀的记号**，避免裸 Lᴵ/Lᴵᴵ；"
     "**④ 凡涉及「两文配体对」的比较，必须先过 DEC-1016 的总组成多重集判据**"
     "（本轮正是用该判据发现两对配体虽记号相同、**总组成却不同**）。"
     "**★ 与 DEC-978 的同族**：**名称相似不等于同一对象** —— "
     "DEC-978 处理的是「假说覆盖度」，本条处理的是「配体身份」，"
     "**两者共用「先验身份、再谈比较」的原则**。",
     "PLAN_E/g66_h02_reposition/H02_REPOSITION.md",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C545",
     "★ **H02 的纯支化位置对照存在**：Zhao 2025 的 DMDEHDGA（α-位）/ DMD2EHDGA（β-位）"
     "**同一分子式 Me×2+C8H17×2、仅支化位置不同**；条件与本项目几乎完全一致 "
     "（40/60 辛醇-煤油、3 M HNO₃、3 mM、25 °C、三次平行）⇒ D 序列口径可比",
     "OBSERVED（原文全名 + 总组成判据 + 条件核对）",
     "PLAN_E/g66_h02_reposition/H02_REPOSITION.md; DEC-1066",
     "★★ **修正 DEC-1006 的「所需配体家族不存在」判断**"),
    ("C546",
     "★ **H02 的机制层关键发现**：Zhao 2025 原文「α 位支化的配体，其**两端酰胺氧的电荷分布更均匀**；"
     "β 位的则不均匀」⇒ **与本项目 H01「两端取代基分布均衡」形成机制层对应** "
     "⇒ 本项目 Lᴵ/Lᴵᴵ（分配不同 ⇒ 电荷分布不同 ⇒ SF_Lu/La 差 9.47×）"
     "与 Zhao 的 α/β 对照在「电荷分布均匀性」上完全对应",
     "OBSERVED（印刷正文逐字）",
     "PLAN_E/g66_h02_reposition/H02_REPOSITION.md; DEC-1067",
     "★★ **本项目迄今最强的一条跨体系机制对应**"),
    ("C547",
     "★ 记号冲突的处置规范：记录但不静默改写 / 强制全名 / 用带来源前缀的别名（Zhao2025-LI） / "
     "比较前必过 DEC-1016 总组成多重集判据",
     "DERIVED（方法学）",
     "PLAN_E/g66_h02_reposition/H02_REPOSITION.md; DEC-1068",
     "★★ 与 DEC-978 同族：名称相似不等于同一对象"),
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

    p3 = "PLAN_C/PLAN_C_COMPLETION_REPORT.md"
    t3 = open(p3, encoding="utf-8").read()
    anchor = "#### 新增可引用事实（不改变判定，但可供后续引用）"
    new = """#### 判定更新（PE-G63~G66，2026-12-04，DEC-1066~1068）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H02 支化距离** | **NOT_IDENTIFIABLE → ★ PENDING（形态再次改变）** | **★ 重大修正：所需配体家族存在** —— **Zhao 2025 的 DMDEHDGA（α-位）/ DMD2EHDGA（β-位）是同一分子式 Me×2+C8H17×2、仅支化位置不同的纯位置对照**（原文全名逐字核实 + DEC-1016 总组成判据通过），且条件与本项目几乎完全一致（40/60 辛醇-煤油、3 M HNO₃、3 mM、25 °C、三次平行 RSD<5%）⇒ **修正 DEC-1006 的「该家族目前不存在」判断**。**★ 机制层关键发现（原文）**：「α 位支化的配体，其**两端酰胺氧的电荷分布更均匀**；β 位的则不均匀」⇒ **与本项目 H01「两端取代基分布均衡」形成机制层对应** ⇒ **本项目迄今最强的一条跨体系机制对应**。**★ 剩余缺口**：①≥3 个位置点以建立单调性；②该对照的 14 镧系 D 序列；③本项目自身配体的位置对照（需合成）|

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（H02 升级）")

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
