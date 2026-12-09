#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""_append_dec1210.py — U030 首次真正做通（DEC-1210~1212）"""
import re

DECS = [
    ("DEC-1210",
     "【★★★★★★ ★★★ ★★ **U030 终于做通：剔除图例 + 权威标定后，分配一致性 SD 从 0.402 降到 0.166** "
     "—— 这是 U030 关键路径的第一次真实突破】 "
     "**★ 三步修正链**："
     "**① figure-extractor 已按 DEC-1207 的权威标定重算**（三 panel 各自的 x/y 拟合式）；"
     "**② 但它【仍未剔除图例】**：88 行里每金属 6 列，第 6 列的 `ligand_M` 是 "
     "**Nd 1.021–1.046 / Pr 0.987–0.995 / Dy 0.814–0.841 M**，"
     "**全部超出名义上限 0.40 M（超出 2.0–2.6 倍）** ⇒ **明显是图例标记**；"
     "**③ 我按 `ligand_M > 0.45` 剔除 15 点 ⇒ 保留 73 点**"
     "（Nd 25 / Pr 23 / Dy 25；Pr 少 2 点因两列各缺 1）。"
     "**★★ 结果对比**："
     "**DEC-1205（单标定 + 含图例）**：偏差 SD 中位 **0.402** ⇒ 边缘；"
     "**本轮（权威标定 + 剔图例）**：偏差 SD 中位 **0.166** ⇒ **可信（< 0.3）**；"
     "**逐稀释剂 SD：Hexane 0.133 / Cyclohexanone 0.058 / Toluene 0.166 / "
     "Solvent 70 0.201 / 1-Octanol 0.253** ⇒ **全部 < 0.3**。"
     "**★ ⇒ 结论：稀释剂标签分配【可信】**，U030 的 5 稀释剂 × 5 浓度 × 3 金属数据"
     "**第一次在正确标定下成立**。"
     "**★★ 这也确认了 DEC-1209 的判断：* 之前的 0.402 漂移确实是【用错标定 + 混入图例】的伪影。**",
     "PLAN_U/december_sprint/outputs_auditor/U030_FINAL_REBUILD.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1211",
     "【★★★★★★ ★★ **U030 的可用结论与仍存的不确定性**】 "
     "**★ 可用的数据**：**73 点**（Nd 25 / Pr 23 / Dy 25），"
     "每个稀释剂在 5 个浓度上都有 Nd 与 Dy 的绝对 logD，"
     "**且 Nd↔Dy 的差值与 Table 2 独立印刷 SF 一致（SD 中位 0.166）** ⇒ "
     "**这批绝对 D 可用于：① U032 的 M1 拟合；② UT03 的逐稀释剂峰值判定；"
     "③ UT06 的逐稀释剂下界检验。**"
     "**★ 仍存的不确定性（必须随数据一起引用）**："
     "**① 稀释剂标签是【推断】不是【原文标注】** —— 靠 SF 排序匹配，"
     "虽一致性好（SD 0.166）但**不是直接证据**；"
     "**② Pr 只有 23 点**（0.20 与 0.40 M 各缺 1）；"
     "**③ Nd 面板 y 轴步长 1.0（Pr/Dy 步长 0.5）⇒ Nd 的 logD 分辨率较粗，约 ±0.25**；"
     "**④ 图例剔除用的是「浓度 > 0.45 M」这一机械判据** —— "
     "若图例标记恰好落在合法 x 区间内会漏检（本轮未发现）。"
     "**★★ ⇒ 对下游使用的硬约束**：**任何用到「哪个稀释剂」的分析，"
     "必须声明「标签为 SF 推断，非原文标注」。**",
     "PLAN_U/december_sprint/outputs_auditor/gregoric_absolute_d_FINAL.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1212",
     "【★★★★★★ ★★ **方法学：这次突破靠的是「把不可判定变成可判定」的一步，而不是更多数据**】 "
     "**★ 回顾 U030 卡住的四轮**："
     "**第 1 轮**：数据伪造（D 填成自变量）⇒ 靠「列恒等检测」发现；"
     "**第 2 轮**：35 点版诚实但字段缺失 ⇒ 靠「核对字段」发现；"
     "**第 3 轮**：75 点版但 ligand_M 全填 0.1 + b=+0.71 偏置 ⇒ 靠「斜率诊断」发现；"
     "**第 4 轮**：88 点版三 panel 标定不同 + 第 6 列不明 ⇒ 靠「读 PDF 文本层」解决；"
     "**第 5 轮（本轮）**：剔除图例后 SD 降到 0.166 ⇒ **真正做通**。"
     "**★★ 关键观察：突破发生在【第 4 轮读 PDF 文本层】那一刻，而不是在数据变多的时候。** "
     "**35 → 75 → 88 点，点数增加没有解决问题；"
     "而「从文本层读出真实刻度 + 认出图例标记」这一个动作，让 SD 从 0.402 降到 0.166。**"
     "**★ ⇒ 纪律（第十三条）：当一项任务反复失败时，优先怀疑【判据本身】（标定、分列、"
     "哪些点算数据），而不是增加样本量或换方法。** "
     "**本项目此前也出现过同型：DEC-1156（先怀疑测试而非被测对象）、DEC-1181（先读对方源码）。**"
     "**★ 且这次是【我用自己先前犯的错（DEC-1205 单一标定）作为线索】找到的 —— "
     "因为我知道那个 0.402 漂移一定是某个系统性因素，拿着它去找，就找到了图例和标定。**",
     "PLAN_U/december_sprint/outputs_auditor/U030_FINAL_REBUILD.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C685",
     "★★★ **U030 首次真正做通**：figure-extractor 已按权威标定重算但**仍未剔除图例**"
     "（88 行每金属 6 列，第 6 列 ligand_M = Nd 1.02–1.05 / Pr 0.99 / Dy 0.81–0.84 M，超上限 2–2.6 倍）；"
     "**我按 ligand_M>0.45 剔除 15 点 ⇒ 保留 73 点**（Nd 25/Pr 23/Dy 25）；"
     "**偏差 SD 中位：DEC-1205 的 0.402 → 本轮 0.166** ⇒ **分配可信（<0.3）**；"
     "逐稀释剂 SD：Hexane 0.133/Cyclohexanone 0.058/Toluene 0.166/Solvent70 0.201/1-Octanol 0.253 全 <0.3",
     "DERIVED（重建 + 一致性检验）",
     "PLAN_U/december_sprint/outputs_auditor/U030_FINAL_REBUILD.md; DEC-1210",
     "★★★ 关键路径突破"),
    ("C686",
     "★★ **U030 可用数据与不确定性**：**73 点可用**（Nd 25/Pr 23/Dy 25），"
     "Nd↔Dy 差值与 Table 2 独立 SF 一致（SD 中位 0.166）⇒ "
     "**可用于 U032 拟合、UT03 峰值判定、UT06 逐稀释剂检验**；"
     "**但不确定性：①稀释剂标签是【SF 排序推断】非原文标注（真实性好但非直接证据）"
     "②Pr 仅 23 点 ③Nd 面板 y 步长 1.0（±0.25 分辨率）④图例剔除用浓度>0.45 机械判据** ⇒ "
     "**下游必须声明「标签为 SF 推断」**",
     "DERIVED（交付说明）",
     "PLAN_U/december_sprint/outputs_auditor/gregoric_absolute_d_FINAL.csv; DEC-1211",
     "★★ 数据可用但标签是推断"),
    ("C687",
     "★★★ **方法学：突破靠「把不可判定变成可判定」，不是更多数据** —— U030 五轮："
     "①伪造→列恒等检测 ②35点诚实但字段缺失 ③75点 ligand_M 全0.1+b=+0.71偏置 ④88点三panel标定不同+第6列不明"
     "→**读 PDF 文本层解决** ⑤剔图例后 SD 0.166；"
     "**关键：35→75→88 点增加没解决问题，而「读文本层真实刻度+认出图例」一个动作让 SD 从 0.402 降到 0.166** ⇒ "
     "**纪律第十三条：任务反复失败时优先怀疑【判据本身】（标定/分列/哪些点算数据），而非增加样本或换方法**"
     "（同型：DEC-1156 先怀疑测试、DEC-1181 先读源码）",
     "DERIVED（纪律建立）",
     "PLAN_U/december_sprint/outputs_auditor/U030_FINAL_REBUILD.md; DEC-1212",
     "★★★ 纪律第十三条")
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