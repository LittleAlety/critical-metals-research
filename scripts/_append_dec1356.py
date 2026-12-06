import io
import re

DECS = [
    ("DEC-1356",
     "【★★★★★★ ★★★ ★★ **U044 的【内部不一致】被发现并修正：§1 摘要与 §8 Rationale 仍写着「all five layers support」，"
     "而 §7 已把 P5 降级为 NOT INDEPENDENT**】 "
     "**★★★ 这是一个【很值得记录的失败模式】**："
     "**审计方在修订时【改了 §6/§7】（P5 降级、加循环论证声明），"
     "但【漏改了 §1 Executive Summary 和 §8 Rationale】——这两处仍写着"
     "「passes all five independence layers」「all five audit layers support independence」。**"
     "**⇒ 结果：同一份报告内部自相矛盾 —— §7 说 P5 不是证据，§1/§8 说五层全过。**"
     "**★★ 触发条件**：**teammate 在汇报时也沿用了旧摘要**（本轮它报告「passes all 5 layers (P1-P5)」"
     "「full text access blocked (Cloudflare)」）⇒ **说明它自己也没意识到文档内部不一致。**"
     "**★★★ ⇒ 我已修正 §1 与 §8**：改为「passes **four of five**」、"
     "「the independence verdict rests on **P1–P4 only**」、"
     "「**P5 is excluded from this rationale**（see §6: circular if used as evidence）」。"
     "**★ 并做了自动化一致性核查**：8 项检查全部 ✅（无旧说法、无 Cloudflare、有新说法、P5 降级、循环论证、排除声明）。**"
     "**★★ ⇒ 教训（补纪律）**：**局部修订后必须【全文搜旧说法】，而不是只改被指出的那一段** —— "
     "**因为同一个断言往往在多处重复（摘要 / 正文 / 汇总表 / 结论）。**",
     "PLAN_U_2_0/week6/u044/DATA_OVERLAP_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1357",
     "【★★★★★★ ★★★ ★★ **U048 完成：PLAN U 2.1 的最后一个工作包 —— UT01–UT07 终版判定，与 v1.0 相同 7/7**】 "
     "**★ 终版判定**："
     "**· UT01 NOT_TESTED（无「同配体、多金属、多条件」完整矩阵）；**"
     "**· UT02 SUPPORTED_WEAK (E1) —— **但 U047 证明「条件差异大时」可迁移性不成立**，"
     "同条件（Liu↔Flores）LOSO 0.16–0.18 仍成立；**"
     "**· UT03 PENDING (E1) —— U043 的 14 点是【序列】非单调，不是 UT03 要的【浓度】非单调峰，不能合并；**"
     "**· UT04 PARTIAL (E2) —— **U043 自身未复现原文声称的 octad**（两段去均值后 r = −0.145），机制 C1/C2 仍不能分离；**"
     "**· UT05 SUPPORTED (E0) —— **U045 重建求解器 10/10 通过，数学性质获独立实现的再次确认**；**"
     "**· UT06 E1（降级）—— **U045 证明配体耗竭在 U040 下仅 4.9e−6 ⇒ 该机制完全不可见**；**"
     "**· UT07 NOT_TESTED —— 三层依据（见 DEC-1354）。**"
     "**★★ ⇒ **判定与 v1.0 相同：7 / 7；仍无任何实验性命题达到 SUPPORTED。**",
     "PLAN_U_2_0/week6/u048/U048_FINAL_REPORT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1358",
     "【★★★★★★ ★★★ **U047 的表述：我采用【保守版 B】，理由已论证**】 "
     "**★ 强版（未采用）**：「**跨体系外推失败不是数据量问题，而是化学条件不可交换 —— "
     "这比『来源不够』更根本。**」"
     "**★ 保守版（已采用）**：「**在 DGA 家族内、条件差异大（酸度 3 M → 7.4 M、取代基不同）时，"
     "跨体系外推失败。**」"
     "**★★★ 采用保守版的理由（样本量论证）**："
     "**· 只有 **1 个目标来源**（DiazGomez 2023 的 5A）；**"
     "**· **5 个模型**，但 **B1/B2/B3/M1 的预测排序【实质相同】**"
     "（只差 Eu/Gd、Ho/Er 两处互换）⇒ **它们不是 5 个独立的预测尝试**；**"
     "**· ⇒ 实际是 **1–2 个独立尝试失败**，**不足以支持「化学条件不可交换」这样的一般性断言。**"
     "**★ ⇒ 这条裁决的实质是：**把「一次失败」限制在它的观察范围内，不推广成普遍规律** —— "
     "**这正是本项目一贯的纪律（不把单点观察当机制）。**",
     "PLAN_U_2_0/week6/u048/U048_FINAL_REPORT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1359",
     "【★★★★★★ ★★★ ★★ **PLAN U 2.1 收尾：净结论是三件【负面但确定】的事**】 "
     "**★ 2.1 的最重要产出不是「CPFE 变得更强」，而是三件负面但确定的事**："
     "**① **跨体系外推失败**（U047：绝对 D 高估 4–58 倍、Spearman 0.222）；**"
     "**② **共享配体耦合在 U040 条件下不可见**（U045：配体耗竭仅占 4.9e−6，l/L_T = 0.99999508）；**"
     "**③ **UT07 找到了最接近的数据（1970 三元体系 3/7，UT07 验收史上最高）"
     "但近似检验模棱两可**（rank = 2、σ2/σ1 = 0.0196）。**"
     "**★★ ⇒ CPFE v2.1 仍是「在窄条件下局部成立、在大部分维度上无法检验」的理论候选。**"
     "**★ 但同时 2.1 也有三项【正面但有限】的产出**："
     "**· U043 产出了 14 个可复核的数字化点（双路亚像素交叉验证 |dx| 0.12 px）；**"
     "**· U044 确认 U040 = PROBABLY_INDEPENDENT（P1–P4），第三个来源【有条件成立】；**"
     "**· U045 重建的多金属求解器通过 10/10 测试，是可复用的基础设施。**"
     "**★★★ ⇒ 一句话总结 2.1**："
     "**「我们把能算的都算了，把不能算的都证明了不能算，"
     "并且找到了一条比之前更接近能算的数据（1970 三元体系）。」**",
     "PLAN_U_2_0/week6/u048/U048_FINAL_REPORT.md",
     "★★★★★★ 已记录（2026-12-07）"),
]

