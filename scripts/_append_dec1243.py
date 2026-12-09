import io
import re

DECS = [
    ("DEC-1243",
     "【★★★★★★ ★★★ ★★ **术语澄清：「浓度平台」（本研究 P2）≠「序列平台」（OSTI 1831687）"
     "—— 两者只是同名，引用时必须区分】** "
     "**★ 我研究的「平台」= 【浓度平台】**：**固定条件、改变 [TODGA] 时，D 在高配体浓度饱和。**"
     "**★ OSTI 1831687 说的「plateau」= 【序列平台】**：**固定条件、改变金属（La→Lu）时，"
     "D 在中重稀土段变平** —— 原文：「for mid and heavy Ln, the trend starts to plateau, "
     "implying poor intra-Ln separation」。**横轴是原子序数。**"
     "**★★ ⇒ 两者【完全不同的东西】，只是都叫「plateau」。**"
     "**若引用 OSTI 的「plateau」来支持本研究的「浓度平台（P2）」，就是【跨口径拼接】（DEC-921）。**"
     "**★ 且 OSTI 还有第三个「plateau」用法**："
     "**「This crowding-in ceases midway through the series at about Gd, corresponding to the onset "
     "of the plateau behavior」** —— 那说的是 **Ln–O 键长随离子半径收缩在 Gd 处停止**，"
     "**是结构参数沿序列的平台**，与浓度也无关。**"
     "**★★ ⇒ 纪律第十九条：凡引用「plateau / 平台 / 饱和」，必须显式写明"
     "「沿哪个轴饱和」（浓度轴 / 序数轴 / 结构参数轴）** —— "
     "**因为这三个轴上的「平台」是三个不同的物理现象，且在同一篇文献里可能同时出现。**",
     "PLAN_U/december_sprint/outputs_auditor/PLATEAU_DISAMBIGUATION.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1244",
     "【★★★★★★ ★★★ ★★ **E5（跨数据集验证浓度平台）在本项目文献集下【不可达】—— 这是一个边界声明，不是失败】** "
     "**★ 判据**：要跨数据集验证「浓度平台」，需某独立数据集含 **≥4 个不同 [配体] × 绝对 D**。"
     "**★ 三篇候选全部不满足**："
     "**· Narita 2013：配体固定 0.1 M MODGA，改变的是酸浓度（0.1–7 M HNO3/HCl/H2SO4）⇒ 无配体浓度序列；**"
     "**· OSTI 1831687：横轴是金属序数，且主要用 EXC 树脂 + EXAFS/DFT ⇒ 无配体浓度序列；**"
     "**· Kajan 2021：n 是 log-log 斜率（低浓度极限），横轴是稀释剂种类 ⇒ 无宽浓度 D 曲线。**"
     "**★★ ⇒ 「浓度平台（P2）」的证据只能停留在【Gergoric 2017 的单一数据集内】。**"
     "**★ 必须明确：这不是结论弱，而是【文献集中缺少所需数据结构】。**"
     "**· E2（结构性反驳「无平台」）已达成**（四模型 + 四子集 + 三金属 + 放开约束）；"
     "**· E5（跨体系统一）不可达** ⇒ **应在 PLAN U 的结论中显式标注。**"
     "**★★ 需要的数据形式（写清以便未来获取）**："
     "**「同一配体，在 ≥4 个递增的配体浓度（跨度 ≥1.5 个数量级）下，对同一金属、同一稀释剂、"
     "同一温度的绝对 D」** —— **这正是 Gergoric Fig.3 的形式，也是它稀缺的原因"
     "（多数文献只做单一配体浓度，因为浓度扫描成本高且易受第三相/乳化限制）。**",
     "PLAN_U/december_sprint/outputs_auditor/PLATEAU_DISAMBIGUATION.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1245",
     "【★★★★★★ ★★ **PLAN U 的结论边界正式确立 —— 这是本项目「给出边界」价值的又一次体现**】 "
     "**★ 当前可达的最高证据级别**："
     "**· 浓度平台存在（P2）：【E2】** —— 四模型 AICc 竞争（P2 领先 P0/P1 达 46.7/50.4）、"
     "四子集稳健（含不含平坦段均 P2 胜）、放开共享约束后仍优（P2-free vs P0-free Δ 24.5/17.0/22.7）、"
     "三金属 3/3；"
     "**· n 随稀释剂变化：【E1→E2】** —— 本拟合跨度 0.92 vs Kajan 独立值 0.96，族趋势一致"
     "（烷烃>酮>伯醇），**跨数据集但非同轴**（Kajan 是斜率、本拟合是全曲线指数）；"
     "**· UT06 下界失效：【E1】** —— 10/10 违反，但部分饱和点接近 D≈1000 测量上限；"
     "**· UT03 峰值：【PENDING】** —— 0.01 M 段标签不可靠；"
     "**· UT02 低维形状：【NOT_IDENTIFIABLE】** —— 仅 2 个独立来源。"
     "**★★ ⇒ E4（机制识别）与 E5（跨体系统一）均【未达成】，且 E5 有明确的结构性原因。**"
     "**★ ⇒ PLAN U 的最终表述**："
     "**「在 Gergoric 2017 的 TODGA/5 稀释剂体系中，绝对 D 随配体浓度的饱和行为显著优于无平台模型"
     "（E2）；该饱和的协同指数 n 随稀释剂族变化，且与 Kajan 2021 的独立测量趋势一致（E1→E2）；"
     "但 (a) 平台是否存在于其他配体体系、(b) n 的物理含义是否为真实配位数，"
     "两者都【无法用现有文献集判定】，因为缺少「多配体浓度 × 绝对 D」的独立数据（E5 结构性不可达）。」**",
     "PLAN_U/december_sprint/outputs_auditor/PLATEAU_DISAMBIGUATION.md",
     "★★★★★★ 已记录（2026-12-05）"),
]

