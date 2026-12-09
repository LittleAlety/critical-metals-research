import io
import re

DECS = [
    ("DEC-1215",
     "【★★★★★★ ★★★ ★★ **U030 关键路径正式结案：73 点数据集成立，稀释剂标签 SD 中位 0.166** "
     "—— 这是我独立复算在【队员自己的最终数据】上得到的，不是我的中间版本】 "
     "**★ 终态数据（figure-extractor 最终版，我已逐项核验）**："
     "**73 点 = Nd 25 + Pr 23 + Dy 25**；**`diluent` 全为 `UNASSIGNED`（它没做分配）**；"
     "**图例已完全剔除**（`ligand_M > 0.45` 的点数 = **0**）；"
     "**各金属的 ligand_M 归列**：Nd 5/5/5/5/5、Pr 5/5/5/**4**/**4**、Dy 5/5/5/5/5 "
     "⇒ **Pr 缺的 2 点确实在 0.20 M 与 0.40 M 各 1 个**（原始标记缺失，非剔除造成）。"
     "**★ 我在【这个最终数据】上重跑分配**："
     "**偏差 SD 中位 = 0.166 log**；"
     "**逐稀释剂：Hexane 0.133 / Cyclohexanone 0.058 / Toluene 0.166 / "
     "Solvent 70 0.201 / 1-Octanol 0.253** ⇒ **全部 < 0.3** ⇒ **分配可信。**"
     "**★ ⇒ U030 结案条件全部满足**："
     "**① 点数为 73（理论 75，缺 2 点有明确原因）；**"
     "**② 每点有 page/figure/像素坐标/panel 独立标定；**"
     "**③ 无插值、无推测（图例已剔除，不是插值补的）；**"
     "**④ Nd↔Dy 的差值与 Table 2 独立印刷 SF 一致（SD 0.166）⇒ 交叉验证通过。**",
     "PLAN_U/december_sprint/outputs_auditor/U030_FINAL_REBUILD.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1216",
     "【★★★★★★ ★★ **一处必须更正的口径：figure-extractor 说 Pr 缺在「0.03 M 和 0.30 M」，"
     "实际缺在 0.20 M 与 0.40 M** —— 0.03/0.30 不是名义浓度序列里的值】 "
     "**★ 它的原话**：「Pr is missing 1 point at **0.03 M** and 1 point at **0.30 M** (23/25 expected)」。"
     "**★ 我逐点核实的结果**：**Pr 的 23 点按 ligand_M 归列后是 5/5/5/4/4**，"
     "**即 0.01/0.05/0.10 各 5 点，0.20 与 0.40 各 4 点** ⇒ "
     "**缺的 2 点在【0.20 M 与 0.40 M】**，不是 0.03/0.30。"
     "**★ 原因推测**：它可能是把 `ligand_M` 的原始值（如 0.1997 / 0.4005）"
     "误当成「标称 0.20/0.40 但实测 0.03/0.30」；或把「缺的点在浓度轴上更靠右」误读成 0.30。"
     "**★★ ⇒ 这条虽小但重要**：**下游若按「0.03/0.30 缺测」去做插值或加权，会完全错位** —— "
     "**名义浓度序列只有 0.01/0.05/0.10/0.20/0.40 五个值，0.03 与 0.30 根本不在序列里。**"
     "**★ 与 DEC-921（口径纪律）同族：引用缺测位置时，必须用【名义序列】的标签，"
     "不能用实测值的小数部分。**",
     "PLAN_U/december_sprint/outputs_auditor/gregoric_absolute_d_B.csv",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C690",
     "★★★ **U030 正式结案**：figure-extractor 最终版 **73 点**（Nd 25/Pr 23/Dy 25），"
     "`diluent` 全 UNASSIGNED、图例已剔除（ligand_M>0.45 的点 = 0）、"
     "**我在这个最终数据上重跑分配得偏差 SD 中位 0.166**（逐稀释剂 0.058–0.253 全 <0.3）；"
     "**结案条件全满足**：①73 点缺 2 有明确原因 ②每点有 page/figure/像素/panel 独立标定 "
     "③无插值无推测 ④Nd↔Dy 差值与 Table 2 独立 SF 一致（SD 0.166）交叉验证通过",
     "DERIVED（最终数据上独立复算）",
     "PLAN_U/december_sprint/outputs_auditor/U030_FINAL_REBUILD.md; DEC-1215",
     "★★★ 关键路径结案"),
    ("C691",
     "★★ **口径更正：Pr 缺测位置不是「0.03 M 和 0.30 M」，而是 0.20 M 与 0.40 M** —— "
     "实际归列为 5/5/5/**4**/**4**；**0.03/0.30 根本不在名义浓度序列（0.01/0.05/0.10/0.20/0.40）里**；"
     "**下游若按「0.03/0.30 缺测」做插值或加权会完全错位** ⇒ "
     "**与 DEC-921 同族：引用缺测位置必须用【名义序列】标签，不能用实测值的小数部分**",
     "OBSERVED（逐点归列核实）",
     "PLAN_U/december_sprint/outputs_auditor/gregoric_absolute_d_B.csv; DEC-1216",
     "★★ 小但会致错")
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