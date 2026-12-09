import io
import re

DECS = [
    ("DEC-1300",
     "【★★★★★★ ★★★ ★★ **Week 4 ①：冻结来源级切分与哈希（12 个来源的 SHA256）—— "
     "但冻结的是一个【不可执行】的切分**】 "
     "**★ Week 4 原文**：「external prediction on untouched sources/families **if enough exist**」"
     "⇒ **条件是 `if enough exist`。**"
     "**★★ 「enough」的答案是【不够】**："
     "**· 真正独立的同口径来源：**0 个**（Week 3 已证）；**"
     "**· 独立的全序列 logD 来源：**2 个**（Liu2022、Flores2022），但条件不同。**"
     "**★ 冻结内容（`frozen_split.csv` + `FROZEN_SPLIT_DECLARED.md`）**："
     "**· 12 个来源的 SHA256（Gergoric `cedf7b45…`、Liu `d329d9f8…`、Flores `1eff3e84…`、"
     "Zhao `a4a62995…`、Turgeon `d65b4323…` 等）；**"
     "**· 冻结时间 `2026-12-05T17:19:25+0800`；**"
     "**· 切分：训练 = Gergoric2017 + Liu2022；测试 = Flores2022；禁止进入 = 其余 8 个。**"
     "**★★ 三个「为什么不可执行」的理由**："
     "**① 测试集只有 1 个来源 ⇒ 无法区分「模型不好」与「Flores 恰好特殊」；**"
     "**② 训练集内部条件不同（Gergoric 3 M HNO₃ + 5 稀释剂 vs Liu LI/LII + HCl 系）⇒ 训练就混了口径；**"
     "**③ 没有任何来源同时具备「浓度序列」与「全序列」⇒ 无法同时检验两类预测。**"
     "**★ 价值：它是【可验证的预注册】—— 将来有新来源，按此表加入即可执行，无需重新决定切分。**",
     "PLAN_U_2_0/week4/FROZEN_SPLIT_DECLARED.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1301",
     "【★★★★★★ ★★★ ★★ **Week 4 核心：UT01–UT07 重新评定 —— 判定改变 0/7**】 "
     "**★★ 这是 PLAN U 2.0 最重要的负面结果**："
     "**检索 16 个来源、获取 4 份新文献/补充材料、新增五类正交证据"
     "（LOC / EXAFS / 水共萃取 / DFT 外球 / 酸竞争），但【没有改变任何一条 UT 判定】。**"
     "**★ 七条判定（1.0 → 2.0）**："
     "**· UT01 NOT_TESTED → NOT_TESTED（不变）；**"
     "**· UT02 SUPPORTED_WEAK(E1) → 同（不变）；**"
     "**· UT03 PENDING(E1) → 同（**不变，但理由更硬**：G3 给出差减法放大 37–44 倍的定量根因）；**"
     "**· UT04 PARTIAL(E2) → 同（**不变，但机制候选从「未知」变为两个具体候选**）；**"
     "**· UT05 SUPPORTED(E0) → 同（数学性质，不变）；**"
     "**· UT06 E1（降级）→ 同（不变）；**"
     "**· UT07 NOT_TESTED → 同（**全部候选已排除**）。**"
     "**★★★ 为什么判定没有升级？三条理由**："
     "**① 新证据强化了「已知道的」（1:3 计量、机制候选），但【没有排除竞争假说】——"
     "而 E1→E2 要求「对某个具体竞争模型的结构性否定」；**"
     "**② UT07 的缺口是【数据形态】问题（需进料扰动实验），新文献里【确实不存在】；**"
     "**③ UT02 的缺口是【来源数量】问题（需 ≥3 个独立全序列来源），实际只有 2 个。**"
     "**★ ⇒ 这正是包内 Stop rule 预言的情形：「若没有独立来源族或 UT07 扰动设计，"
     "报告证据天花板，不得降低验收标准」。**",
     "PLAN_U_2_0/week4/UT_REGRADE_REPORT.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1302",
     "【★★★★★★ ★★★ **2.0 的真正产出：两个具体机制候选，但【不能被分离】**】 "
     "**★ C1「1:3 配位饱和」—— 有两条【真正独立】的证据**："
     "**· LOC（Baldwin 2018，液-液）**：理论饱和 **0.083 M = 0.25/3**；"
     "La LOC = 0.077 M（0.928×）、Pr LOC = 0.070 M（0.843×）；**"
     "**· EXAFS（ORNL 2021 SI，固相树脂）**：**CN(Oa,Oe,Ca,Ce) = 6,3,6,6** 在 4 个条件"
     "（3M HCl/3M HNO₃ × kmax 12/9.5）完全一致 ⇒ **3 个三齿 DGA**。"
     "**C1 解释了**：平台存在的「上限」的来源（0.083 M）；"
     "**C1 未解释**：为何实际 LOC 只到 0.077、为何不同金属 LOC 不同、为何 D 在 0.2 M 以上趋平。"
     "**★ C2「外球硝酸根-水团簇」—— 只有同一篇论文内的两条互补手段（实验+计算）**："
     "**· 水共萃取**：「closely follow the trend in lanthanide extraction by 0.1 M TODGA」；"
     "**· DFT**：外球距离 La→Gd 增大后中重稀土恒定，与 D 和水共萃取趋势相关。"
     "**C2 解释了**：序列平台的位置；**C2 未解释**：浓度平台的绝对位置。"
     "**★★ ⇒ 关键判断**：**C1 有两条独立证据，C2 没有；但这【不能】用来「排除 C2、保留 C1」**，"
     "因为**两者解释的是不同现象**，而**没有任何数据同时测了「浓度平台的绝对位置」与「外球结构」**。",
     "PLAN_U_2_0/week4/mechanism_candidates.csv",
     "★★★★★★ 已记录（2026-12-05）"),
]

