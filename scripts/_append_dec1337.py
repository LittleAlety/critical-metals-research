import io
import re

DECS = [
    ("DEC-1337",
     "【★★★★★★ ★★★ ★★ **U044 独立性审计：判定 PROBABLY_INDEPENDENT（P1–P4 扎实），"
     "但 P5 是【循环论证】必须作废**】 "
     "**★ 可接受的部分（P1–P4）**："
     "**· **P1 作者**：零共同作者（FZ Jülich IEK-6 + U Twente vs Harbin / Idaho-ORNL / Colorado Mines）；**"
     "**· **P2 配体**：Et-Me-TDDGA syn (5A) 是骨架取代的二非对映异构体纯品 + n-decyl 链，与 TODGA/THDGA 不同；**"
     "**· **P3 条件**：**7.4 M HNO₃ / n-dodecane / 0.1 M / 22 °C** vs Liu 的 3 M HNO₃ / octanol-kerosene / 0.024 M；**"
     "**· **P4 引用血缘**：ref 18（Liu2022）只出现在参考文献表、正文无引用 ⇒ 非数据源。**"
     "**★★★ 但 P5 有致命缺陷**："
     "**审计的 P5「数值指纹」表格【直接复用了 Lead 在 U043 数字化的 14 个值】**"
     "（La −0.976 / Ce −0.358 / … / Lu −0.226，与 `u040_figure4_14points_VERIFIED.csv` 完全相同），"
     "**然后拿这同一个表格去「证明」独立性与无重叠** ⇒ **这是用待检验的数据本身去证明该数据独立 = 同义反复。**"
     "**★ 「无重叠」只说明【Lead 的数字化与训练集不同】，不能说明【U040 的原始数据独立于训练集】。**"
     "**⇒ 裁决：P5 标注为「不构成独立证据」；判定维持 PROBABLY_INDEPENDENT，"
     "但置信度【只来自 P1–P4 的结构性差异】，不来自数值指纹。**",
     "PLAN_U_2_0/week6/review/U044_U049_REVIEW.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1338",
     "【★★★★★★ ★★ **U044 的两处次要问题：残留风险自相矛盾、日期错误**】 "
     "**★ X2（自相矛盾）**：**审计写「full text could not be accessed (Cloudflare challenge)」，"
     "但全文【已在 U042 获取】**（`freeze/main.pdf`，**1,454,869 字节、10 页**），"
     "**且审计自己的 P3 引用了「pages 8-9」的条件表 ⇒ 它确实读了 PDF。**"
     "**⇒ 「无法获取全文」是 U042 之前的旧状态**（当时 8 个渠道失败）；"
     "**U042 已用 `ris.utwente.nl/ws/portalfiles/portal/349808629/d2nj05663a.pdf` 成功。**"
     "**★ 正确的残留风险应是**：**「全文已获取；SI（Electronic Supplementary Information）仍被 JuSER 标记 Restricted，未获取。」**"
     "**★ X3（日期错误）**：报告日期写「2024-01-22」，实际 2026-12-07 ⇒ 不影响结论，但时间线审计会乱。**"
     "**★ 两处已派回审计方修正。**",
     "PLAN_U_2_0/week6/review/U044_U049_REVIEW.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1339",
     "【★★★★★★ ★★★ ★★ **U049 的检索【不能】作为 CEIL-1/CEIL-2 的证据 —— 降级为「低置信度的未发现」**】 "
     "**★★★ 核心问题：检索式没有筛选力。**"
     "**20 条查询全部是宽泛关键词，命中 107–58,167 条，然后判定「未找到」**："
     "**· `complete lanthanide series extraction` → **12,269 条**；**"
     "**· `lanthanide extraction distribution ratio` → **16,759 条**；**"
     "**· `rare earth extraction multi-element` → **58,167 条**。**"
     "**⇒ 「在 12,269 条里没找到」不等于「不存在」—— 只是查询式没有能力筛选。**"
     "**★ 次要问题**："
     "**· 方向 A 的 3 个候选、方向 B 的 2 个候选【全部标「⚠ 需进一步核查全文」】⇒ 等于没做完；**"
     "**· OpenAlex 429（额度耗尽）后【未换渠道】**（Unpaywall / CORE / S2 / Crossref / PubMed 都可用）。**"
     "**★★★ ⇒ 裁决**：**「未找到」不能作为 CEIL 的证据；降级为「低置信度的未发现」。**"
     "**⇒ **CEIL-1 与 CEIL-2 的当前依据仍然只有【本项目已排除的 8 个候选】，"
     "而不是「全文献不存在」。** "
     "**★ 已派回 literature-scout 重做，要求：①结构性查询（施引网络 + 精确词组 + 综述表格索引）；"
     "②候选逐个定论；③明确区分「查了 X 库、用 Y 查询式、返回 Z 条、筛掉 W 条、确认命中 M 个」。**",
     "PLAN_U_2_0/week6/review/U044_U049_REVIEW.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1340",
     "【★★★★★★ ★★ **PLAN U 2.1 的当前状态：U042/U043/U045/U046/U047 已完成，U044 待修订，U049 待重做，U048 未开始**】 "
     "**★ 完成情况**："
     "**· **U042 来源冻结** ✅（PDF 1,454,869 字节、10 页渲染、SHA256SUMS 23 文件）；**"
     "**· **U043 双路数字化** ✅（14 点，元素身份由图上标签确认，Eu 双值保留）；**"
     "**· **U045 多金属 CPFE 重建** ✅（10/10 测试，修正 4 倍解析错误，配体耗竭灵敏度 4.9e−6）；**"
     "**· **U046 预注册** ✅（含 Lead 污染声明、答案 SHA256、5 模型、8 指标、6 门禁）；**"
     "**· **U047 盲预测** ✅（G1 通过 0/70 未抄答案；净结果负面；M1 artifact 已识别）；**"
     "**· **U044 独立性审计** ⚠ **待修订**（判定 PROBABLY_INDEPENDENT 可接受，P5 循环论证须作废）；**"
     "**· **U049 并行检索** ⚠ **待重做**（检索式无筛选力，不能作为 CEIL 证据）；**"
     "**· **U048 最终重评** ⏳ 未开始。**"
     "**★★ U047 的负面结果对 U048 的直接输入**："
     "**跨体系（3 M 酸 → 7.4 M 酸、不同 DGA）的绝对 D 预测失败（高估 4–58 倍）、排序预测失败（Spearman 0.222）"
     "⇒ **CEIL-2 不只是数量问题，更是【口径问题】**。**",
     "PLAN_U_2_0/week6/review/U044_U049_REVIEW.md",
     "★★★★★★ 已记录（2026-12-07）"),
]

