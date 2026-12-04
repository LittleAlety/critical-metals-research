#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""_append_dec1201.py — 本轮四份队员交付核验（DEC-1201~1204）"""
import re

DECS = [
    ("DEC-1201",
     "【★★★★★★ ★★★ **U033 的 Cyclohexanone 稳健性检查：数学正确，且它主动给出失效条件**】 "
     "**★ 它的论证**：`P_vs_left = log10[(12.1 − e_peak)/(11.8 + 0.3)] = log10[(12.1 − e_peak)/12.1]` "
     "⇒ 要 P>0 需 `12.1 − e_peak > 12.1` ⇒ **`e_peak < 0`** ⇒ "
     "**对任何非负误差都不成立** ⇒ **该峰在保守判据下结构不可能显著。**"
     "**★ 我独立复算确认**：e=0.0/0.1/0.3/0.6 ⇒ P = −0.0000/−0.0036/−0.0109/−0.0221，全部 ≤0，与它一致。"
     "**★★ 且它主动指出真正的剩余风险**：「若左邻中心值被修正（如 11.8→11.5），结论会翻转」"
     "—— **我验算：left=11.5 ⇒ P=+0.0109（可显著）；11.6 ⇒ +0.0072；11.7 ⇒ +0.0036；11.8 ⇒ −0.0000**"
     "⇒ **临界点正是 11.8，它的判断精确。**"
     "**★ 这条「失效条件」比「稳健性结论」更有价值** —— 它给出结论的边界而非宣称稳健。",
     "PLAN_U/december_sprint/outputs/U033/UT03_REPORT.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1202",
     "【★★★★★★ ★★ **U032 三项修正全部落实，但「可辨识性」问题仍未真正回答**】 "
     "**★ 已落实（逐项核）**："
     "**① 列错位已修**：现 12 列，`n_states` 值 `[2, 3]` 不再被拆 ⇒ 可被 csv.DictReader 正确解析；"
     "**② 新增 `identifiable_threshold=500.0`** ⇒ 判定有依据，三行与阈值一致"
     "（cond 1.0 ⇒ True；inf ⇒ False；inf ⇒ False）；"
     "**③ `limit_tests.csv` 五项全部 pass=True + 新增 `failure_class=NA`** ⇒ 符合纪律第十一条。"
     "**★★ 但实质问题仍在**：它保留 `shared_logK + 单浓度` 设计"
     "（`observations_per_point = 1/2/3`，`obs = n_parameters` 恰定），cond = inf ⇒ 判「不可辨识」。"
     "**这只证明「在它选择的退化设计下不可辨识」，而没回答「在 5 浓度 × 3 金属 = 15 观测、"
     "每金属独立 logK 下是否可辨识」**（我上轮独立复算：rank 满 3/6/9、cond 1.0/38.3/205.8 ⇒ 可辨识）。"
     "**⇒ 两个答案都对，但回答的是不同问题。正确表述应为**："
     "**「共享 logK + 单浓度下不可辨识（恰定且退化）；每金属独立 logK + 5 浓度（15 观测）下满秩可辨识，"
     "但条件数随状态数升至 206。」**",
     "PLAN_U/december_sprint/outputs/U032/identifiability_precheck.csv",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1203",
     "【★★★★★★ ★★★ **U034 独立复核本项目的 H02 δ/ε 分析，结论完全一致 —— "
     "这是本项目第一次「复核确认」而非「复核否定」**】 "
     "**★ 逐值核对**："
     "**组 A（methyl 锚，L5 δ vs L6 ε）**：SF_Sm/La 20.0→13.0（ε/δ=0.650，ε 更低）但 "
     "SF_Nd/Pr 1.0→1.8（ε/δ=1.800，ε 更高）⇒ **内部矛盾** ✓；"
     "**组 B（n-octyl 锚，L14 vs L15）**：SF_Sm/La 211→97（0.460）、SF_Nd/Pr 3.1→2.5（0.806）"
     "⇒ **同向，内部一致** ✓；**ΔC = −2** ✓（L5=C14/L6=C12；L14=C22/L15=C20）。"
     "**★ 且它补了我漏掉的**：**L4/L5/L6 的碳数是 C10/C14/C12**（我此前只写「4 比 5/6 少近一半」），"
     "并明确「the monotonic trend is confounded by chain length」⇒ **比我更精确。**"
     "**★ 它的结论**：「H02 cannot be verified with current data；the cleanest test (δ/ε pairs) "
     "contradicts the hypothesis」⇒ 与 DEC-1185/1186 一致。"
     "**★★ 意义**：此前所有复核都是「发现错误」（U030 伪造、U031 元数据、U032 配置、U033 端点、U035 退化），"
     "**这是第一次「双人独立」产生正向确认** ⇒ 该流程至少在一个案例上真的起了作用。",
     "PLAN_U/december_sprint/outputs/U034/H02_REVERIFY.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1204",
     "【★★★★★★ ★★ **一条关于「复核」本身的不对称观察：复核者与被复核者的错误是【同构】的**】 "
     "**★ 本轮及前几轮的统计**："
     "**队员 5 例错误**（U030 伪造 / U031 元数据不实 / U032 配置退化 / U033 端点当峰 / U035 代数退化当稳健）"
     "—— **全部是「结论方向对但论证链有缺陷」**；"
     "**我的 3 例错误**（U033 把 1,354 ppb 说成「不是 ppm 级」/ U032「趋势一致」掩盖源码差异 / "
     "U034「1.5 vs 0.12」未先分离水平与形状）"
     "—— **全部是「用另一口径去否定对方」**。"
     "**★★ ⇒ 两类错误同构：都是「在一个口径上算对，在换算/比较时把口径弄混」。**"
     "**⇒ 复核不能只靠「再看一遍」** —— 因为复核者会用【另一种混淆】去否定被复核者。"
     "**★ ⇒ 唯一有效的手段是把中间量写成可独立检查的数值**（数值 + 单位 + 判据阈值），"
     "这正是本项目每轮把核算写成脚本而非口头判断的原因。"
     "**★ 而 DEC-1203 是唯一一次「确认而非否定」，它之所以成立，"
     "是因为双方都用了【同一组可检查数值】**（SF 值、ε/δ 比值、ΔC）。",
     "PLAN_U/december_sprint/outputs/U034/H02_REVERIFY.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C676",
     "★★★ **U033 的 Cyclohexanone 稳健性数学正确**：P=log10[(12.1−e)/(11.8+0.3)]=log10[(12.1−e)/12.1] "
     "⇒ 要 P>0 需 e<0 ⇒ 对任何非负误差不成立 ⇒ 结构不可能显著；"
     "独立复算 e=0/0.1/0.3/0.6 ⇒ P=−0.0000/−0.0036/−0.0109/−0.0221 全 ≤0 ✓；"
     "**它主动给出失效条件**：left 修正到 11.5 ⇒ P=+0.0109 可显著（临界 11.8）",
     "OBSERVED（独立复算）",
     "PLAN_U/december_sprint/outputs/U033/UT03_REPORT.md; DEC-1201",
     "★★ 给出失效条件优于宣称稳健"),
    ("C677",
     "★★ **U032 三项修正已落实**：列错位已修（12 列、n_states `[2, 3]` 可解析）、"
     "新增 `identifiable_threshold=500.0` 且三行一致、`limit_tests` 五项全 pass=True + `failure_class` 列；"
     "**但保留 shared_logK + 单浓度（obs = n_param 恰定、cond=inf）⇒ 只证明退化设计下不可辨识，"
     "未回答 15 观测 + 每金属独立 logK 的情形（我上轮：rank 满、cond 1.0/38.3/205.8）**",
     "OBSERVED（逐项核验）",
     "PLAN_U/december_sprint/outputs/U032/identifiability_precheck.csv; DEC-1202",
     "★★ 两答案都对但答不同问题"),
    ("C678",
     "★★★ **U034 独立复核 H02 δ/ε 完全一致**：组 A 内部矛盾（0.650 vs 1.800）✓、"
     "组 B 内部一致（0.460 与 0.806 同向）✓、ΔC=−2 ✓；**且补了我漏掉的**："
     "L4/L5/L6 碳数 C10/C14/C12（我只说「少近一半」）；"
     "**这是本项目第一次「独立复核确认前一轮结论」**（此前全是发现错误）",
     "OBSERVED（逐值核对）",
     "PLAN_U/december_sprint/outputs/U034/H02_REVERIFY.md; DEC-1203",
     "★★★ 双人独立首次正向验证"),
    ("C679",
     "★★ **复核的不对称观察**：队员 5 例错误全为「结论方向对但论证链有缺陷」；"
     "我的 3 例错误全为「用另一口径否定对方」⇒ **两类同构**（换算/比较时混淆口径）⇒ "
     "**复核不能只靠「再看一遍」**（复核者会用另一种混淆去否定），"
     "**唯一有效手段是把中间量写成可独立检查的数值**；"
     "**DEC-1203 成立是因为双方用同一组可检查数值**",
     "DERIVED（方法学）",
     "PLAN_U/december_sprint/outputs/U034/H02_REVERIFY.md; DEC-1204",
     "★★ 解释为何必须写脚本"),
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