ROWS = [
    ("C831",
     "★★★ **U044 内部不一致被发现并修正** —— **审计方修订时改了 §6/§7（P5 降级+循环论证）"
     "但漏改 §1 摘要与 §8 Rationale，两处仍写「passes all five independence layers」"
     "⇒ 同一报告自相矛盾；且 teammate 汇报时也沿用旧摘要（「passes all 5 layers」+「Cloudflare」）** ⇒ "
     "**已修正为「passes four of five」「verdict rests on P1–P4 only」「P5 is excluded」+ 8 项自动化核查全 ✅** ⇒ "
     "**教训：局部修订后必须【全文搜旧说法】，同一断言常在多处重复（摘要/正文/汇总表/结论）**",
     "OBSERVED（一致性修正）",
     "PLAN_U_2_0/week6/u044/DATA_OVERLAP_VERDICT.md; DEC-1356",
     "★★★ 漏改旧说法"),
    ("C832",
     "★★★ **U048 完成：UT01–UT07 终版与 v1.0 相同 7/7** —— "
     "**UT01 NOT_TESTED、UT02 SUPPORTED_WEAK(E1,但 U047 证条件差异大时不可迁移)、UT03 PENDING(序列非单调≠浓度非单调峰)、"
     "UT04 PARTIAL(E2,但 U043 未复现 octad r=−0.145)、UT05 SUPPORTED(E0,U045 的 10/10 再确认)、"
     "UT06 E1(配体耗竭 4.9e−6 使机制不可见)、UT07 NOT_TESTED(三层依据)** ⇒ "
     "**仍无任何实验性命题达到 SUPPORTED**",
     "DERIVED（终版判定）",
     "PLAN_U_2_0/week6/u048/U048_FINAL_REPORT.md; DEC-1357",
     "★★★ 7/7 不变"),
    ("C833",
     "★★ **U047 采用保守版 B** —— **强版「化学条件不可交换」未采用；理由：只 1 个目标来源、"
     "且 B1/B2/B3/M1 排序实质相同 ⇒ 实为 1–2 个独立尝试，不足以支持一般性断言** ⇒ "
     "**实质：把一次失败限制在观察范围内，不推广成普遍规律**",
     "DERIVED（表述选择）",
     "PLAN_U_2_0/week6/u048/U048_FINAL_REPORT.md; DEC-1358",
     "★★ 保守表述"),
    ("C834",
     "★★★ **PLAN U 2.1 收尾：三件负面但确定的事 + 三项正面但有限的产出** —— "
     "**负面：①跨体系外推失败（高估 4–58×、Spearman 0.222）②共享配体耦合在 U040 不可见（4.9e−6）"
     "③UT07 最接近数据（3/7）但近似检验模棱两可（rank=2, σ2/σ1=0.0196）**；"
     "**正面：①14 个可复核数字化点（|dx| 0.12px）②U040=PROBABLY_INDEPENDENT(P1–P4) 第三来源有条件成立 "
     "③多金属求解器 10/10 可复用** ⇒ "
     "**一句话：「把能算的都算了，把不能算的都证明了不能算，并找到一条比之前更接近能算的数据」**",
     "DERIVED（收尾总结）",
     "PLAN_U_2_0/week6/u048/U048_FINAL_REPORT.md; DEC-1359",
     "★★★ 2.1 收尾")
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