ROWS = [
    ("C775",
     "★★★ **Week 4 ①：冻结 12 个来源的切分与 SHA256**（Gergoric cedf7b45…/Liu d329d9f8…/Flores 1eff3e84…/"
     "Zhao a4a62995…/Turgeon d65b4323… 等，冻结时间 2026-12-05T17:19:25+0800）；"
     "**训练=Gergoric+Liu、测试=Flores、禁止=其余 8 个**；"
     "**★ 但这是【不可执行】的切分，三理由：①测试集仅 1 来源无法区分模型与来源效应 "
     "②训练集内部条件不同（3M HNO₃+5稀释剂 vs LI/LII+HCl）③无来源同时具备浓度序列与全序列** ⇒ "
     "**价值在于它是【可验证的预注册】而非已完成的外部预测**",
     "DERIVED（冻结切分）",
     "PLAN_U_2_0/week4/FROZEN_SPLIT_DECLARED.md; DEC-1300",
     "★★★ 预注册不可执行"),
    ("C776",
     "★★★ **UT01–UT07 重新评定：判定改变 0/7** —— "
     "**16 个来源、4 份新文献、五类正交证据（LOC/EXAFS/水共萃取/DFT外球/酸竞争）但【零判定改变】**；"
     "**UT01 NOT_TESTED、UT02 SUPPORTED_WEAK(E1)、UT03 PENDING(理由更硬)、UT04 PARTIAL(E2,机制候选具体化)、"
     "UT05 SUPPORTED(E0)、UT06 E1(降级)、UT07 NOT_TESTED(全部候选排除)**；"
     "**三理由：①新证据强化已知但未排除竞争假说（E2 要求否定具体竞争模型）②UT07 缺数据形态 "
     "③UT02 缺来源数量（只有 2 个独立全序列来源）** ⇒ **正是 Stop rule 预言的情形**",
     "DERIVED（重新评定）",
     "PLAN_U_2_0/week4/UT_REGRADE_REPORT.md; DEC-1301",
     "★★★ 零判定改变"),
    ("C777",
     "★★★ **2.0 的真正产出：两个机制候选 C1/C2 但不能分离** —— "
     "**C1「1:3 配位饱和」有两条【真正独立】证据**（LOC 液-液：理论饱和 0.083=0.25/3、La 0.077/Pr 0.070；"
     "EXAFS 固相：CN 6,3,6,6 四条件一致）**但只解释「上限」不解释「为何实际只到 0.077」「为何不同金属不同」"
     "「为何 D 在 0.2M 以上趋平」**；**C2「外球硝酸根-水团簇」只有同一论文的实验+计算，解释序列平台位置**；"
     "**★ 不能因 C1 证据独立就排除 C2 —— 两者解释不同现象，且无数据同时测「浓度平台绝对位置」与「外球结构」**",
     "DERIVED（机制候选）",
     "PLAN_U_2_0/week4/mechanism_candidates.csv; DEC-1302",
     "★★★ 候选不可分离")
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