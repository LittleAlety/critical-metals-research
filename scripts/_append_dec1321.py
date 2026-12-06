import io
import re

DECS = [
    ("DEC-1321",
     "【★★★★★★ ★★★ ★★ **U043 歧义已解决（v7 定稿）：第 6 位是 **Eu**，由【图上标签的像素位置】确认** "
     "—— 而非靠排序推断】 "
     "**★ 裁决依据（目视放大 x∈[470,760]）**：**标签序列为 `Eu` → `Gd` → `Tb` → `Dy` → `Ho` → `Er`**，"
     "**且 `Eu` 正对 x≈514.6 的那对黄色菱形。**"
     "**★★★ ⇒ 第 6 位 = **Eu**。**"
     "**★ 决定性判据**：**若 Eu 与 Gd 是不同元素，其 x 应差约 34 px；"
     "但两个菱形 x 完全相同（dx = 0.0 px）⇒ 不可能是两个不同元素。**"
     "**★★★ 由此产生一个【必须如实记录】的冲突**："
     "**· 原文说 octad「including **Gd** in both」⇒ 应重复 **Gd**；**"
     "**· 图上实测重复的是 **Eu**。**"
     "**⇒ 结论：**原文表述与图不符。**"
     "**★ 为什么不按原文改图**：**U043 的任务是数字化【这一张图】，不是还原作者的意图。"
     "若把 Eu 改成 Gd，就篡改了数据。**"
     "**★★ 这与 DEC-1312/1316/1320 同族：语义必须以【可观察的载体】为准，"
     "而这里的载体是【图上的标签位置】，不是【正文描述】。**",
     "PLAN_U_2_0/week6/U043_VERIFIED_FINAL.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1322",
     "【★★★★★★ ★★★ **U043 定稿的 14 个数据点（可交付），并附一项内部自洽性检验**】 "
     "**★ 14 点（1/r 与 D，标定 `log10 D = %.9f·y + %.6f`、`1/r = %.9f·x + %.6f`）**："
     "**La 0.79987/0.1056；Ce 0.81959/0.4381；Pr 0.83324/0.6821；Nd 0.85092/0.8659；"
     "Sm 0.87716/1.1362；**Eu 0.89276/1.2098（第二点 1.0839）**；Gd 0.90285/0.9711；"
     "Tb 0.91745/1.0754；Dy 0.93040/1.1541；Ho 0.94797/1.1344；Er 0.96156/1.0504；"
     "Tm 0.97575/0.8714；Yb 0.99021/0.7240；Lu 1.00511/0.5941。**"
     "**★ D 范围 0.1056–1.2098（跨 11.5 倍）、log10 D 范围 −0.976 至 +0.083。**"
     "**★★ 内部自洽性检验（正面证据）**：**原文说 5A 可见 octad 效应 ⇒ 分段后每段应有峰**："
     "**· 段 1（La→Gd）：峰值在 **Eu（1.210）**；**"
     "**· 段 2（Gd→Lu）：峰值在 **Dy（1.154）**。**"
     "**⇒ **两段各自都有内部峰值 ⇒ 与「octad 效应」定性一致。** "
     "**★ 这不能证明 octad 机制（它是描述性的），但说明数字化结果【在形状上与原文描述相容】。**",
     "PLAN_U_2_0/week6/u040_figure4_14points_VERIFIED.csv",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1323",
     "【★★★★★★ ★★ **U043 的三版 CSV 与最终取舍** —— 只有 VERIFIED 版可用】 "
     "**★ 本轮共产出三版 14 点文件**："
     "**① `u040_figure4_14points.csv`（v2）：**作废** —— 基于「14 个 x = 14 个 Ln」错误假设，"
     "第 6/7 行把同一 x 的两点当 Eu/Gd 两元素 ⇒ 其后 Tb…Lu 全部错位；**"
     "**② `u040_figure4_14points_FINAL.csv`（v6）：**作废** —— 元素身份标为 "
     "`Eu_or_Gd`/`Gd_or_Tb`/… 等占位符，未完成赋值；**"
     "**③ `u040_figure4_14points_VERIFIED.csv`（v7）：**唯一可用** —— "
     "元素身份由图上标签位置确认，Eu 标 2 个标记、其余各 1 个。**"
     "**★★ ⇒ **下游计算只许用 VERIFIED 版**。前两版保留作错误留痕，但【不得进入任何模型】。**",
     "PLAN_U_2_0/week6/u040_figure4_14points_VERIFIED.csv",
     "★★★★★★ 已记录（2026-12-07）"),
]

ROWS = [
    ("C796",
     "★★★ **U043 歧义解决：第 6 位是 Eu，由【图上标签像素位置】确认** —— "
     "**放大 x∈[470,760] 目视：标签序列 Eu→Gd→Tb→Dy→Ho→Er，Eu 正对 x≈514.6 那对菱形**；"
     "**决定性判据：若 Eu/Gd 是不同元素其 x 应差 34px，但两点 x 完全相同（dx=0.0）⇒ 同一元素** ⇒ "
     "**★ 由此发现原文与图不符：原文说「Gd in both」应重复 Gd，图上重复的是 Eu** ⇒ "
     "**不按原文改图（任务是数字化这张图，不是还原作者意图）** ⇒ "
     "**同族于 DEC-1312/1316/1320：语义以可观察载体为准，此处载体是图上标签而非正文描述**",
     "OBSERVED（标签确认）",
     "PLAN_U_2_0/week6/U043_VERIFIED_FINAL.md; DEC-1321",
     "★★★ 原文与图不符"),
    ("C797",
     "★★★ **U043 定稿 14 点可交付** —— **La 0.1056 → Eu 1.2098（第二点 1.0839）→ Lu 0.5941，"
     "D 跨 11.5 倍、log10D −0.976 至 +0.083**；"
     "**★ 内部自洽性检验（正面证据）：原文称 5A 有 octad 效应 ⇒ 分段应有峰，实测段1(La→Gd)峰在 Eu 1.210、"
     "段2(Gd→Lu)峰在 Dy 1.154 ⇒ 与 octad 定性相容**（不证明机制，只说明形状相容）",
     "OBSERVED（数据定稿）",
     "PLAN_U_2_0/week6/u040_figure4_14points_VERIFIED.csv; DEC-1322",
     "★★★ 可交付"),
    ("C798",
     "★★ **U043 三版 CSV 取舍：只有 VERIFIED 可用** —— **v2 作废（14x=14Ln 假设 + 第6/7行错位导致 Tb…Lu 全错）；"
     "v6 FINAL 作废（元素身份为 Eu_or_Gd 占位符）；v7 VERIFIED 唯一可用（图上标签确认）** ⇒ "
     "**下游计算只许用 VERIFIED 版，前两版仅作错误留痕、不得进入任何模型**",
     "DERIVED（取舍声明）",
     "PLAN_U_2_0/week6/u040_figure4_14points_VERIFIED.csv; DEC-1323",
     "★★ 唯一可用")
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