ROWS = [
    ("C718",
     "★★★ **术语澄清：「浓度平台」≠「序列平台」** —— 本研究 P2 是【固定条件改变 [TODGA] 时的饱和】（横轴 log[TODGA]）；"
     "**OSTI 1831687 的「plateau」是【固定条件改变金属 La→Lu 时的变平】（横轴原子序数）**，"
     "原文「for mid and heavy Ln, the trend starts to plateau, implying poor intra-Ln separation」；"
     "**OSTI 还有第三个用法**（Ln–O 键长收缩在 Gd 处停止 = 结构参数沿序列的平台）⇒ "
     "**引用 OSTI 的 plateau 支持 P2 就是跨口径拼接（DEC-921）** ⇒ "
     "**纪律第十九条：凡引用「plateau/平台/饱和」必须显式写明「沿哪个轴饱和」（浓度轴/序数轴/结构参数轴）**",
     "OBSERVED（原文核对）",
     "PLAN_U/december_sprint/outputs_auditor/PLATEAU_DISAMBIGUATION.md; DEC-1243",
     "★★★ 同名不同物"),
    ("C719",
     "★★★ **E5（跨数据集验证浓度平台）在本项目文献集下不可达**：判据需 ≥4 个不同 [配体] × 绝对 D；"
     "**Narita 2013 配体固定 0.1M MODGA（改酸浓度）✗、OSTI 1831687 横轴是金属序数 ✗、"
     "Kajan 2021 的 n 是斜率（横轴稀释剂）✗** ⇒ **「浓度平台」证据只能停留在 Gergoric 单一数据集内**；"
     "**这不是结论弱，而是文献集缺数据结构**（E2 已达成、E5 结构性不可达）⇒ "
     "**需要的数据形式：「同一配体、≥4 个递增配体浓度（跨度 ≥1.5 数量级）、同一金属/稀释剂/温度的绝对 D」"
     "—— 正是Gergoric Fig.3 的形式，也是它稀缺的原因**",
     "DERIVED（可达性判定）",
     "PLAN_U/december_sprint/outputs_auditor/PLATEAU_DISAMBIGUATION.md; DEC-1244",
     "★★★ 诚实的边界声明"),
    ("C720",
     "★★★ **PLAN U 结论边界正式确立**：浓度平台存在（P2）= **E2**（四模型领先 46.7/50.4、四子集稳健、"
     "放开约束后 Δ 24.5/17.0/22.7、三金属 3/3）；n 随稀释剂变化 = **E1→E2**（跨度 0.92 vs Kajan 0.96、"
     "族趋势一致但非同轴）；UT06 下界失效 = **E1**；UT03 峰值 = **PENDING**；UT02 = **NOT_IDENTIFIABLE**；"
     "**E4 与 E5 均未达成且 E5 有结构性原因** ⇒ **最终表述强调：平台是否存在于其他配体体系、"
     "n 是否为真实配位数，两者都无法用现有文献集判定（缺「多配体浓度×绝对 D」数据）**",
     "DERIVED（结论边界）",
     "PLAN_U/december_sprint/outputs_auditor/PLATEAU_DISAMBIGUATION.md; DEC-1245",
     "★★★ 给出边界的价值")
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