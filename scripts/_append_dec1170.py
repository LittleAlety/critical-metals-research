#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1170.py — 接受包的协议纠正 + 三条具体发现（DEC-1170~1173）+ 台账
============================================================
CALIBER_CARD
  C  Context      : 用户提供 `PLAN_U_December_Sprint_Package.zip`；
                    包内三条规则直接纠正了我此前的论证，另有两条具体发现。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 四条 DEC + 四条台账
  R  Reproduce    : python scripts/_append_dec1170.py
"""
import re

DECS = [
    ("DEC-1170",
     "【★★★★★★ ★★★ **接受十二月冲刺包的三条纠正 —— 我在 DEC-1164/1166 中违反了包内规则②**】 "
     "**★ 包内三条（逐字）**："
     "**① README：「`ICP-OES (ppm scale)` 不是正式 LOD/LOQ」；**"
     "**② dvances 07：「「ppm scale」只说明分析量级，不等于正式 LOD/LOQ；"
     "【不得直接设 1 ppm 硬截断】。未知检测性能时做情景敏感性，不伪造删失似然」；**"
     "**③ dvances 04/U030 验收：「反算值不冒充原始读数」「无过度 LOD/LOQ 结论」。**"
     "**★ 我的错误**：DEC-1164 用「Dy 在 0.2–0.4 M = 35 ppb（0.035 ppm），低于 ppm 量级」"
     "**直接把 1 ppm 当作阈值**，并据此宣告「P1 获得正向证据」。"
     "**⇒ 这违反规则②的「不得设 1 ppm 硬截断」，且违反③的「无过度结论」。**"
     "**★ 必须撤回的措辞**："
     "**撤回「P1 从『不可排除』升为『有正向证据』」** —— "
     "**「ppm scale」是关于【基体与分析量级】的描述，不是仪器检出能力。**"
     "**★ 保留但降级的措辞**："
     "**「Dy 的 C_aq 反算值约 35 ppb，而原文基体 Fe 约 2444 ppm（Fe/Dy ≈ 70,000）"
     "⇒ 分析物/干扰物比极端，检测风险【很高但未被定量】」** —— "
     "**这是「风险提示」，不是「已证明失效」。**",
     "PLAN_U/december_sprint/README.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1171",
     "【★★★★★★ ★★★ ★★ **定量确认「ppm scale」的真实含义 = 基体 Fe 2444 ppm，不是 LOD** —— "
     "并由此给出正确的合规表述】 "
     "**★ 复核（本轮新增，此前只接受给定值）**：原文逐字「diluted … to achieve "
     "**4000 mgL⁻¹ of the totally dissolved powder**」+ 原文 Table 1 的质量分数 "
     "⇒ **逐元素算出的进料与报告中用的代理值完全一致**"
     "（**Nd 7.0382 vs 7.038 mM、Pr 0.7437 vs 0.744、Dy 0.2658 vs 0.266**）"
     "⇒ **进料代理值经复核正确**（但此前未核过它的来源）。"
     "**★ 由同一质量分数算出的【基体浓度】**："
     "**Fe 2443.6 mg/L（43.76 mM）、Nd 1015.2、Pr 104.8、Ni 81.2、Co 56.8、Dy 43.2、"
     "B 40.0、Al 38.0、Cu 8.8、Mn 6.0、Si 0.8 mg/L**。"
     "**★★ ⇒ 「ppm scale」的真实含义是【Fe 基体在 2444 ppm】** —— "
     "**这是关于基体的描述，不是仪器 LOD。**"
     "**★ 正确的合规表述（取代「1 ppm 硬截断」）**："
     "**「Dy 的 C_aq 反算值约 35 ppb，而在约 2444 ppm 的 Fe 基体中，"
     "分析物/干扰物比约 1:70,000 ⇒ 检测风险很高但未被定量；"
     "原文未给 LOD/LOQ ⇒ 只能做情景敏感性，不能判定失效。」**"
     "**★ 这与包内规则②完全一致，且比「1 ppm 截断」更准确地指向了真正的物理困难（基体干扰）。**",
     "PLAN_U/december_sprint/outputs/matrix_composition.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1172",
     "【★★★★★★ ★★★ ★★ **对包内验证协议的一条具体修正建议**："
     "U030 的「两条 SF 路径重建 Dy」在本数据上是【代数恒等式】，不构成证据】 "
     "**★ 包内 07 原文**：`D_Dy^(Nd) = SF_Dy/Nd·D_Nd`、`D_Dy^(Pr) = SF_Dy/Pr·D_Pr`，"
     "「两条路径比较时需考虑共享数据和协方差」。"
     "**★ 实测**：**两条路径的相对差为【机器精度 0.00e+00】**（五个浓度点全部如此）。"
     "**★ 原因（代数）**：**D_Pr 在本数据中没有独立测量**，"
     "只能由 `D_Pr = D_Dy^(Nd)/SF_Dy/Pr` 反推，于是 "
     "`D_Dy^(Pr) = SF_Dy/Pr × (D_Dy^(Nd)/SF_Dy/Pr) ≡ D_Dy^(Nd)` ⇒ **恒等。**"
     "**★ ⇒ 这是本项目第八次「零自由度检查」的发现**："
     "**「两路径比较」只有在 `D_Nd` 与 `D_Pr` 都是【独立录入的绝对 D】时才有判别力；"
     "当只有一个是独立测量时，一致是【代数必然】，不构成任何证据。**"
     "**★★ 具体修正建议（提交给包内协议）**："
     "**U030 验收应改为：「D_Nd 与 D_Pr 均为独立录入的绝对 D 时，才执行两路径比较；"
     "否则应备案为『不可执行（仅一路径有独立数据）』，而不是『一致通过』」。**"
     "**★ 理由**：否则一个恒等式会被记成一次「交叉验证成功」，"
     "而这正是本项目反复出现的错误类型（DEC-1102/1156/1157/1168 同族）。",
     "PLAN_U/december_sprint/outputs/pointwise_data_quality.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1173",
     "【★★★★★★ ★★ 按包内 A/B/C/D/X 定义做逐点分级，并发现「D = 0」是一个【误导性】结果】 "
     "**★ 结果（甲苯体系，20 个量）**：**B = 10、C = 10、X = 0、D = 0。**"
     "**· B（10 个）**：Table 2 的印刷 SF（含 ±1σ）—— "
     "理由是「**LOD/LOQ 与部分方法细节不完整**」；"
     "**· C（10 个）**：D_Nd 的**图读**值（5 个）+ 由它反算的 **C_aq(Dy)**（5 个）；"
     "**· X = 0**：来源、单位、对应关系都清楚；"
     "**· D = 0**：**但这个 0 是误导性的 —— 不是「没有删失」，而是「无法判定」。**"
     "**★ 理由**：包内 06 把 D 定义为「**明确删失、低于【经验证】LOQ 或不可定量**」；"
     "**而本项目【没有经验证 LOQ】** ⇒ **无法判 D** ⇒ "
     "**D = 0 只表示「不可判」，不表示「数据干净」。**"
     "**★ ⇒ 建议（提交给包内协议）**：**在 A/B/C/D/X 之外补一个类别 `D?`"
     "（「删失状态不可判」）**，否则 `D = 0` 会被下游误读为「无删失风险」。"
     "**★ 另一个连锁观察**：**B 级份额看似高（10/20），但 B 级的理由正是"
     "「LOD/LOQ 不完整」—— 而这一条【决定了所有下游的 D 与 C_aq 只能是 C 级】** "
     "⇒ **「上游 B ⇒ 下游全 C」是本数据的结构性特征，不是局部缺陷。**",
     "PLAN_U/december_sprint/outputs/pointwise_data_quality.csv",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C645",
     "★★★ **接受包内三条纠正**：我在 DEC-1164/1166 中**把「1 ppm」当作硬阈值**，"
     "违反包内规则②「不得直接设 1 ppm 硬截断」与③「无过度 LOD/LOQ 结论」；"
     "**撤回「P1 从不可排除升为有正向证据」**；"
     "**保留降级版**：「Dy 的 C_aq 反算约 35 ppb，基体 Fe 约 2444 ppm（Fe/Dy ≈ 7 万倍）"
     "⇒ 检测风险很高但未被定量」",
     "DERIVED（接受纠正）",
     "PLAN_U/december_sprint/README.md; DEC-1170",
     "★★★ 「风险提示」≠「已证明失效」"),
    ("C646",
     "★★★ **「ppm scale」的真实含义 = 基体 Fe 2444 ppm（不是 LOD）**："
     "原文「4000 mg/L 完全溶解粉末」× Table 1 质量分数 ⇒ "
     "**进料复核与报告值完全一致**（Nd 7.0382/7.038、Pr 0.7437/0.744、Dy 0.2658/0.266 mM）；"
     "**基体 Fe 2443.6 mg/L（43.76 mM）、Nd 1015.2、Pr 104.8、Dy 43.2 mg/L** ⇒ "
     "**正确的合规表述：分析物/干扰物比约 1:70,000，检测风险高但未定量**",
     "OBSERVED（原文 Table 1 + 逐元素换算）",
     "PLAN_U/december_sprint/outputs/matrix_composition.csv; DEC-1171",
     "★★ 比「1 ppm 截断」更准确指向真正的物理困难（基体干扰）"),
    ("C647",
     "★★★ **对包内 07 的具体修正建议**：其「两条 SF 路径重建 Dy」在本数据上**相对差 = 0.00（机器精度）**，"
     "因为 **D_Pr 无独立测量**、只能由 D_Dy^(Nd)/SF_Dy/Pr 反推 ⇒ 两路径**代数恒等**；"
     "**⇒ 第八次零自由度检查；建议 U030 验收改为「仅当 D_Nd 与 D_Pr 均为独立绝对 D 时才执行，"
     "否则备案为不可执行」**（否则恒等式会被记成一次「交叉验证成功」）",
     "DERIVED（代数 + 现算）",
     "PLAN_U/december_sprint/outputs/pointwise_data_quality.csv; DEC-1172",
     "★★★ 与 DEC-1102/1156/1157/1168 同族"),
    ("C648",
     "★★ **按包内 A/B/C/D/X 分级（甲苯 20 个量）**：**B=10 / C=10 / X=0 / D=0**；"
     "**但 D=0 是误导性的** —— 包内 D 定义为「明确删失或低于【经验证】LOQ」，"
     "而本项目无经验证 LOQ ⇒ **无法判 D** ⇒ D=0 只表示「不可判」；"
     "**建议补 `D?` 类别**；"
     "**★ 连锁观察：B 级（印刷 SF）的理由正是「LOD/LOQ 不完整」，而这一条决定了所有下游 D 与 C_aq 只能是 C 级 ⇒ 「上游 B ⇒ 下游全 C」是结构性特征**",
     "DERIVED（分级 + 协议建议）",
     "PLAN_U/december_sprint/outputs/pointwise_data_quality.csv; DEC-1173",
     "★★ 两个具体协议建议"),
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