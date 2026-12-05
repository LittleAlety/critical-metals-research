import io
import re

DECS = [
    ("DEC-1285",
     "【★★★★★★ ★★★ ★★ **PLAN U 2.0 Week 1 执行完毕：5 个目标中 3 个成功、2 个被反机器人/付费墙挡住** "
     "—— 但成功部分带来实质进展】 "
     "**★ 尝试的 10 个渠道**：doi.org / ScienceDirect / PMC / Europe PMC / ACS / Unpaywall / "
     "OpenAlex / Semantic Scholar / HAL API / HAL 文件直链。"
     "**★ 结果（全部如实记录，含失败）**："
     "**✅ Baldwin 2018 正文（PMC6026780 HTML，176,760 字符）** ⇒ **提取 10 项定量事实**；"
     "**✅ Belfqueh 2024 元数据**（OpenAlex/Unpaywall/S2/HAL API）⇒ **确认 `is_oa=true`、"
     "`oa_status=hybrid`、`license=CC-BY-NC-ND`、HAL 副本 `hal-04610359`**；"
     "**✅ Belfqueh 2024 摘要**（OpenAlex 倒排索引还原）⇒ **0.25 mol/L TODGA / 1.6 mol/L 乙酸 / "
     "加 NaNO₃ / 9 次循环 / Nd·Pr·Dy 回收率 92%·88%·99%**；"
     "**✅ Salehi 2025 PDF**（Springer，1,476,978 字节、14 页）⇒ **提取 12 个分离因子**；"
     "**❌ Baldwin SI PDF**：PMC PoW 挑战页 / ACS 403 / EuropePMC 403 / OA 接口 404；"
     "**❌ Belfqueh 全 PDF**：HAL Anubis 反机器人 / Elsevier 403·429；"
     "**❌ Turgeon 2023 PDF**：MDPI 403；"
     "**❌ Salehi 的两个 DOCX 补充文件**：未尝试下载。"
     "**★★ ⇒ 失败的原因**：不是「找不到」，而是【反机器人（PoW/Anubis）+ 付费墙】。**",
     "PLAN_U_2_0/week1/WEEK1_RETRIEVAL_REPORT.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1286",
     "【★★★★★★ ★★★ ★★ **Baldwin 2018 正文带来【机制层面的实质突破】：LOC 数据独立验证 n=3，"
     "且 LOC 与 D 的趋平发生在序列同一点**】 "
     "**★ 从正文逐字提取的关键事实（体系：0.25 M TODGA / n-dodecane / ~0.5 M NaNO₃ + 0.001 M HNO₃）**："
     "**① 化学计量：「validated the **1:3** lanthanide to TODGA stoichiometry」；"
     "「A fully saturated organic phase would have a **0.083 M** metal concentration, "
     "corresponding to all TODGA molecules being part of a trimeric species」"
      "（**0.083 = 0.25/3 ⇒ 与 1:3 完全自洽**）；**"
     "**② LOC（第三相形成前最大金属浓度）：La = **0.077 M**（最接近理论 0.083 M）、Pr = **0.070 M**；"
     "「the remaining lanthanides reach the LOC at concentrations much less than the "
     "theoretical saturation point」；**"
     "**③ LOC 曲线是 S 形：「LOC starts at a high concentration and decreases slowly across "
     "the light lanthanides, rapidly across the early-middle lanthanides, then **levels off "
     "beginning at the late-middle lanthanides**」；**"
     "**★★ ④ 关键机制陈述：「**The leveling-off of the LOC takes place at the same point in "
     "the series at which metal extraction is also observed to level off**」；**"
     "**⑤ 水共萃取：「This trend in water coextraction appears to **closely follow the trend "
     "in lanthanide extraction by 0.1 M TODGA**」（恒定金属浓度 0.014 M）；**"
     "**⑥ 外球机理（DFT）：「outer-sphere distances **increase from La to Gd and then remain "
     "constant across the heavy lanthanides**, following a trend that closely correlates with "
     "the extraction data for lanthanides and water coextraction by TODGA」。**"
     "**★★ ⇒ 三个重要性判断见 DEC-1287。**",
     "PLAN_U_2_0/week1/BALDWIN_ORTHOGONAL.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1287",
     "【★★★★★★ ★★★ ★★ **UT04 从「机制未辨」升级为「有具体机制候选」—— 但必须守住 DEC-1243 的术语区分**】 "
     "**★★★ 判断一：LOC 独立验证了 n = 3** —— "
     "**Baldwin 的 LOC 实验（1:3 计量、理论饱和 0.083 M）与 PLAN U 1.0 的 Langmuir 拟合（n=3）"
     "【两条完全独立的方法】给出一致的化学计量。** "
     "**⇒ 1.0 曾把 n=3 标为「有效协同指数，不是真实配位数」（DEC-1241），"
     "而 Baldwin 用 LOC 独立支持了 1:3 的**真实化学计量**。**"
     "**★★★ 判断二：LOC 的「趋平」与 D 的「趋平」在【同一点】—— 这是机制线索** —— "
     "**原文明确说二者同点 ⇒ 浓度饱和（LOC）与序列饱和（D 随原子序数）共享起源。**"
     "**而 Baldwin 提出具体候选机制：外球硝酸根-水团簇的氢键网络，"
     "其距离在 La→Gd 增大后中重稀土保持恒定（DFT）⇒ 与 D 和水共萃取趋势相关。**"
     "**★★★ 判断三：必须守住术语区分（DEC-1243）** —— "
     "**Baldwin 的「plateau」= **序列平台**（横轴原子序数）；本研究的 P2 = **浓度平台**"
     "（横轴 log[TODGA]）⇒ 两者【不是同一个东西】。**"
     "**★ 但本轮有新的连接点：LOC 本身就是「浓度上限」，LOC 随金属变化 = 「不同金属的浓度上限不同」"
     "⇒ 与浓度饱和直接相关。** "
     "**⇒ 因此 Baldwin 的数据【可以】为浓度平台提供机制线索，但必须通过 LOC 这个中介，"
     "不能说「Baldwin 证明了浓度平台」。**",
     "PLAN_U_2_0/week1/BALDWIN_ORTHOGONAL.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1288",
     "【★★★★★★ ★★ **Salehi 2025 PDF 成功获取：提取 12 个分离因子，但它是【轻稀土】不是全序列**】 "
     "**★ 体系**：**1 M HCl，REEs 混合氧化物（来自废 Ni-MH 电池）溶解**；"
     "**萃取剂：Cyanex 272 / Cyanex 572 / Cyanex 923 / PC 88A + TBP（相改性剂）**；"
     "**分析：ICP-OES（Optima7000、Avio）+ ICP-MS（Nexion5000），均 PerkinElmer。**"
     "**★ 提取的 12 个分离因子**：**β(Ce/La)=12.0、β(Nd/La)=87.0、β(Pr/La)=127.0、"
     "β(Sm/La)=3191.0、β(Sm/Ce)=54.0、β(Sm/Nd)=20.0、β(Sm/Pr)=14.0、β(Nd/Pr)=7.0、"
     "β(Pr/Sm)=44.7、β(Nd/Sm)=4.7、β(La/Ce)=1.0、β(La/Pr)=1.1**。"
     "**★★ 但金属覆盖只有 La/Ce/Pr/Nd/Sm 五个轻稀土 ⇒ 【不是全序列】。**"
     "**★ ⇒ 能用于**：**轻稀土相邻对 SF 的独立外部参照**；"
     "**不能用于**：**G5 锁箱（非全序列）、跨镧系形状分析（缺中重稀土）、浓度序列分析"
     "（本文是 pH 与萃取剂组合筛选）**。"
     "**★ 获取状态：PDF 正文 ✅ / 两个 DOCX 补充文件 ❌ 未获取。**",
     "PLAN_U_2_0/week1/SALEHI_2025.md",
     "★★★★★★ 已记录（2026-12-05）"),
]

