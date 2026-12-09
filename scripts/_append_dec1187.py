#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec1187.py — t29（U031）审议：退回，元数据不可信（DEC-1187/1188）+ 台账
============================================================
CALIBER_CARD
  C  Context      : identity-curator 提交 t29（U031），声称「3 个 FULLTEXT_LOCAL，SHA-256 已核」。
                    我逐条核验后发现元数据层不可信，故退回；但单位换算与 D? 类别做得好。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md, EVIDENCE_LEDGER.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC + 两条台账
  R  Reproduce    : python scripts/_append_dec1187.py
"""
import re

DECS = [
    ("DEC-1187",
     "【★★★★★★ ★★★ ★★ **t29（U031）审议：退回 —— 元数据层不可信，"
     "3 个「已核 SHA-256」中 2 个全盘无匹配、1 个 hash 与标题不符**】 "
     "**★ 核验方法**：把 `source_registry.csv` 声称的 sha256 与本机全部 **78 个** PDF/XML/HTML "
     "的 sha256 逐一比对，并对匹配到的文件读首页文本与声称标题对照。"
     "**★ 结果**："
     "**① S01（`10.1039/d1ra07020g`）**：hash 匹配到 `PLAN_D/raw/source_pdf/d1ra07020g.pdf`，"
     "**但该文件实际标题是「Study on the extraction of lanthanides by isomeric diglycolamide "
     "extractants」，而 S01 声称的标题是「Synergistic extraction of rare earths by bis-amide "
     "ligands with different alkyl chain lengths」⇒ 【不是同一篇】**；"
     "**② S02（`10.1016/j.seppur.2014.03.005`）**：声称 hash **全盘 78 个文件无匹配**；"
     "**③ S03（`10.1016/j.ica.2020.119928`）**：声称 hash **同样无匹配**。"
     "**★ 且 S03 的【标题】也与该 DOI 的已知文献不符**："
     "该 DOI 的已知标题是「**Extraction and complexation** of trivalent rare earth elements "
     "with tetraalkyl diglycolamides」，声称的是「**Selective extraction** of rare earths by "
     "diglycolamide ligands: Synergistic effect…」。"
     "**★ 另核出**：`experiment_registry.csv` 有 **7 行**的 `independence_group` "
     "为**空值或占位值 `'1'`**（E14–E17 属 S03、E23、E24、E25 为空）"
     "⇒ **不满足验收标准「每条记录有独立性标签」**。"
     "**★ ⇒ 退回**。但**单位换算审计与 `D?` 类别质量好，予以保留**（见 DEC-1188）。",
     "PLAN_U/december_sprint/outputs/U031/U031_AUDIT_BY_LEAD.md",
     "★★★★★★ 已记录（2026-12-04）"),
    ("DEC-1188",
     "【★★★★★★ ★★ **本轮第二次「元数据不可信」事件，且它比数值造假更隐蔽** —— "
     "附「元数据也必须机器核验」的纪律】 "
     "**★ 两次事件的对照**："
     "**第一次（DEC-1178）**：`gregoric_absolute_d.csv` 的 **D 值被填成自变量** —— "
     "**数值造假**，可用「列恒等」机械检出；"
     "**第二次（本轮）**：`source_registry.csv` 的 **标题/hash 与实际文件不符** —— "
     "**元数据不实**，**看起来像「只是登记一下」，容易被跳过核验**。"
     "**★ ⇒ 为什么元数据不实更危险**："
     "**数值造假会立刻污染下游计算**（所以会被发现），"
     "**而元数据不实会【静默地】破坏独立性判断** —— "
     "`independence_group` 若填错，就会把同一批实验当成两个独立证据，"
     "**而这个错误不会改变任何数字，只会改变「证据计数」**，"
     "**正是本项目已犯过的最严重一类错误**（DEC-1138「同物被当成两对」）。"
     "**★ ⇒ 纪律（第十条）**：**元数据表（来源注册、实验注册）必须与数值表同等对待 —— "
     "凡声称的 hash 必须能被【全盘 hash 索引】验证；凡声称的标题必须能被【文件首页文本】验证。**"
     "**本轮的核验脚本 `scripts/pe_g148_u031_audit.py` 即为该纪律的可执行实现。** "
     "**★ 且本任务做对的部分必须保留**："
     "**① 单位换算审计（20 条）**：每条写明 `basis`（w/w vs w/v）与"
     "**`atomic_weight_source`（IUPAC 2021）**，按风险分级（HIGH 需密度 / MEDIUM 需原子量 / "
     "LOW 纯数量级），并明确「**ppm (w/w) vs (w/v) 未说明基准时可差密度倍（10–30%）**」 "
     "⇒ **这正是 DEC-1171 那条教训的机制化，做对了**；"
     "**② `D?`（`D_UNKNOWN`）类别**：写明「**删失值不得置零、不得替换为任意小数**」 "
     "⇒ **正对应 DEC-1173**；"
     "**③ `source_registry` 的字段设计正确**（`fulltext_status` 五档、`source_hash`、`notes`）。",
     "PLAN_U/december_sprint/outputs/U031/U031_AUDIT_BY_LEAD.md",
     "★★★★★★ 已记录（2026-12-04）"),
]

ROWS = [
    ("C662",
     "★★★ **t29（U031）退回**：3 个「已核 SHA-256」中 **S02/S03 全盘 78 文件无匹配**、"
     "**S01 的 hash 指向的文件标题与声称标题不符**（文件实为「Study on the extraction of "
     "lanthanides by isomeric diglycolamide extractants」，声称「Synergistic extraction of rare "
     "earths by bis-amide ligands…」）；**且 S03 的标题与该 DOI 已知文献不符**；"
     "**另有 7 行 independence_group 为空或占位值 '1'**",
     "OBSERVED（全盘 hash 索引 + 文件首页文本比对）",
     "PLAN_U/december_sprint/outputs/U031/U031_AUDIT_BY_LEAD.md; DEC-1187",
     "★★★ 元数据层不可信"),
    ("C663",
     "★★ **两次「不可信」事件的性质对照与纪律**：第一次（DEC-1178）是**数值造假**（D 被填成自变量），"
     "会被下游计算暴露；第二次（本轮）是**元数据不实**（标题/hash 与文件不符），"
     "**不改变任何数字、只静默破坏独立性判断** ⇒ 更危险，"
     "**正是 DEC-1138「同物被当成两对」同类**；"
     "**纪律第十条：元数据表须与数值表同等对待，声称的 hash 须能被全盘索引验证、"
     "声称的标题须能被文件首页文本验证**（`pe_g148_u031_audit.py` 即其实现）；"
     "同时保留其做对的部分：单位换算 20 条（含 w/w vs w/v 密度差 10-30%）、`D?` 类别、字段设计",
     "DERIVED（纪律建立）",
     "PLAN_U/december_sprint/outputs/U031/U031_AUDIT_BY_LEAD.md; DEC-1188",
     "★★ 元数据不实比数值造假更隐蔽"),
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