#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1044.py — 记录 NOT_IDENTIFIABLE 的重新定位与 H12/H17 的子命题（DEC-1044~1047）
============================================================
CALIBER_CARD
  C  Context      : PE-G45 审计了 5 个 NOT_IDENTIFIABLE 假说，PE-G46 现算核实了
                    H12/H17 的可判定子命题是否真有证据支撑。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 四条 DEC + 四条台账 + 判定表更新
  R  Reproduce    : python scripts/_append_dec1044.py
"""
import re

DECS = [
    ("DEC-1044",
     "【★★★★★★ ★ 5 个 NOT_IDENTIFIABLE 假说的重新定位审计完成："
     "其中 3 个可析出可判定子命题，只有 2 个是真不可识别】 "
     "**★ 审计方法**：对 H02、H09、H11、H12、H17 逐个判定其属于哪一类 —— "
     "**① 真不可识别**（所需数据不存在且需新实验）/ "
     "**② 数据已齐、结论为负**（可改为「已得否定结果」）/ "
     "**③ 提问方式需改写**（变量纠缠是提问内生的）/ "
     "**④ 已被统一结论吸收**。**★ 结论**："
     "**H02 ⇒ ④ + ③**（支化位置与臂身份在同分异构体空间中**结构性纠缠**，"
     "要隔离位置需「同一臂、同一总链长、同一碳数、仅支化点不同」的配体家族，"
     "**目前不存在**；且统一结论已直接覆盖 —— "
     "**这不是「缺数据」，而是「变量在可及化学空间中不可分离」**）；"
     "**H09 ⇒ ①**（SF≈1 处符号对噪声极敏感，**需重复测量**，纯数据研究不可达）；"
     "**H11 ⇒ ①**（**An 2024 SI 在出版商付费墙后**，scihub 亦未取得；"
     "且即便取得还需外球结构证据并与支化配对比较）；"
     "**H12 ⇒ ②（可析出子命题）**；**H17 ⇒ ③（可析出三个子命题）**。"
     "**★ ⇒ 只有 H09 与 H11 是真不可识别，且都明确指向「新实验」。**",
     "PLAN_E/g45_notid_audit/NOT_IDENTIFIABLE_REAUDIT.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1045",
     "【★★★★★★ ★★ H12 的可判定子命题被现算核实：「聚集与性能均非单调」在**同一体系内**成立】 "
     "**★ 关键证据（Swami 2018 IECR，Nd(III)，全部 L2 印刷结论段）："
     "**同一体系、同一条件**下的五个排序 —— "
     "**自聚集倾向**：THDGA < TODGA < TDDGA < TDdDGA；"
     "**载金属后聚集尺寸**：**TDdDGA < TDDGA < TODGA < THDGA（方向相反！）**；"
     "**载金属后分散性**：THDGA < TODGA < TDDGA < TDdDGA；"
     "**Nd(III) 装载量**：**TDdDGA < TDDGA < TODGA < THDGA**（短链装载更多）；"
     "**三相倾向**：**TDdDGA < TDDGA < TODGA < THDGA**（短链更易三相）。"
     "**★ ⇒ 结构要点**：**「自聚集倾向」与「载金属后聚集尺寸」方向相反**，"
     "而**「Nd 装载量」与「三相倾向」同向** ⇒ "
     "**聚集行为与性能的关系在同一体系内即是非单调的**。"
     "**★ ⇒ H12 的原命题「聚集程度与萃取性能非单调相关」需要"
     "**同条件的「聚集量 × 性能量」配对测量**（`new_data_required` 明写 "
     "「DLS/SAXS with same-condition extraction data」），"
     "而本项目的聚集数据来自**不同文献、不同条件** ⇒ **原命题维持 NOT_IDENTIFIABLE**；"
     "**但可析出并已成立的子命题是：「结构/条件 → 聚集量与性能量均非单调」"
     "（Swami 2018 的两方向相反的排序是直接证据）**。"
     "**★ 这与 H07 同型**：把可判定的子命题从不可判定的整体中析出。",
     "PLAN_E/g08_swami2018_pm/swami2018_qualitative_orders.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1046",
     "【★★★★★★ ★ H17 的三个子命题中，①与② 已由现算证据确立，③ 确认不可达】 "
     "**★ 子命题①「水相溶解度随链长/支化的单调性」—— 已成立（L2，Sasaki 2015）**："
     "TMDGA、TEDGA = **无限溶解** → TPDGA **57** → TBDGA **2.3** → TADGA **0.27** "
     "→ THDGA **0.110** → TODGA/TDDGA **0.042 mM**（**跨 4 个数量级，严格单调**）。"
     "**★ 子命题②「聚集随链长/支化」—— 已成立（L2，Swami 2018/2020）**："
     "自聚集倾向与载金属后聚集尺寸均随链长有明确排序（DEC-1045）。"
     "**★ 子命题③「溶解度、聚集与选择性的同条件配对关系」—— 确认不可达**："
     "Sasaki 2015 的溶解度序列与本项目的选择性数据**不在同一配体集上**"
     "（Sasaki: TMDGA…TODGA 共 12 个；本项目: LI/LII/Mowafy 系列）⇒ "
     "**无同条件配对 ⇒ 子命题③维持 NOT_IDENTIFIABLE**。"
     "**★ ⇒ H17 的原命题「配体溶解度与有机相聚集调节表观萃取选择性」"
     "把三个不同的量当成一个链条；**正确处理是把它拆成 ①②③，"
     "其中 ①② 已可判定（SUPPORTED_WEAK 级），③ 明确不可达**。",
     "PLAN_E/g04_sasaki2015/sasaki2015_water_solubility.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1047",
     "【★★★★★ 方法学：假说的「重新定位」是一种独立于「新证据」的工作类型】 "
     "**★ 观察**：H07 与本轮的 H12/H17 显示，**一个被判为 NOT_IDENTIFIABLE 的假说，"
     "其「不可识别」可能来自三种完全不同的原因**："
     "**① 数据不存在且需新实验**（H09、H11）；"
     "**② 数据已齐但原命题是一个混合命题**（H12、H17 —— 可析出可判定的子命题）；"
     "**③ 变量在可及化学空间中结构性纠缠**（H02 —— 不是数据问题）。"
     "**★ ⇒ 这三种原因在证据等级上完全等价地「不支持升级」，"
     "但它们的**下一步完全不同**：①需要实验预算；②只需改写命题；③需要承认命题不可分离。"
     "**★ ⇒ 因此本项目今后对每个 NOT_IDENTIFIABLE 假说，"
     "都应明确标注它属于哪一类**，而不只是标注「不可识别」。"
     "**★ 这是「可识别性优先」纪律（DEC-1007）的进一步细化**："
     "**不仅要说「不能识别」，还要说「为什么不能识别」。**",
     "PLAN_E/g45_notid_audit/NOT_IDENTIFIABLE_REAUDIT.md",
     "★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C523",
     "★ 5 个 NOT_IDENTIFIABLE 假说的重新定位：H02 ⇒ ④已被统一结论吸收+③提问需改写；"
     "H09 ⇒ ①真不可识别（需重复测量）；H11 ⇒ ①真不可识别（+证据不可得）；"
     "H12 ⇒ ②可析出子命题；H17 ⇒ ③可析出三个子命题",
     "DERIVED（可识别性审计）",
     "PLAN_E/g45_notid_audit/NOT_IDENTIFIABLE_REAUDIT.md; DEC-1044",
     "★★ **只有 H09、H11 是真不可识别，且都指向新实验**"),
    ("C524",
     "★ H12 子命题的同体系证据（Swami 2018 IECR, Nd, L2）："
     "自聚集倾向 THDGA<TODGA<TDDGA<TDdDGA；**载金属后聚集尺寸 TDdDGA<TDDGA<TODGA<THDGA（方向相反）**；"
     "Nd 装载量与三相倾向同向（短链更高）⇒ **同体系内聚集与性能的关系即是非单调的**",
     "OBSERVED（印刷结论段，L2）",
     "PLAN_E/g08_swami2018_pm/swami2018_qualitative_orders.csv; DEC-1045",
     "★★ 原命题因缺同条件配对仍 NOT_IDENTIFIABLE，但子命题成立"),
    ("C525",
     "★ H17 子命题①的证据（Sasaki 2015, L2）：水相溶解度 无限→57→2.3→0.27→0.110→0.042 mM"
     "（跨 4 个数量级，严格单调）；②由 Swami 2018/2020 的聚集排序支持；"
     "③确认不可达（溶解度序列与本项目选择性不在同一配体集）",
     "OBSERVED（印刷表格/正文，L2）",
     "PLAN_E/g04_sasaki2015/sasaki2015_water_solubility.csv; DEC-1046",
     "★★ H17 的①②可判定，③明确不可达"),
    ("C526",
     "★ 「不可识别」的三种成因（数据不存在 / 命题混合 / 变量结构性纠缠）"
     "在证据等级上等价，但下一步完全不同 ⇒ 今后每个 NOT_IDENTIFIABLE 假说"
     "都应标注属于哪一类（DEC-1007 的细化）",
     "DERIVED（方法学）",
     "PLAN_E/g45_notid_audit/NOT_IDENTIFIABLE_REAUDIT.md; DEC-1047",
     "★★ 「不仅要说不能识别，还要说为什么不能识别」"),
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
    new = """#### 判定更新（PE-G45/G46，2026-12-04，DEC-1044~1047）