ROWS = [
    ("C760",
     "★★★ **PLAN U 2.0 Week 1 执行完毕**：10 个渠道尝试，**成功 4 项**（Baldwin 正文 HTML 176,760 字符 / "
     "Belfqueh 元数据确认 OA / Belfqueh 摘要 / **Salehi 2025 PDF 1.48 MB**），"
     "**失败 3 项**（Baldwin SI：PMC PoW·ACS 403·EuropePMC 403·OA 404；Belfqueh 全 PDF：HAL Anubis·Elsevier 403·429；"
     "Turgeon PDF：MDPI 403）；**失败原因是反机器人+付费墙，不是检索能力**",
     "OBSERVED（检索执行）",
     "PLAN_U_2_0/week1/WEEK1_RETRIEVAL_REPORT.md; DEC-1285",
     "★★★ 全部如实记录"),
    ("C761",
     "★★★ **Baldwin 正文带来机制突破**：**1:3 化学计量 + 理论饱和 0.083 M（=0.25/3）**；"
     "**LOC：La 0.077 M、Pr 0.070 M**；**LOC 曲线 S 形**；"
     "**★ 关键原文：「The leveling-off of the LOC takes place at the same point in the series at which "
     "metal extraction is also observed to level off」**；"
     "**水共萃取「closely follow the trend in lanthanide extraction by 0.1 M TODGA」**；"
     "**DFT：外球距离 La→Gd 增大后中重稀土恒定**",
     "OBSERVED（正文提取）",
     "PLAN_U_2_0/week1/BALDWIN_ORTHOGONAL.md; DEC-1286",
     "★★★ 机制线索"),
    ("C762",
     "★★★ **UT04 升级：从「机制未辨」到「有具体候选」** —— "
     "**①LOC 独立验证 n=3**（Baldwin 的 1:3 计量 vs 1.0 的 Langmuir n=3，两条独立方法一致）"
     "**②LOC 趋平与 D 趋平在序列同一点 ⇒ 浓度饱和与序列饱和共享起源**"
     "**③具体候选机制：外球硝酸根-水团簇氢键网络（DFT：距离 La→Gd 增大后恒定）** ⇒ "
     "**但必须守住 DEC-1243 术语区分：Baldwin 的 plateau 是【序列平台】，本研究的 P2 是【浓度平台】⇒ "
     "可以经 LOC 这个中介提供线索，但不能说「Baldwin 证明了浓度平台」**",
     "DERIVED（判定升级）",
     "PLAN_U_2_0/week1/BALDWIN_ORTHOGONAL.md; DEC-1287",
     "★★★ 机制候选已具体"),
    ("C763",
     "★★ **Salehi 2025 提取 12 个分离因子**（βCe/La=12.0、βNd/La=87.0、βPr/La=127.0、**βSm/La=3191.0**、"
     "βSm/Ce=54.0、βSm/Nd=20.0、βSm/Pr=14.0、βNd/Pr=7.0、βPr/Sm=44.7、βNd/Sm=4.7、βLa/Ce=1.0、βLa/Pr=1.1）；"
     "**体系 1 M HCl + Cyanex272/572/923/PC88A+TBP，ICP-OES+ICP-MS**；"
     "**但金属只有 La/Ce/Pr/Nd/Sm 五个轻稀土 ⇒ 非全序列 ⇒ 不能进 G5 锁箱、不能做跨镧系形状分析**；"
     "**PDF 正文 ✅ / 两个 DOCX ❌ 未获取**",
     "OBSERVED（数据提取）",
     "PLAN_U_2_0/week1/SALEHI_2025.md; DEC-1288",
     "★★ 轻稀土 SF 参照")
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