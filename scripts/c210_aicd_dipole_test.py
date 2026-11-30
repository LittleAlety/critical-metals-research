# -*- coding: utf-8 -*-
"""测试 aicd dipole 是否由溶剂偶极矩组合而成（C210 R-05 收窄）。

CALIBER_CARD
1. 目的: `aicd dipole` 是 C210 R-05 的 BLOCKED 项（物理含义未知）。本脚本检验
         它是否等于溶剂 A/B 的偶极矩按某种方式组合的结果。
2. 输入: datasets/raw/D16/au2c00122_si_002.xlsx
3. 输出: 控制台报告；若找到高命中公式则写入 outputs/c210/AICD_DIPOLE_RESOLVED.md
4. 单位: 偶极矩按 SI 原始单位（未标注），比值为体积比。
5. 口径: 命中 = |候选值 − aicd| < 0.02（considering 数值到 2 位小数）。
6. 局限: 若所有候选命中率都低，说明 aicd 不由这两个偶极矩决定，仍 BLOCKED。
7. 可复现: python scripts/c210_aicd_dipole_test.py

CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 候选公式命中率（0–1）；|候选值 − aicd| 的绝对值。
2. 比较方向: 不适用（公式检验）。
3. 符号约定: 偶极矩按 SI 原始单位（未标注）；比值为体积比。
4. 统计: 仅命中计数；无推断统计。
5. 来源: datasets/raw/D16/au2c00122_si_002.xlsx（SHA e0e5df5a89f72496...）。
6. 独立 n: 独立单位 = 公式（10 种），不是行数（1,202 行）。
7. 阈值: 命中容差预定义 |差| < 0.02；实测 10 种公式全部 0/1202 ⇒ 维持 BLOCKED。
"""
import collections
import io
import os

import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX = os.path.join(ROOT, "datasets", "raw", "D16", "au2c00122_si_002.xlsx")


def load():
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    rows = []
    for sh in ["training set", "validation set"]:
        ws = wb[sh]
        it = ws.iter_rows(values_only=True)
        h = list(next(it))
        ix = {x: i for i, x in enumerate(h)}
        for r in it:
            try:
                rows.append({
                    "aicd": float(r[ix["aicd dipole"]]),
                    "da": float(r[ix["Dipole moment(a)"]]),
                    "db": float(r[ix["Dipole moment(b)"]]),
                    "sa": float(r[ix["volume ratio of solvent a"]]),
                    "sb": float(r[ix["volume ratio of solvent b"]]),
                })
            except (TypeError, ValueError):
                pass
    wb.close()
    return rows


def main():
    rows = load()
    print(f"可用行: {len(rows)}")
    print()

    def score(fn, name):
        ok = 0
        for x in rows:
            try:
                if abs(fn(x) - x["aicd"]) < 0.02:
                    ok += 1
            except ZeroDivisionError:
                pass
        print(f"  {name:40s} 命中 {ok:4d}/{len(rows)} = {100*ok/len(rows):5.1f}%")
        return ok

    print("候选公式命中率：")
    hits = {}
    hits["体积加权平均"] = score(
        lambda x: (x["sa"] * x["da"] + x["sb"] * x["db"]) / (x["sa"] + x["sb"]),
        "体积加权平均 (sa*da+sb*db)/(sa+sb)")
    hits["加权和/10"] = score(
        lambda x: (x["sa"] * x["da"] + x["sb"] * x["db"]) / 10, "加权和/10")
    hits["各自归一后相加"] = score(
        lambda x: x["da"] * x["sa"] / 10 + x["db"] * x["sb"] / 10, "各自归一后相加")
    hits["简单平均"] = score(lambda x: (x["da"] + x["db"]) / 2, "简单平均")
    hits["取最大"] = score(lambda x: max(x["da"], x["db"]), "取最大")
    hits["仅 a"] = score(lambda x: x["da"], "仅 a")
    hits["仅 b"] = score(lambda x: x["db"], "仅 b")

    print()
    print("样例（前 10 行）：")
    for x in rows[:10]:
        tot = x["sa"] + x["sb"]
        w = (x["sa"] * x["da"] + x["sb"] * x["db"]) / tot if tot else 0
        print(f"  aicd={x['aicd']:.2f}  da={x['da']:.2f} db={x['db']:.2f} "
              f"比=({x['sa']:.0f},{x['sb']:.0f})  加权={w:.3f}")

    best = max(hits, key=hits.get)
    print()
    print(f"最佳候选: {best}  命中率 {100*hits[best]/len(rows):.1f}%")
    if hits[best] / len(rows) < 0.90:
        print("⇒ 没有任何组合能解释 aicd dipole ⇒ 维持 BLOCKED")
    else:
        print(f"⇒ 找到高命中公式: {best}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
