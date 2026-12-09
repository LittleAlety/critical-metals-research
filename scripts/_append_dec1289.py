import io
import re

DECS = [
    ("DEC-1289",
     "【★★★★★★ ★★★ ★★ **Week 1 补充成功：ORNL-DGA-2021 的 SI 经 figshare 获取（关键缺口只是一个 DOI）**】 "
     "**★ 获取路径（这是本轮最有价值的检索经验）**："
     "**包内 `SRC-ORNL-DGA-2021` 【只有 ORNL 页面 URL、没有 DOI】** ⇒ "
     "**我从 ORNL 页面 HTML 中正则提取出 DOI `10.1080/07366299.2021.1956121`** ⇒ "
     "**Unpaywall：`is_oa=true, oa_status=green`，三个仓库副本** ⇒ "
     "**· OSTI 1831687（本项目【已有】该文件）；**"
     "**· figshare `10.6084/m9.figshare.16574325.v1` ⇒ 补充材料 `lsei_a_1956121_sm0289.pdf`（297,674 字节）"
     "⇒ ✅ 下载成功。**"
     "**★★ ⇒ 教训：包里说「需检索」的条目，有时【关键缺口只是一个 DOI】。**"
     "**在拿不到 PDF 时，第一件该做的事是【回到落地页找 DOI】，而不是换渠道硬试。** "
     "**这与 DEC-1263（Langmuir 的 K 与多状态 K_n 同名不同义）同族："
     "都是「以为缺的是数据，其实缺的是标识」。**",
     "PLAN_U_2_0/week2/ORNL_EXAFS.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1290",
     "【★★★★★★ ★★★ ★★ **EXAFS 独立确认 1:3 化学计量：CN(6,3,6,6) 在 4 个条件下完全一致** "
     "—— 这是 M1 的第二个正交强约束】 "
     "**★ 数据来源**：`ornl2021_SI_figshare.pdf` 的 **Table S2：Dy L3-edge EXAFS，DEHPDGA，"
     "四壳层 Oa,Oe,Ca,Ce 模型**。"
     "**★ 四个条件（3 M HCl / 3 M HNO₃ × kmax 12 / 9.5）给出【完全相同的 CN = 6,3,6,6】**："
     "**S0² = 1.171–1.195；r(Dy–Oa) = 2.369–2.375 Å；r(Dy–Oe) = 2.51–2.54 Å；"
     "r(Dy–Ca) = 3.23–3.25 Å；r(Dy–Ce) = 3.42–3.44 Å；σO = 0.0039–0.0049 Å²；σC = 0.0047–0.0051 Å²。**"
     "**★★ 两种解读给出一致结论**："
     "**· 按四壳层字面：6 个 Oa + 3 个 Oe = 9 个氧；**"
     "**· 按 1:3 化学计量：3 配体 × 2 Oa = 6，3 配体 × 1 Oe = 3。**"
     "**⇒ 都指向：Dy 的第一配位层 = 3 个三齿 DGA 配体。**"
     "**★★ ⇒ 这是 M1 的【第二个正交强约束】**："
     "**· E1 LOC（Baldwin）：液-液体系，宏观第三相边界；**"
     "**· E3 EXAFS（ORNL）：萃取色谱树脂（固相），微观配位层。**"
     "**⇒ 两条独立技术、不同相体系，同一结论 ⇒ PLAN U 1.0 对 n=3 的保留意见可以收紧。**",
     "PLAN_U_2_0/week2/ORNL_EXAFS.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1291",
     "【★★★★★★ ★★★ **Week 2 核心交付：M1/M2/M3 参数约束图（7 证据 × 6 机制）**】 "
     "**★ 获取状态**：**7 项正交证据中已获取 5 项、缺失 2 项**："
     "**✅ E1 LOC（Baldwin）、E2 水共萃取（Baldwin）、E3 EXAFS（ORNL）、E4 DFT 外球距离（Baldwin）、"
     "E5 差减法放大（本项目 G3）；**"
     "**❌ E6 TMDGA 1:3 物种（`10.1021/acs.inorgchem.4c03434` 是 **closed，无 OA**）、"
     "E7 分析 LOQ（Belfqueh 全文被 HAL Anubis / Elsevier 挡住）。**"
     "**★ 约束矩阵（强/中/弱/无/缺失）的关键结果**："
     "**· M1 多状态配位：强 ×2（E1 LOC + E3 EXAFS）；**"
     "**· M2 位阻：强 ×1（E3 EXAFS 的精确键长）；**"
     "**· M3 聚集/第三相：强 ×1（E1 LOC 直接测第三相边界）；**"
     "**· M5 差减法：强 ×1（E5 的 A(D) 推导）；**"
     "**· M6 外球溶剂化：强 ×2（E2 水共萃取 + E4 DFT 外球距离）；**"
     "**★★ · M4 水相活度/酸竞争：【无任何强约束】** —— 这是唯一没有强约束的机制。**",
     "PLAN_U_2_0/week2/WEEK2_CONSTRAINT_MAP.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1292",
     "【★★★★★★ ★★★ **必须守住的一条：「1:3 化学计量被确认」≠「平台机制被识别」**】 "
     "**★★ 本轮有两个看起来很强的结果**："
     "**· LOC 支持 1:3（理论饱和 0.083 M）；**"
     "**· EXAFS 支持 1:3（CN = 6 Oa + 3 Oe = 3 个三齿 DGA）。**"
     "**★ 很容易由此推出「所以平台机制已识别」。但这是错的，理由**："
     "**· **1:3 解释的是【低负载时的物种组成】**；**"
     "**· **平台（P2）是【高负载时的饱和行为】**。**"
     "**★ 两者【相关但不相同】**：LOC 确实由 1:3 决定理论饱和上限（0.083 M = 0.25/3），"
     "**所以 1:3 是构成的【上限】的来源；但「为什么实际 LOC 只到 0.077（La）而不是 0.083」、"
     "「为什么不同金属的 LOC 不同」、「为什么 D 在 0.2 M 以上趋平」—— 这些【都不是 1:3 能回答的】。**"
     "**★★ ⇒ 正确的表述**："
     "**「1:3 化学计量已被两条独立正交证据确认；这解释了平台存在的【上限】（0.083 M）的来源，"
     "但没有解释平台【为何在该浓度出现】以及【为何随金属变化】。」** "
     "**★ ⇒ UT04 仍是 PARTIAL，只是「机制候选」从『外球水团簇』扩展到"
     "『1:3 配位饱和 + 外球水团簇』两个候选，且两者【仍不能分离】。**",
     "PLAN_U_2_0/week2/WEEK2_CONSTRAINT_MAP.md",
     "★★★★★★ 已记录（2026-12-05）"),
]

