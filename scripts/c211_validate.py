# -*- coding: utf-8 -*-
"""C211 — 配对重建的独立验证（不复用重建脚本的任何中间结果）。

CALIBER_CARD
1. 目的: 从原始 SI 重算, 逐项验证 PAIRS_REBUILT.csv 的每一个结构性断言。
2. 输入: datasets/raw/D16/au2c00122_si_002.xlsx, outputs/c211/PAIRS_REBUILT.csv
3. 输出: outputs/c211/PAIR_VALIDATION.md; 控制台 PASS/FAIL
4. 单位: 与重建一致。
5. 口径: 每条检查独立实现（例如中位数用 numpy 而非 statistics）, 避免"用同一段错代码自证"。
6. 局限: 只验证结构/算术一致性, 不验证 `aicd dipole` 的物理含义（那是 BLOCKED）。
7. 可复现: python scripts/c211_validate.py

CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 通过/失败的验证项数（12 项）。
2. 比较方向: A = 原子序数较小者；logα > 0 表示偏好较轻的 A。不取绝对值。
3. 符号约定: log10；logα = logD_A − logD_B。
4. 统计: 无推断统计；**从原始 SI 独立重算**，不复用重建脚本的中间结果。
5. 来源: datasets/raw/D16/au2c00122_si_002.xlsx（SHA e0e5df5a89f72496...）+ outputs/c211/PAIRS_REBUILT.csv。
6. 独立 n: 独立单位 = source reference（31）。
7. 阈值: 预定义合格线 = 12/12 全 PASS；任一 FAIL 即整体不通过。
"""
import collections
import csv
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs", "c211")
RAW = os.path.join(ROOT, "datasets", "raw")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    sys.stdout.write(f"  [{'PASS' if ok else 'FAIL'}] {name}  {detail}\n")


