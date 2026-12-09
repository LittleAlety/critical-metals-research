# -*- coding: utf-8 -*-
"""P04-7b 校验器自检: 用构造的正例/反例证明 p04_validate_extract.py 真的会拒绝坏数据。

CALIBER_CARD
1. 目的: 证明校验器不是"永远 PASS"的摆设。用 6 个构造用例覆盖每一条拒绝规则。
2. 输入: 无 (全部在内存构造), 写入 outputs/p04/extract/_selftest/*.json
3. 输出: outputs/p04/extract/_SELFTEST.md
4. 单位: 不涉及。
5. 口径: 期望结果硬编码在用例里; 实际 != 期望 即 FAIL。这是校验器的元校验。
6. 局限: 只证明"规则按设计触发", 不证明"规则本身选对了"。
7. 可复现: python scripts/p04_selftest_validator.py
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from p04_validate_extract import validate  # noqa: E402

OUT = os.path.join(ROOT, "outputs", "p04", "extract", "_selftest")
os.makedirs(OUT, exist_ok=True)

BASE = {
    "ref_no": "R01",
    "doi": "10.1234/selftest",
    "title": "Synthetic self-test case",
    "year": 2026,
    "access_level": "OA_FULL",
    "fulltext_source": "synthetic",
    "fulltext_chars": 1000,
    "has_si": False,
    "si_status": "NOT_LISTED",
    "experiment_type": "BATCH_LLE",
    "ligands": [{"name": "D2EHPA", "composition_status": "ISOMER_MIXTURE",
                 "concentration": "1 M", "smiles_if_given": None}],
    "metals": ["Ce", "Nd"],
    "conditions": {"temperature": None, "phase_ratio": "1:1", "acid": "HCl 1 M",
                   "pH": "0.5-2.5", "ionic_strength": None,
                   "equilibration_time": None, "analytical_method": None},
    "records": [{"metal": "Ce", "ligand": "D2EHPA", "pH": 0.57, "logD": -2.0, "D": 0.01,
                 "SF": None, "SF_with": None, "E_pct": None, "T_K": None,
                 "note": "Table 2 第 3 行"}],
    "records_count": 1,
    "reported_form": "logD",
    "derived_only": False,
    "derived_note": None,
    "figure_or_table": "Table 2",
    "page": "p.7",
    "second_agent_checked": False,
    "confidence": "HIGH",
    "uncertainty": "synthetic",
    "extraction_problems": [],
    "notes": "selftest",
}


def mk(**over):
    d = json.loads(json.dumps(BASE))
    d.update(over)
    return d


CASES = [
    # (文件名, 文档, 期望 verdict, 期望命中的规则说明)
    ("c1_valid.json", mk(), "PASS", "正例: 字段齐全, D 与 logD 自洽"),

    ("c2_missing_field.json",
     {k: v for k, v in BASE.items() if k != "confidence"},
     "REJECT", "反例: 缺必填字段 confidence"),

    ("c3_count_mismatch.json",
     mk(records_count=5),
     "REJECT", "反例: records_count=5 但 records 只有 1 条"),

    ("c4_proprietary_smiles.json",
     mk(ligands=[{"name": "Cyanex 272", "composition_status": "PROPRIETARY_BLEND",
                  "concentration": "1 M", "smiles_if_given": "CC(C)(C)C1=CC=CC=C1"}]),
     "REJECT", "反例: 商业品 Cyanex 272 给了 SMILES (违反 P03 约束 C4)"),

    ("c5_no_dvalue.json",
     mk(records=[{"metal": "Ce", "ligand": "D2EHPA", "pH": 0.57, "logD": None, "D": None,
                  "SF": None, "SF_with": None, "E_pct": None, "T_K": None, "note": "Table 2"}],
        records_count=1),
     "REJECT", "反例: record 无 D、无 logD、无 SF —— 该行没有任何量化结果"),

    ("c5b_sf_without_pair.json",
     mk(records=[{"metal": "Ce", "ligand": "D2EHPA", "pH": 0.57, "logD": None, "D": None,
                  "SF": 27, "SF_with": None, "E_pct": None, "T_K": None, "note": "Table 2"}],
        records_count=1),
     "REJECT", "反例: 有 SF=27 但未指明与哪个金属成对 (违反 P03 约束 C2)"),

    ("c5c_sf_with_pair.json",
     mk(records=[{"metal": "Dy", "ligand": "Cyanex 272", "pH": 2.03, "logD": None, "D": None,
                  "SF": 18.55, "SF_with": "Pr", "E_pct": None, "T_K": None,
                  "note": "Table 5 第 3 行"}],
        records_count=1),
     "PASS", "正例: SF=18.55 且指明 SF_with=Pr —— 这是合法记录 (只有 SF 没有 D 也可以)"),

    ("c6_empty_no_reason.json",
     mk(records=[], records_count=0, extraction_problems=[]),
     "REJECT", "反例: records 为空却没说明原因"),

    ("c7_empty_with_reason.json",
     mk(records=[], records_count=0,
        extraction_problems=["全文仅给出 SF=27, 无逐金属 D 值"]),
     "PASS", "正例: records 为空但明确说明了原因 (这是可接受的正确结果)"),

    ("c8_inconsistent.json",
     mk(records=[{"metal": "Ce", "ligand": "D2EHPA", "pH": 0.57, "logD": -2.0, "D": 0.1,
                  "SF": None, "SF_with": None, "E_pct": None, "T_K": None,
                  "note": "Table 2"}], records_count=1),
     "PASS_WITH_WARNING", "反例(警告级): D=0.1 但 logD=-2.0, log10(0.1)=-1.0 不自洽"),

    ("c9_no_locate.json",
     mk(figure_or_table=""),
     "REJECT", "反例: 无 figure_or_table, 记录不可定位"),

    ("c10_derived_unmarked.json",
     mk(derived_only=True),
     "PASS_WITH_WARNING", "反例(警告级): derived_only=true 但 note 未标 DERIVED"),
]


def main():
    rows = []
    n_ok = 0
    for fn, doc, expect, desc in CASES:
        p = os.path.join(OUT, fn)
        with io.open(p, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)
        verdict, errs, warns, _ = validate(p)
        ok = verdict == expect
        n_ok += ok
        rows.append({
            "case": fn, "expect": expect, "actual": verdict, "ok": ok,
            "desc": desc,
            "errors": " | ".join(errs[:3]),
            "warnings": " | ".join(warns[:3]),
        })
        sys.stdout.write(f"  [{'OK ' if ok else 'BAD'}] {fn:28s} expect={expect:18s} "
                         f"actual={verdict}\n")

    with io.open(os.path.join(OUT, "_SELFTEST.md"), "w", encoding="utf-8") as f:
        f.write("# P04 校验器自检报告\n\n")
        f.write(f"- 结果: **{n_ok}/{len(CASES)} 通过**\n")
        f.write(f"- 脚本: `scripts/p04_selftest_validator.py`\n")
        f.write(f"- 被校验的脚本: `scripts/p04_validate_extract.py`\n\n")
        f.write("## 为什么需要自检\n\n")
        f.write("校验器如果永远返回 PASS, 它就等于不存在。本自检用 **7 个反例 + 3 个正例**\n")
        f.write("证明每一条拒绝规则都会真的触发。特别是 c4 —— 它对应 P03 的硬约束 C4\n")
        f.write("（商业品/异构体混合物永不赋 SMILES），这是本项目最容易出错的地方之一。\n\n")
        f.write("| 用例 | 期望 | 实际 | 结果 | 说明 | 命中信息 |\n|---|---|---|---|---|---|\n")
        for r in rows:
            f.write(f"| {r['case']} | {r['expect']} | {r['actual']} | "
                    f"{'✅' if r['ok'] else '❌'} | {r['desc']} | "
                    f"{(r['errors'] or r['warnings'])[:110]} |\n")
        f.write("\n## 关键设计点\n\n")
        f.write("- **c7 是正例**：`records: []` + 明确理由 = PASS。\n")
        f.write("  这与「宁可空着也不要编」的纪律一致 —— 0 条记录不是失败。\n")
        f.write("- **c5 是重点反例**：只有 SF=27 没有逐金属 D，必须 REJECT。\n")
        f.write("  这正是 P01 发现的 `10.1021/acsomega.6c06153` 的情况（摘要报 SF=27，\n")
        f.write("  但正文没有对应的两金属 D 值）。\n")
        f.write("- **c8/c10 是警告级**：不拒绝但必须人工看，因为它们是「可能对但需核」而非「明显错」。\n")
    sys.stdout.write(f"\n自检: {n_ok}/{len(CASES)} 通过\n")
    return 0 if n_ok == len(CASES) else 1


if __name__ == "__main__":
    sys.exit(main())
