import io
import re

DECS = [
    ("DEC-1234",
     "【★★★★★★ ★★★ ★★ **自查通过：放开「共享 D_max」约束后，P2 仍然最优，而且更强** "
     "—— 我上轮担心的问题不存在，但发现密度换来了新信息】 "
     "**★ 我上轮的担心**：DEC-1230 让 P2 用【1 个共享 D_max】（6 参数），"
     "而 P0 每稀释剂有自己 logK（5 参数）⇒ "
     "**「共享 D_max」这个约束可能让 P2 少 4 个参数而占了 AICc 的便宜。**"
     "**★★ 本轮检验（放开约束）**："
     "**P2-free（逐稀释剂 D_max，10 参数）：AICc = −56.9（Δ 0.1）**；"
     "**P2（共享 D_max，6 参数）：AICc = −57.0（最优）** "
     "⇒ **两者相差仅 0.1 ⇒ 共享约束【没有】给 P2 带来实质优势。**"
     "**★ 更强的证据**：**P0-free（最自由对照：逐稀释剂 K 与 n，10 参数）AICc = −32.5，"
     "比 P2-free 差 24.6** ⇒ "
     "**在同一参数个数（10 vs 10）下，有平台模型仍显著优于无平台模型。**"
     "**★★ ⇒ 「存在真实平台」的结论【不依赖】我加的共享约束，是稳健的。**"
     "**★ 且 P2-free 的 RMSE = 0.1567，是全部模型里最低的**（P2 共享版 0.2290）"
     "⇒ **逐稀释剂 D_max 确实带来更好的拟合，只是被参数惩罚抵消。**",
     "PLAN_U/december_sprint/outputs_auditor/p2_free_dmax_test.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1235",
     "【★★★★★★ ★★★ **但放开约束后一个证据【变弱】了：logK 排序不再完全符合原文效率顺序** —— "
     "必须如实修正 DEC-1232 的证据二】 "
     "**★ DEC-1232 曾把「logK 排序与原文效率顺序完全一致（5/5）」作为独立证据，"
     "但那是在【共享 D_max】版本下得到的。**"
     "**★★ 本轮 P2-free（逐稀释剂 D_max）的 logK 排序是**："
     "**Hexane 0.896 > Cyclohexanone 0.860 > Solvent 70 0.842 > 1-Octanol 0.840 > Toluene 0.576** "
     "⇒ **1-Octanol 排到了 Toluene 前面，与原文效率顺序不符（原文是 toluene > 1-octanol）。**"
     "**⇒ 所以「logK 顺序完全复现」这个证据【只在共享 D_max 下成立】，不能作为独立确证。**"
     "**★ 而且放开后的 D_max 跨 12 倍（Hexane 582 → 1-Octanol 48.7，均值 335，SD 173）** "
     "⇒ **「所有稀释剂天花板相同」这个物理假设【不被支持】** —— "
     "**1-Octanol 的 D_max 只有 48.7，而 Hexane 是 582。**"
     "**★★ ⇒ 修正后的表述**："
     "**「有真实平台」的结论稳健（DEC-1234），但【平台高度因稀释剂而异】；"
     "「共享 D_max」是一个简化，它恰好让 logK 排序与文献一致，但那可能是【约束的副产物】而非独立证据。**",
     "PLAN_U/december_sprint/outputs_auditor/p2_free_dmax_test.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1236",
     "【★★★★★★ ★★ **一条新的方法学纪律：模型约束的「自由度红利」必须被显式检验**】 "
     "**★ 本轮的过程**："
     "**① 我在 DEC-1230 里给 P2 加了「5 个稀释剂共享 1 个 D_max」的约束；**"
     "**② 那个约束让 P2 少 4 个参数，AICc 对它系统性偏爱；**"
     "**③ 我在 DEC-1234 才发现要检验这一点（本轮）；**"
     "**④ 检验结果：约束【没有】造成优势（Δ 仅 0.1），但【削弱了】另一条证据（logK 排序）。**"
     "**★★ ⇒ 纪律第十七条**：**任何时候给模型加一个「物理上合理」的共享约束，"
     "必须同时报告【放开该约束】的版本** —— "
     "**因为共享约束有两重效应：①减少参数（AICc 红利）；②改变其他参数的最优值（可能制造伪一致）。**"
     "**★ 本轮两重效应都出现了**：红利很小（0.1），但伪一致很明显"
     "（logK 排序从 5/5 一致变成 4/5）。"
     "**★★ ⇒ 推论**：**「模型自己恢复出了文献顺序」这类证据，只有在【约束最少】的版本里才可信。** "
     "**这也是 DEC-1219（纪律第十四条）的延伸：不仅两个来源要独立，"
     "「模型拟合出的参数」与「用作输入的标签」之间的独立性，也依赖于模型约束的多寡。**",
     "PLAN_U/december_sprint/outputs_auditor/p2_free_dmax_test.csv",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C709",
     "★★★ **自查通过：放开共享 D_max 后 P2 仍最优** —— P2-free（逐 Dmax，10 参数）AICc=−56.9（Δ0.1、RMSE 0.1567 最低）、"
     "P2 共享版 −57.0（最优）、**P0-free（最自由，逐 K 与 n，10 参数）−32.5（差 24.6）** ⇒ "
     "**①共享约束没带来实质优势（Δ 仅 0.1）②同一参数个数下（10 vs 10）有平台仍显著优于无平台** ⇒ "
     "**「存在真实平台」的结论不依赖共享约束，稳健**",
     "DERIVED（约束放开检验）",
     "PLAN_U/december_sprint/outputs_auditor/p2_free_dmax_test.csv; DEC-1234",
     "★★★ 自查通过"),
    ("C710",
     "★★★ **但放开后一条证据变弱（修正 DEC-1232 证据二）**：P2-free 的 logK 排序为 "
     "**Hexane 0.896 > Cyclohexanone 0.860 > Solvent 70 0.842 > 1-Octanol 0.840 > Toluene 0.576** ⇒ "
     "**1-Octanol 排到 Toluene 前，与原文效率顺序（toluene > 1-octanol）不符** ⇒ "
     "**「logK 完全复现文献顺序」只在共享 D_max 下成立，不能作独立确证**；"
     "**且 D_max 跨 12 倍（Hexane 582 → 1-Octanol 48.7，均值 335 SD 173）⇒ 「所有稀释剂天花板相同」的物理假设不被支持** ⇒ "
     "**修正表述：「有平台」稳健，但「平台高度因稀释剂而异」**",
     "DERIVED（证据修正）",
     "PLAN_U/december_sprint/outputs_auditor/p2_free_dmax_test.csv; DEC-1235",
     "★★★ 证据须降级"),
    ("C711",
     "★★★ **纪律第十七条：模型约束的「自由度红利」必须显式检验** —— "
     "本轮过程：①DEC-1230 给 P2 加「5 稀释剂共享 1 个 D_max」②该约束让 P2 少 4 参数、AICc 偏爱 "
     "③DEC-1234 才检验 ④结果：红利很小（Δ 0.1）但**伪一致很明显**（logK 排序从 5/5 变 4/5）；"
     "**⇒ 任何时候给模型加「物理上合理的共享约束」，必须同时报告【放开该约束】的版本** ——"
     "**因为共享约束有双重效应：①减少参数（AICc 红利）②改变其他参数最优值（可能制造伪一致）**；"
     "**推论：「模型自己恢复出文献顺序」这类证据，只有在【约束最少】的版本里才可信** "
     "（DEC-1219 的延伸：模型拟合参数与输入标签之间的独立性也依赖约束多寡）",
     "DERIVED（纪律建立）",
     "PLAN_U/december_sprint/outputs_auditor/p2_free_dmax_test.csv; DEC-1236",
     "★★★ 纪律第十七条")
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