ROWS = [
    ("C812",
     "★★★ **U044 判定 PROBABLY_INDEPENDENT（P1–P4 扎实），但 P5 循环论证必须作废** —— "
     "**P1 零共同作者、P2 配体不同（骨架取代 n-decyl vs TODGA）、P3 条件差异大（7.4M HNO₃/n-dodecane/0.1M/22°C "
     "vs 3M/octanol-kerosene/0.024M）、P4 ref18 仅参考文献表无正文引用**；"
     "**但 P5 数值指纹表直接复用 Lead 在 U043 的数字化值（与 VERIFIED.csv 完全相同）⇒ 用待检验数据证明该数据独立=同义反复** ⇒ "
     "**裁决：P5 标「不构成独立证据」；置信度只来自 P1–P4 的结构差异**",
     "DERIVED（复核裁决）",
     "PLAN_U_2_0/week6/review/U044_U049_REVIEW.md; DEC-1337",
     "★★★ 循环论证"),
    ("C813",
     "★★ **U044 两处次要问题**：**①残留风险自相矛盾——写「full text could not be accessed」但全文已在 U042 获取"
     "（freeze/main.pdf 1,454,869 字节），且其 P3 引用了 pages 8-9 ⇒ 确实读了 PDF；正确残留风险应是「SI 仍 Restricted 未获取」"
     "②日期写 2024-01-22，实际 2026-12-07** ⇒ 已派回修正",
     "OBSERVED（复核发现）",
     "PLAN_U_2_0/week6/review/U044_U049_REVIEW.md; DEC-1338",
     "★★ 待修正"),
    ("C814",
     "★★★ **U049 检索不能作为 CEIL 证据，降级为「低置信度的未发现」** —— "
     "**20 条宽泛关键词查询命中 107–58,167 条即判「未找到」（如 complete lanthanide series extraction→12,269、"
     "lanthanide extraction distribution ratio→16,759、rare earth extraction multi-element→58,167）⇒ 查询式无筛选力**；"
     "**5 个候选全标「待查全文」、OpenAlex 429 后未换渠道** ⇒ "
     "**CEIL-1/CEIL-2 依据仍只有「本项目已排除的 8 个候选」，不是「全文献不存在」** ⇒ "
     "**已派回重做：结构性查询（施引网络+精确词组+综述表格）、候选定论、逐条记录筛选过程**",
     "DERIVED（复核裁决）",
     "PLAN_U_2_0/week6/review/U044_U049_REVIEW.md; DEC-1339",
     "★★★ 检索强度不足"),
    ("C815",
     "★★ **PLAN U 2.1 当前状态**：**U042✅ U043✅ U045✅ U046✅ U047✅；U044⚠待修订；U049⚠待重做；U048⏳未开始**；"
     "**★ U047 负面结果对 U048 的输入：跨体系绝对 D 预测失败（高估 4–58×）、排序失败（Spearman 0.222）"
     "⇒ CEIL-2 不只是数量问题，更是口径问题**",
     "DERIVED（状态）",
     "PLAN_U_2_0/week6/review/U044_U049_REVIEW.md; DEC-1340",
     "★★ 状态记录")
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