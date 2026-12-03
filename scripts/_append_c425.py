#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_c425.py — 台账补 C425-C429（PE-G02 的实质产出）+ H08 判定更新
============================================================
CALIBER_CARD
  C  Context      : PE-G02 通过 scihub 获得独立证据，需要进台账；
                    且 H08 判定因获得实验确证而需要更新。
  A  Assumption   : 台账以 C 编号行追加；判定更新写入 PLAN_C 报告的 §3.2 之后。
  L  Limitation   : 纯文本插入。
  I  Input        : EVIDENCE_LEDGER.md, PLAN_C/PLAN_C_COMPLETION_REPORT.md
  B  Bounds       : 就地修改
  E  Expectation  : 台账与判定表均更新
  R  Reproduce    : python scripts/_append_c425.py
"""
import re

ROWS = [
    ("C425",
     "★ H08 获第三方实验确证：ESI-MS 直接测得 [Nd+3L+NO3]2+（m/z 681.6）与 [L+H]+（385.5）"
     "⇒ n=3、1:3 化学计量比",
     "OBSERVED（ESI-MS）",
     "PLAN_E/g02_papers/ (RSC Adv. 2021, 11, 27969); DEC-950",
     "本项目从 28 条图内方程独立得出 n(Nd,LII)=2.8625≈3 ⇒ 内外两路一致"),
    ("C426",
     "★ 斜率分析跨 1/2/3 M 三个酸度：y=2.9678x+5.7961 / 3.0646x+4.9356 / 3.0579x+4.2468 "
     "⇒ 斜率全部≈3 且 n 对酸度不敏感",
     "OBSERVED（log-log 斜率）",
     "同上; DEC-950",
     "⇒ 酸度效应不能归因于配位数变化（对 H07 有直接约束）"),
    ("C427",
     "★ Liu2020 Table 2 转录经原文渲染逐格核对确认一字不差；ΔG 符号错误获解析证明："
     "残差 ≡ 2·T·ΔS（12/14 行偏差 ≤0.006 kJ/mol）",
     "OBSERVED（原文核对 + 恒等式）",
     "scripts/pd_liu2020_thermo_explain.py; DEC-951",
     "Sm/Eu 两例外（0.60/1.48），与 DEC-938 识别的同两例一致"),
    ("C428",
     "★ Liu2022 LI 列 14/14 满足 ΔG=ΔH−TΔS（已修正）；LII 列 13/14（仅 Nd 0.8σ）",
     "DERIVED（自洽性检验）",
     "PLAN_D/raw/literature/thermo_master_table.csv; DEC-941; DEC-951",
     "Kajan 两表偏差均 ≤0.09（舍入级）"),
    ("C429",
     "★ Diluent 族配位数（Kajan 2021）：烷烃 3.3–3.7 / 伯醇 2.74–2.86 / 仲醇 2.80–2.83 / 仲酮 2.84–3.00",
     "OBSERVED（表 3/4，双方法核对）",
     "PLAN_D/raw/literature/kajan_thermo_verified.csv; DEC-937",
     "⇒ 条件→选择性的通路在**配位数层面**亦有体现；与相改性剂（内球不变却改 8×）形成对照"),
]


def main():
    # --- 台账 ---
    path = "EVIDENCE_LEDGER.md"
    txt = open(path, encoding="utf-8").read()
    add = ""
    for cid, claim, kind, src, note in ROWS:
        add += "| %s | %s | %s | %s | %s |\n" % (cid, claim, kind, src, note)
    txt = txt.rstrip("\n") + "\n" + add
    open(path, "w", encoding="utf-8", newline="\n").write(txt)
    ids = sorted(set(int(m) for m in re.findall(r"^\| C(\d{3})", txt, re.M)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    print("台账:", len(ids), "C%03d-C%03d" % (ids[0], ids[-1]), "缺口:", gaps if gaps else "无")

    # --- 判定表更新 ---
    p2 = "PLAN_C/PLAN_C_COMPLETION_REPORT.md"
    t2 = open(p2, encoding="utf-8").read()
    anchor = "#### 新增可引用事实（不改变判定，但可供后续引用）"
    if anchor not in t2:
        print("[警告] 未找到判定表锚点，跳过判定更新")
        return 0
    new = """#### 判定更新（PE-G02，2026-12-04，DEC-950）

| 假说 | PLAN D 后 | **PE-G02 后** | 依据 |
|---|---|---|---|
| **H08 1:2/1:3 物种** | SUPPORTED_WEAK（支持削弱） | **SUPPORTED_WEAK → 支持增强（但仍非 SUPPORTED）** | **第三方实验确证**：ESI-MS 直接测得 [Nd+3L+NO₃]²⁺（m/z 681.6）⇒ n=3、1:3 化学计量比；斜率分析在 1/2/3 M 三个酸度下均 ≈3（2.9678/3.0646/3.0579）。**与本项目 28 条图内方程独立得出的 n 完全一致**。**但「配位数只解释选择性的 31%」这一约束同时成立 ⇒ 物种非充分原因，故不升至 SUPPORTED** |

**★ 同时得到对 H07 的新约束**：n 在 1–3 M 三个酸度下几乎不变（跨度 <0.1）⇒ **酸度效应不能归因于配位数变化**。

#### 新增可引用事实（不改变判定，但可供后续引用）"""
    t2 = t2.replace(anchor, new, 1)
    open(p2, "w", encoding="utf-8", newline="\n").write(t2)
    print("判定表已更新（H08 支持增强 + H07 新约束）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