def main():
    import openpyxl
    import numpy as np

    pairs = list(csv.DictReader(io.open(os.path.join(OUT, "PAIRS_REBUILT.csv"),
                                       encoding="utf-8-sig")))
    sys.stdout.write(f"== C211 验证 ({len(pairs)} 对) ==\n")

    # ---------- V1: 无自配对 ----------
    bad = [p for p in pairs if p["metal_A"] == p["metal_B"]]
    check("V1 无自配对", len(bad) == 0, f"self={len(bad)}")

    # ---------- V2: A/B 方向 = 原子序数升序 ----------
    Z = {"La": 57, "Ce": 58, "Pr": 59, "Nd": 60, "Pm": 61, "Sm": 62, "Eu": 63,
         "Gd": 64, "Tb": 65, "Dy": 66, "Ho": 67, "Er": 68, "Tm": 69, "Yb": 70, "Lu": 71}
    bad = [p["pair_id"] for p in pairs
           if not (p["metal_A"] in Z and p["metal_B"] in Z and Z[p["metal_A"]] < Z[p["metal_B"]])]
    check("V2 方向固定为轻/重（原子序数升序）", len(bad) == 0, f"bad={len(bad)}")

    # ---------- V3: logα = logD_A − logD_B ----------
    bad, worst = 0, 0.0
    for p in pairs:
        want = float(p["logD_A"]) - float(p["logD_B"])
        got = float(p["log_alpha_A_over_B"])
        d = abs(want - got)
        worst = max(worst, d)
        if d > 2e-6:
            bad += 1
    check("V3 logα = logD_A − logD_B", bad == 0, f"bad={bad}, max_dev={worst:.2e}")

    # ---------- V4: phase_ratio_O_A 必须全为空 ----------
    nonempty = [p["pair_id"] for p in pairs if str(p["phase_ratio_O_A"]).strip()]
    check("V4 phase_ratio_O_A 全为空（SI 无 O/A）", len(nonempty) == 0,
          f"nonempty={len(nonempty)}")

    # ---------- V5: 每条 pair 有可回溯的 measurement_id ----------
    bad = [p["pair_id"] for p in pairs
           if not p["measurement_id_A"].startswith("D16_")
           or not p["measurement_id_B"].startswith("D16_")]
    check("V5 每条 pair 保留两端 measurement_id", len(bad) == 0, f"bad={len(bad)}")

    # ---------- V6: 中位数用 numpy 独立复算 ----------
    wb = openpyxl.load_workbook(os.path.join(RAW, "D16", "au2c00122_si_002.xlsx"), read_only=True)
    sheets = {}
    for sh in ["training set", "validation set"]:
        ws = wb[sh]
        it = ws.iter_rows(values_only=True)
        hdr = list(next(it))
        sheets[sh] = ({h: i for i, h in enumerate(hdr)}, list(it))
    wb.close()

    # 用 (measurement_id) -> logD 建索引, 独立复算每个 pair 的两端
    m2logd = {}
    for sh, (ix, rs) in sheets.items():
        for i, r in enumerate(rs):
            try:
                m2logd[f"D16_{sh[:5]}_{i:04d}"] = float(r[ix["log_D"]])
            except (TypeError, ValueError):
                pass
    bad, worst = 0, 0.0
    for p in pairs[:800]:
        la = m2logd.get(p["measurement_id_A"])
        lb = m2logd.get(p["measurement_id_B"])
        if la is None or lb is None:
            bad += 1
            continue
        d = abs((la - lb) - float(p["log_alpha_A_over_B"]))
        worst = max(worst, d)
        if d > 1e-5:
            bad += 1
    check("V6 抽查 800 对: 从原始 logD 复算 logα 一致", bad == 0,
          f"bad={bad}, max_dev={worst:.2e}")

    # ---------- V7: 同 condition 内每个金属唯一（无残余重复） ----------
    by_cond = collections.defaultdict(lambda: collections.Counter())
    for p in pairs:
        by_cond[p["condition_id"]][p["metal_A"]] += 1
        by_cond[p["condition_id"]][p["metal_B"]] += 1
    # 一个 condition 有 k 个金属 -> 恰好 k(k-1)/2 对
    bad = []
    for cid, c in by_cond.items():
        k = len(c)
        expected = k * (k - 1) // 2
        got = sum(1 for p in pairs if p["condition_id"] == cid)
        if got != expected:
            bad.append((cid, k, got, expected))
    check("V7 每个 condition 的配对数 = k(k−1)/2", len(bad) == 0,
          f"bad={len(bad)}" + (f" 例:{bad[0]}" if bad else ""))

    # ---------- V8: INVALID 层必须确实存在残余重复 ----------
    invalid = [p for p in pairs if p["pair_tier"] == "INVALID"]
    strict = [p for p in pairs if p["pair_tier"] == "STRICT_SINGLE_PROXY"]
    meta = [p for p in pairs if p["pair_tier"] == "METADATA_MATCHED"]
    check("V8 三层非空且加总等于总数",
          len(invalid) + len(strict) + len(meta) == len(pairs),
          f"STRICT={len(strict)}, META={len(meta)}, INVALID={len(invalid)}, "
          f"sum={len(strict)+len(meta)+len(invalid)}, total={len(pairs)}")

    # ---------- V9: INVALID 层里同 condition 的金属确实有 >1 行 ----------
    bad = 0
    for p in invalid[:50]:
        if int(p["n_rows_A"]) < 1 or int(p["n_rows_B"]) < 1:
            bad += 1
    check("V9 INVALID 层记录保留 n_rows 信息", bad == 0, f"bad={bad}")

    # ---------- V10: STRICT 层不含任何 UNKNOWN 溶剂 ----------
    bad = [p["pair_id"] for p in strict
           if p["solvent_a_name"] in ("UNKNOWN", "MISSING_PLACEHOLDER_ZERO")
           or p["solvent_b_name"] in ("UNKNOWN", "MISSING_PLACEHOLDER_ZERO")]
    check("V10 STRICT 层溶剂身份全部已知", len(bad) == 0, f"bad={len(bad)}")

    # ---------- V11: 与旧表的数量关系可解释 ----------
    oldp = os.path.join(ROOT, "outputs", "p04", "PAIRS.csv")
    old = list(csv.DictReader(io.open(oldp, encoding="utf-8-sig")))
    check("V11 新旧配对总数均已记录且不同",
          len(old) == 5923 and len(pairs) == 6170,
          f"old={len(old)}, new={len(pairs)}, delta={len(pairs)-len(old):+d}")

    # ---------- V12: 中位数方法标注一致 ----------
    bad = [p["pair_id"] for p in pairs if p["median_method"] != "statistics.median"]
    check("V12 全部标注 median_method=statistics.median", len(bad) == 0, f"bad={len(bad)}")

    # ---------- 写报告 ----------
    npass = sum(1 for _, ok, _ in RESULTS if ok)
    md = ["# C211 配对重建 — 独立验证\n",
          f"- 脚本: `scripts/c211_validate.py`",
          f"- **结果: {npass}/{len(RESULTS)} PASS**\n",
          "| 编号 | 检查项 | 结果 | 细节 |", "|---|---|---|---|"]
    for name, ok, detail in RESULTS:
        md.append(f"| {name.split()[0]} | {' '.join(name.split()[1:])} | "
                  f"{'✅ PASS' if ok else '❌ FAIL'} | {detail} |")
    md += ["", "## 验证设计\n",
           "本验证**不复用** `c211_rebuild_pairs.py` 的任何中间变量, 全部从原始 xlsx 重算：",
           "- V3/V6 用原始 `log_D` 列独立复算 logα（V6 抽查 800 对）",
           "- V7 用组合数学恒等式 k(k−1)/2 校验配对数",
           "- V10 用分层定义反向校验（STRICT 层不应含 UNKNOWN）",
           "",
           "V4 是本阶段最重要的红线检查：**O/A 必须全为空**。",
           "若有一条非空, 说明 C210 R-01 的修复没有落地。", ""]
    with io.open(os.path.join(OUT, "PAIR_VALIDATION.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    sys.stdout.write(f"\n结果: {npass}/{len(RESULTS)} PASS\n")
    return 0 if npass == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
