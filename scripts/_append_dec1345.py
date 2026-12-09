import io
import re

DECS = [
    ("DEC-1345",
     "【★★★★★★ ★★★ ★★ **U044 修订通过验收：P5 被正确降级为「NOT INDEPENDENT」，"
     "残留风险已修正，判定维持 PROBABLY_INDEPENDENT**】 "
     "**★ 三处修正的核验结果（我逐项检查）**："
     "**① **X1（P5 循环论证）** ✅ **已妥善处理** —— "
     "P5 标题改为 **「P5 — Numerical Fingerprint (Not Independent Evidence)」**，"
     "并加 ⚠️ 声明：「**The digitized values below are derived from Lead's U043 digitization "
     "(u040_figure4_14points_VERIFIED.csv). P5 therefore does NOT constitute an independent audit "
     "layer — using these values to 'prove' U040's independence would be circular reasoning. "
     "The independence verdict rests on P1–P4.**」"
     "表格还标注了 **「Source: Lead U043, NOT independently verified by U044」**；"
     "§7 汇总表把 P5 改为 **⚠️ NOT INDEPENDENT / Confidence N/A**；"
     "**分析文字也从「Fingerprint analysis」改为「(illustrative only)」**。"
     "**② **X2（残留风险）** ✅ **已修正** —— 改为 「The **SI (Electronic Supplementary "
     "Information) remains restricted** on JuSER」，删掉了错误的「full text could not be accessed」。"
     "**③ **X3（日期）** ✅ **已修正** —— 修订记录用 2026-12-07。"
     "**★★★ ⇒ 验收通过。修订质量【高于我的要求】**：它不仅加了一句免责声明，"
     "**而是把 P5 从「第五层证据」重新定位为「说明性材料」**，并在三处（标题、表格、汇总表）保持一致。**",
     "PLAN_U_2_0/week6/u044/DATA_OVERLAP_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1346",
     "【★★★★★★ ★★ **U044 的最终判定与它的【三个附加条件】** —— "
     "审计方主动列出了「U040 可计入第三个独立来源」的前提」 "
     "**★ 判定：`PROBABLY_INDEPENDENT`**（依据 P1–P4，不含 P5）。"
     "**★★ 但审计方在 §8「Consequence for Evidence Matrix」里主动加了三个条件**："
     "**① **「The 14-metal sequence in Figure 4 is verified (requires full text or SI)」** ——"
     "**★ 这一条【已经满足】**：U042 已获取全文，U043 已确认 14 个 Ln 且元素身份由图上标签逐一核对；"
     "**② **「The digitized values are confirmed against the original figure」** ——"
     "**★ 这一条【部分满足】**：双路交叉验证到亚像素（平均 |dx| 0.12 px），"
     "**但没有独立的第二人重新数字化**（DEC-1316 已声明这一限制）；"
     "**③ **「No hidden data-sharing agreement exists」** ——"
     "**★ 这一条【无法确认】**（SI 仍 Restricted）。"
     "**★★★ ⇒ 综合：条件 ①满足、②部分满足、③无法确认** ⇒ "
     "**U040 应登记为 **「PROBABLY_INDEPENDENT，可作验证集但【不加入训练集】」**，"
     "与 PLAN U 2.1 的原定用途一致。**",
     "PLAN_U_2_0/week6/u044/DATA_OVERLAP_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1347",
     "【★★★★★★ ★★ **一个值得记录的团队行为观察：审计方【主动加了】我没要求的三个条件**】 "
     "**★ 事实**：我在派任务时要求的是「P1–P5 五层 + 五选一判定 + 理由 + 不确定处」。"
     "**审计方在修订时【额外】加了 §8「Consequence for Evidence Matrix」，"
     "主动列出「U040 可计入第三个独立来源」的三个前提条件。**"
     "**★★ 这三个条件【恰好指出了我的验收标准之外的风险】**："
     "**· 条件 ①（14 序列需核验）—— 我已做，但【没有明确告知它**；**"
     "**· 条件 ②（数字化值需对照原图确认）—— 我做了双路交叉，但**【没有独立的第二人**；**"
     "**· 条件 ③（无隐藏的数据共享协议）—— 我【完全无法确认**（SI Restricted）。**"
     "**★★★ ⇒ 这是本轮团队协作中【最有价值的一次超出预期的交付】**："
     "**它没有停在「我给它的题目」，而是往前一步问「这个判定会被怎么用、用在什么前提下才站得住」。**"
     "**★ 这与 DEC-1268（团队价值在于「把『我确信』变成『可被他人验证』」）一致，"
     "但更进一步：**这次是「把『我的判定』变成『我的判定在什么条件下成立』」。**",
     "PLAN_U_2_0/week6/u044/DATA_OVERLAP_VERDICT.md",
     "★★★★★★ 已记录（2026-12-07）"),
]

ROWS = [
    ("C820",
     "★★★ **U044 修订通过验收**：**①X1 P5 循环论证已妥善处理（标题改「Not Independent Evidence」+ ⚠️ 声明"
     "「does NOT constitute an independent audit layer … circular reasoning … verdict rests on P1–P4」+ "
     "表格标「Source: Lead U043, NOT independently verified」+ §7 改 NOT INDEPENDENT/N/A + 分析改 illustrative only）"
     "②X2 残留风险改为「SI remains restricted on JuSER」（删掉错误的 full text could not be accessed）"
     "③X3 日期改 2026-12-07** ⇒ **修订质量高于要求：把 P5 从「第五层证据」重定位为「说明性材料」，三处一致**",
     "OBSERVED（验收）",
     "PLAN_U_2_0/week6/u044/DATA_OVERLAP_VERDICT.md; DEC-1345",
     "★★★ 修订通过"),
    ("C821",
     "★★ **U044 最终判定 PROBABLY_INDEPENDENT + 审计方主动列三个条件** —— "
     "**①14 序列需核验（已满足：U042 获取全文、U043 确认 14 Ln 并逐一核对标签）"
     "②数字化值需对照原图（部分满足：双路亚像素交叉验证 |dx| 0.12px，但无独立第二人重新数字化）"
     "③无隐藏数据共享协议（无法确认，SI Restricted）** ⇒ "
     "**U040 登记为「PROBABLY_INDEPENDENT，可作验证集但不加入训练集」**",
     "DERIVED（判定）",
     "PLAN_U_2_0/week6/u044/DATA_OVERLAP_VERDICT.md; DEC-1346",
     "★★ 三条件"),
    ("C822",
     "★★ **团队行为观察：审计方主动加了三个我没要求的条件** —— "
     "**我要求的是「P1–P5 + 五选一 + 理由」，它额外加了 §8「Consequence for Evidence Matrix」列出计入独立来源的三前提**；"
     "**这三个恰好指出我验收标准之外的风险：①我已做但未明确告知 ②我做了双路但无独立第二人 ③我完全无法确认** ⇒ "
     "**最有价值的超出预期交付：没停在「题目」，而是问「这判定会被怎么用、在什么前提下才站得住」** ⇒ "
     "**比 DEC-1268 更进一步：从「把『我确信』变成『可被他人验证』」到「把『我的判定』变成『我的判定在什么条件下成立』」**",
     "DERIVED（行为观察）",
     "PLAN_U_2_0/week6/u044/DATA_OVERLAP_VERDICT.md; DEC-1347",
     "★★ 超出预期")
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