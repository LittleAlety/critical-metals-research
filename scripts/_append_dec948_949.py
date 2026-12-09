#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec948_949.py — 补齐缺失的 DEC-948 与 DEC-949
============================================================
CALIBER_CARD
  C  Context      : DEC-948/949 在上一轮跳号缺失，须补齐编号连续性。
                    这两条对应上一轮实际发生的两件事：
                    ①PLAN E v7 核验后接入项目（含 46 项可获取候选清单）
                    ②scihub 论文获取与文本提取工具链建立
  A  Assumption   : 目标段落唯一可定位（DEC-947 之后）。
  L  Limitation   : 纯文本插入。
  I  Input        : DECISIONS.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入 DEC-948/949，编号连续
  R  Reproduce    : python scripts/_append_dec948_949.py
"""
import re

DECS = [
    ("DEC-948",
     "【★★★★★ PE-G01 外部数据源检索完成：356 条候选入库，46 条进入可得性核实队列】 "
     "为 PLAN E 的 PE-G01/G03 检索外部数据源，建立可复现的检索脚本 "
     "`scripts/pe_g01_lit_search.py`（Crossref 带 mailto 走 polite pool + 429/503 退避重试，"
     "Europe PMC 核实可得性）。**10 条查询全部成功**，得 **356 条去重结果**，"
     "输出 `PLAN_E/g01_lit_search/PE_G01_candidates.csv` 与 README。"
     "**按关键词打分筛出的高相关候选**（前 5 条）："
     "`10.1016/j.molliq.2025.128619`（稀释剂+聚集，J. Mol. Liq. 2025）、"
     "`10.1016/j.seppur.2019.02.007`（实验证据+聚集趋势，Sep. Purif. Technol. 2019）、"
     "`10.1039/d1ra04222j`（DGA 异构体比较，RSC Adv. 2021，开放获取）、"
     "`10.1016/j.seppur.2024.131113`（醚键 DGA 聚集与三相）、"
     "`10.1016/j.molstruc.2020.128795`（烷基链长对 DGA 聚集的影响 + MD 模拟）。"
     "**★ 方法学备注**：Europe PMC 逐条核实耗时且会拖垮整轮，"
     "故脚本分为 `--crossref-only` 与两阶段执行；这是本轮的一个实际工程教训",
     "PLAN_E/g01_lit_search/PE_G01_candidates.csv",
     "★★★★ 已记录（2026-12-04）"),
    ("DEC-949",
     "【★★★★★ scihub 论文获取与 PDF 文本/表格提取工具链建立（含坐标法）】 "
     "按目标「需要论文时尝试 scihub 插件」，用 `scihub_batch` 批量获取 5 篇候选，"
     "**4/5 成功**（`10.1016/j.seppur.2024.131113` 因镜像人机验证失败）。"
     "建立三个工具：**① `scripts/pdf_text_extract.py`**（通用 PDF 文本层提取，"
     "含 TJ 数组 kerning→空格的恢复，解决「单词粘连」）；"
     "**② `scripts/pdf_table_extract.py`**（按 Tm/Td 坐标重建表格）；"
     "**③ `scripts/pe_g02_mine.py` + `pe_g02_targeted.py`**"
     "（按 H01–H17 分组定向挖掘 LOC/CAC/配位数/聚集数/三相等指标）。"
     "**★ 关键教训**：**纯文本流的顺序 ≠ PDF 表格的视觉列顺序**，"
     "目视抽取会把 ΔH/ΔS/ΔG 读串（实测自洽残差达 ±19 kJ/mol）；"
     "**坐标法在此 PDF 上失效**（该 PDF 文本矩阵无水平定位信息，x 全为 0），"
     "**最终靠 `office_render` 渲染原页目视 + 数值自洽性双重判定才可靠**。"
     "**⇒ 这补上了 DEC-932 警告的「目视不可靠」陷阱的另一半解法**",
     "scripts/pdf_text_extract.py; scripts/pdf_table_extract.py",
     "★★★★ 已记录（2026-12-04）"),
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