ROWS = [
    ("C764",
     "★★★ **ORNL SI 经 figshare 获取成功**：包内 `SRC-ORNL-DGA-2021` **只有 URL、无 DOI** ⇒ "
     "**我从 ORNL 页面 HTML 提取出 DOI `10.1080/07366299.2021.1956121`** ⇒ Unpaywall `green` OA ⇒ "
     "**OSTI 1831687（已有）+ figshare `10.6084/m9.figshare.16574325.v1`** ⇒ "
     "**补充材料 `lsei_a_1956121_sm0289.pdf` 297,674 字节 ✅ 下载成功** ⇒ "
     "**教训：拿不到 PDF 时第一件事是回落地页找 DOI，而不是换渠道硬试**",
     "OBSERVED（检索成功）",
     "PLAN_U_2_0/week2/ORNL_EXAFS.md; DEC-1289",
     "★★★ 缺的只是一个 DOI"),
    ("C765",
     "★★★ **EXAFS 独立确认 1:3：CN(6,3,6,6) 在 4 个条件下完全一致** —— "
     "**Table S2（Dy L3-edge，DEHPDGA，四壳层 Oa,Oe,Ca,Ce）**：3M HCl/3M HNO₃ × kmax 12/9.5 全为 **6,3,6,6**；"
     "**r(Dy–Oa)=2.369–2.375 Å、r(Dy–Oe)=2.51–2.54 Å、r(Dy–Ca)=3.23–3.25 Å、r(Dy–Ce)=3.42–3.44 Å**；"
     "**两种解读（字面 6Oa+3Oe / 1:3 计量 3×2+3×1）都给「3 个三齿 DGA」** ⇒ "
     "**M1 的第二个正交强约束（E1 液-液 LOC vs E3 固相 EXAFS，两条独立技术同一结论）**",
     "OBSERVED（SI 提取）",
     "PLAN_U_2_0/week2/ORNL_EXAFS.md; DEC-1290",
     "★★★ 结构层面确认"),
    ("C766",
     "★★★ **Week 2 核心交付：M1/M2/M3 约束图（7 证据 × 6 机制）** —— "
     "**已获取 5/7**（E1 LOC、E2 水共萃取、E3 EXAFS、E4 DFT 外球、E5 差减法）；"
     "**缺失 2/7**（E6 TMDGA 物种 closed 无 OA、E7 Belfqueh LOQ 被挡）；"
     "**强约束分布：M1×2、M2×1、M3×1、M5×1、M6×2**；"
     "**★ M4（水相活度/酸竞争）是唯一【无任何强约束】的机制**",
     "DERIVED（约束图）",
     "PLAN_U_2_0/week2/WEEK2_CONSTRAINT_MAP.md; DEC-1291",
     "★★★ Week 2 交付"),
    ("C767",
     "★★★ **必须守住：「1:3 被确认」≠「平台机制被识别」** —— "
     "**1:3 解释的是【低负载物种组成】；平台 P2 是【高负载饱和行为】**；"
     "**LOC 确实由 1:3 决定上限（0.083=0.25/3），但「为何实际 LOC 只到 0.077」「为何不同金属 LOC 不同」"
     "「为何 D 在 0.2 M 以上趋平」都不是 1:3 能回答的** ⇒ "
     "**正确表述：「1:3 解释了平台存在的【上限】来源，未解释平台【为何在该浓度出现】及【为何随金属变化】」** ⇒ "
     "**UT04 仍 PARTIAL，机制候选从『外球水团簇』扩展为『1:3 配位饱和 + 外球水团簇』，两者仍不能分离**",
     "DERIVED（防过度声称）",
     "PLAN_U_2_0/week2/WEEK2_CONSTRAINT_MAP.md; DEC-1292",
     "★★★ 相关≠相同")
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