| 假说 | 判定 | 依据更新 |
|---|---|---|
| **H12 聚集与性能非单调** | **NOT_IDENTIFIABLE（维持；★ 可析出已成立的子命题）** | **★ 同一体系内的直接证据（Swami 2018 IECR, Nd, L2）**：**自聚集倾向** THDGA<TODGA<TDDGA<TDdDGA 与 **载金属后聚集尺寸** TDdDGA<TDDGA<TODGA<THDGA **方向相反**；**Nd 装载量**与**三相倾向**同向 ⇒ **聚集行为与性能的关系在同一体系内即非单调**。**★ 但原命题需「同条件的聚集量 × 性能量」配对测量**（`new_data_required` 明写），而本项目聚集数据来自不同文献、不同条件 ⇒ **原命题维持不可判定**；**子命题「结构/条件 → 聚集量与性能量均非单调」已成立** |
| **H17 溶解度-聚集-选择性** | **NOT_IDENTIFIABLE（维持；★ 三个子命题中两个已成立）** | **① 水相溶解度随链长/支化严格单调**（Sasaki 2015：无限→57→2.3→0.27→0.110→0.042 mM，**跨 4 个数量级**）**已成立**；**② 聚集随链长/支化**（Swami 2018/2020）**已成立**；**③ 三者与选择性的同条件配对关系 —— 确认不可达**（Sasaki 的溶解度序列与本项目选择性**不在同一配体集上**）|
| **H02 支化距离** | **NOT_IDENTIFIABLE（维持；★ 重新归类）** | **④ 已被统一结论吸收 + ③ 提问方式需改写** —— 支化位置与「臂身份」在同分异构体空间中**结构性纠缠**（DEC-1006），要隔离位置需「同一臂/同一总链长/同一碳数/仅支化点不同」的配体家族，**目前不存在** ⇒ **不是「缺数据」，而是「变量在可及化学空间中不可分离」** |
| **H09 / H11** | **NOT_IDENTIFIABLE（维持；★ 确认为真不可识别）** | **二者都明确指向新实验**（H09：SF≈1 处的独立重复；H11：An 2024 SI 付费墙 + 外球结构证据）⇒ **纯数据研究不可达** |

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    if anchor in t3:
        t3 = t3.replace(anchor, new, 1)
        open(p3, "w", encoding="utf-8", newline="\n").write(t3)
        print("判定表已更新（NOT_IDENTIFIABLE 重新定位）")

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
