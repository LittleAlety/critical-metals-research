#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec953.py — 记录 PE-G02 第二批：链长-聚集论文的关键证据（DEC-953/954）
============================================================
CALIBER_CARD
  C  Context      : scihub 获得 Swami et al. (J. Mol. Struct. 2020) accepted manuscript，
                    直接对应 H02（链长/支化）、H12（聚集非单调）、H14（三相）三个假说。
  A  Assumption   : 目标段落唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : DECISIONS.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC 插入，编号连续
  R  Reproduce    : python scripts/_append_dec953.py
"""
import re

DECS = [
    ("DEC-953",
     "【★★★★★ PE-G02 找到链长-聚集的直接文献：SAXS 定量证明稀释剂链长控制聚集体尺寸】 "
     "**Swami, Venkatesan, Sahu, Ali, 「The effect of alkyl chain length attached to the "
     "diglycolamide and n-paraffin on the aggregation behaviour of diglycolamide and MD "
     "simulation of aggregates」, *J. Mol. Struct.* 2020, DOI `10.1016/j.molstruc.2020.128795`**"
     "（accepted manuscript，scihub 获取，33 页；作者属 BARC 印度，**与 Kajan 2021 同一实验室群**）。"
     "**★ 关键定量结果（SAXS 聚集尺寸分布，图 2）**：0.2 M TODGA 在不同正构烷烃中的聚集体峰位"
     "**n-octane ≈ 4.5 nm → n-decane ≈ 5.5 nm → n-dodecane ≈ 9 nm → n-tetradecane ≈ 13 nm**"
     "（并附 MD 模拟快照显示聚集体形貌随链长变化）。"
     "**★ 原文关键结论（摘要/引言）**：「the DGAs with **shorter alkyl chain** and the "
     "**n-paraffins with longer chain length**, if present in the solvent phase, were "
     "**susceptible to early third phase formation**」"
     "⇒ **配体链长与稀释剂链长存在「反向匹配」：短链 DGA + 长链烷烃 ⇒ 更早三相**。"
     "**★ 对本项目的意义**：①给 **H02（链长/支化）** 提供了机制解释层——"
     "链长效应不只改变分配比，还改变**聚集结构**；"
     "②给 **H12（聚集非单调）** 提供了 SAXS 定量手段（聚集尺寸 4.5→13 nm，随链长单调）；"
     "③给 **H14（三相）** 提供了「短链 DGA + 长链烷烃」的定量判据。"
     "**★ 边界**：该文用 TODGA 与锕系/镧系同体系，与本项目的 LI/LII 不同 ⇒ **机制类比而非直接证据**",
     "PLAN_E/g02_papers/ (scihub accepted manuscript)",
     "★★★★★ 已记录（2026-12-04）"),
    ("DEC-954",
     "【★★★ Ce(IV) 有机磷论文的适用边界：TBP/TsBP 体系，只能作机制类比】 "
     "scihub 获得 Chandrasekar, Sivaraman, Ghanty, Suresh, 「Experimental evidence and quantum "
     "chemical insights into extraction and third phase aggregation trends in Ce(IV) "
     "organophosphates」, *Sep. Purif. Technol.* 2019, DOI `10.1016/j.seppur.2019.02.007`。"
     "**定向挖掘覆盖**：第三相形成 12 段、聚集/反胶束 8 段、CAC/LOC 8 段、聚集度 12 段、"
     "量子化学 5 段；**选择性 0 段**（该文不做分离因子）。"
     "**★ 边界（重要）**：该文体系为 **TBP / TsBP（有机磷）+ Ce(IV)（Pu(IV)  surrogate）**，"
     "**不是 DGA 体系、不是镧系** ⇒ 对本项目**只能作机制类比**"
     "（如「二聚体/更高聚集 → 更高分配比」「Ce–O–Ce 桥键」这类结构机制），"
     "**不能用于任何选择性或配位数的定量结论**。"
     "**★ 附带**：该文给出了 CAC/LOC 的定义与「dimer or higher clustering is formed in the "
     "organic phase leading to higher distribution for increased metal loading」这一机制表述，"
     "可用于说明 **H12/H14 的概念框架**，但不改变本项目任何数字",
     "PLAN_E/g02_papers/CEIV_EXTRACT.md",
     "★★★ 已记录（2026-12-04）"),
]


def main():
    path = "DECISIONS.md"
    txt = open(path, encoding="utf-8").read()
    marker = "模板：日期 / 决策 / 候选方案 / 证据 / 反证 / 风险 / 谁批准 / 复查条件。"
    if marker not in txt:
        print("[失败] 找不到模板行")
        return 1
    add = ""
    for dec, body, src, status in DECS:
        add += "| %s | %s | `%s` | %s |\n\n" % (dec, body, src, status)
    txt = txt.replace(marker, add + marker)
    open(path, "w", encoding="utf-8", newline="\n").write(txt)
    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d{3})", txt)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    print("DEC 总数:", len(ids), "范围: DEC-%03d - DEC-%03d" % (ids[0], ids[-1]),
          "缺口:", gaps if gaps else "无")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
