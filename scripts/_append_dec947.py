#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec947.py — 记录 PLAN E v7 接入与包内可疑值核实（DEC-947）
===============================================================
CALIBER_CARD
  C  Context      : PLAN E v7 数据包已核验并接入项目。其自报的唯一可疑值需在台账落定。
  A  Assumption   : 目标段落唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : DECISIONS.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功且编号连续
  R  Reproduce    : python scripts/_append_dec947.py
"""
import re

DEC = (
    "DEC-947",
    "【★★★★★ PLAN E v7 数据包核验通过并接入；其自报的可疑值已查清为原文写法】 "
    "**核验（`scripts/pe_check_all.py` 一次跑完，报告 `PLAN_E_V7_AUDIT.md`）**："
    "**SHA256 34/34 通过、0 不符 0 缺失**；"
    "**28 条方程与本项目 printed_equations.csv 的 n 与 b 逐值 100% 一致**；"
    "**28 项 PE00 残差 28/28 可复现**；"
    "**H01–H17 判定分布与本项目完全一致**"
    "（SUPPORTED_WEAK 2 / PARTIAL_DESCRIPTIVE 1 / PENDING 8 / NOT_IDENTIFIABLE 6）；"
    "**包内自报「新增独立 DGA 实验 = 0」「远端未修改」经独立确认属实**。"
    "**★ 包内标注的可疑值已查清**：Eu 2-Nonanone 的 `lnK = 11.0 ± 0.` —— "
    "**回原文 XML 逐字符确认：原文 tab4 与 tab5 就印成 `11.0 ± 0.`**"
    "（即不确定度末位在**原文即缺失**，非提取错误）；"
    "宽表、长表、本项目版本三处完全一致 ⇒ **包内标注准确**。"
    "**影响评估：仅 1/230 条（0.43%），且截断的是 lnK 的不确定度，"
    "该行 dG/dH/dS 不确定度完整（−27.3±1.9 / −29.5±1.5 / −7.3±0.4）"
    "⇒ 不影响本项目的「焓驱动」结论与「烷烃放热 3.6×」比较**（那些用 dH/dS，各行完整）。"
    "**★ 两处行数口径需澄清（非数据缺失）**：kajan_slopes.csv 声称 46 实为 23 数据行"
    "（46 = 23 稀释剂 × 2 金属的**数值个数**）；"
    "kajan_thermodynamics.csv 声称 184 实为 46 数据行（184 ≈ 46×4 每行 4 个热力学量）。"
    "**★ 包内 LEAD_PROMPT 与本项目纪律一致**，且明确写着"
    "「**当前已明确失败的密集曲线图不重新沿拟合线读点**」"
    "——与 DEC-907 的教训一致；"
    "另要求「不得将 31% 解释率写成结论」，与本项目的表述纪律一致。"
    "**已接入**：`PLAN_E/`（SUMMARY.json、PE00 残差表、MolGen 重叠审计、H01–H17 冻结表、资源注册表、包内 README/VALIDATION）",
    "PLAN_E_V7_AUDIT.md",
    "★★★★★ 已记录（2026-12-04）",
)


def main():
    path = "DECISIONS.md"
    txt = open(path, encoding="utf-8").read()
    dec, body, src, status = DEC
    entry = "| %s | %s | `%s` | %s |\n\n" % (dec, body, src, status)
    marker = "模板：日期 / 决策 / 候选方案 / 证据 / 反证 / 风险 / 谁批准 / 复查条件。"
    if marker not in txt:
        print("[失败] 找不到模板行")
        return 1
    txt = txt.replace(marker, entry + marker)
    open(path, "w", encoding="utf-8", newline="\n").write(txt)
    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d{3})", txt)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    print("DEC 总数:", len(ids), "范围: DEC-%03d - DEC-%03d" % (ids[0], ids[-1]),
          "缺口:", gaps if gaps else "无")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
