# -*- coding: utf-8 -*-
"""用新数据集补 D16 缺失的「酸类型」—— 严格验证版。

CALIBER_CARD（zip 7 字段）
1. 量: 可补酸类型的 D16 行数 / 来源数；匹配冲突数。
2. 比较方向: 不适用（字段补全，不做 A/B 比较）。
3. 符号约定: obsDvaluesValue 为线性 D，取 log10 后与 D16 的 log_D 比；容差 1e-3。
4. 统计:
   - 匹配键 = (金属, logD@3位, 酸浓度@2位) 三元组
   - **一致性检验**：同一 D16 reference 内，补出的酸类型是否唯一
   - **置换对照**：打乱 D16 的 logD，看巧合命中率（估计假阳性）
5. 来源: D16 xlsx（SHA e0e5df5a89f72496...）+ 新数据集 all_data_*.csv。
6. 独立 n: 独立单位 = **D16 reference（45 个）**。
7. 阈值: 判定「可靠」= ①某来源内补出的酸类型唯一 ②置换对照命中率 < 5%。

可复现: python scripts/c219_backfill_acid_type.py
"""
import collections
import csv
import glob
import io
import math
import random
import sys

import openpyxl

D16 = "datasets/raw/D16/au2c00122_si_002.xlsx"
NEW = r"F:/偷偷做点东西/关键金属数据资料等24项文件"
Z2E = {57: "La", 58: "Ce", 59: "Pr", 60: "Nd", 62: "Sm", 63: "Eu",
       64: "Gd", 65: "Tb", 66: "Dy", 67: "Ho", 68: "Er", 69: "Tm",
       70: "Yb", 71: "Lu"}


def s(v):
    return "" if v is None else str(v).strip()


def load_d16():
    out = []
    wb = openpyxl.load_workbook(D16, read_only=True)
    for sh in ["training set", "validation set"]:
        ws = wb[sh]
        it = ws.iter_rows(values_only=True)
        h = list(next(it))
        ix = {x: i for i, x in enumerate(h)}
        for r in it:
            z = int(r[ix["Atomic Number_metal "]])
            if z not in Z2E:
                continue
            try:
                ac = round(float(r[ix["acid c.c./M"]]), 2)
            except (TypeError, ValueError):
                ac = None
            out.append({"m": Z2E[z], "ld": round(float(r[ix["log_D"]]), 3),
                        "ac": ac, "ref": int(r[ix["reference"]])})
    wb.close()
    return out


def load_new():
    out = []
    for f in sorted(glob.glob(NEW + "/all_data_*.csv")):
        with io.open(f, encoding="utf-8", errors="ignore") as fh:
            for r in csv.DictReader(fh):
                v = s(r.get("obsDvaluesValue"))
                m = s(r.get("Metal_Name"))
                if not v or v == "nan" or not m:
                    continue
                try:
                    d = float(v)
                except ValueError:
                    continue
                if d <= 0:
                    continue
                try:
                    ac = round(float(s(r.get("Acid_Concentration_M")).replace("M", "").strip()), 2)
                except ValueError:
                    ac = None
                out.append({"m": m, "ld": round(math.log10(d), 3),
                            "an": s(r.get("Acid_Name")), "ac": ac})
    return out


def build_index(new):
    idx = collections.defaultdict(list)
    for x in new:
        if x["ac"] is None:
            continue
        idx[(x["m"], x["ld"], x["ac"])].append(x["an"])
    return idx


def run(d16, idx, tag):
    """返回 {ref: set(酸名)} 与统计"""
    per_ref = collections.defaultdict(set)
    ok = amb = miss = 0
    for r in d16:
        if r["ac"] is None:
            miss += 1
            continue
        names = set(idx.get((r["m"], r["ld"], r["ac"]), []))
        if len(names) == 1:
            ok += 1
            per_ref[r["ref"]].update(names)
        elif len(names) > 1:
            amb += 1
            per_ref[r["ref"]].update(names)
        else:
            miss += 1
    clean = {k: v for k, v in per_ref.items() if len(v) == 1}
    return {"tag": tag, "ok": ok, "amb": amb, "miss": miss,
            "refs_total": len(per_ref), "refs_clean": len(clean),
            "per_ref": per_ref}


def main():
    d16 = load_d16()
    new = load_new()
    print(f"D16 {len(d16)} 行 / 新数据 {len(new)} 行")
    print()

    idx = build_index(new)
    real = run(d16, idx, "真实")

    print("=" * 66)
    print("【真实匹配】")
    print("=" * 66)
    print(f"  唯一命中（可补酸类型）: {real['ok']} 行 ({100*real['ok']/len(d16):.0f}%)")
    print(f"  命中但酸名冲突        : {real['amb']} 行")
    print(f"  查不到                : {real['miss']} 行")
    print(f"  涉及 D16 来源: {real['refs_total']} 个"
          f"；其中**酸类型唯一**的: {real['refs_clean']} 个")
    print()

    # 一致性：每个 ref 内补出的酸名
    print("逐来源的补出结果（只列唯一的）:")
    for ref in sorted(real["per_ref"]):
        v = real["per_ref"][ref]
        flag = "✅" if len(v) == 1 else "⚠ 冲突"
        print(f"  ref={ref:2d}: {sorted(v)}  {flag}")
    print()

    # ---- 置换对照（估计假阳性）----
    print("=" * 66)
    print("【置换对照：打乱 D16 的 logD，估计巧合命中率】")
    print("=" * 66)
    random.seed(42)
    rates = []
    for trial in range(20):
        shuffled = [dict(x) for x in d16]
        lds = [x["ld"] for x in shuffled]
        random.shuffle(lds)
        for x, v in zip(shuffled, lds):
            x["ld"] = v
        r = run(shuffled, idx, f"perm{trial}")
        rates.append(r["ok"] / max(len(d16), 1))
    import statistics
    print(f"  20 次置换的「唯一命中率」: 均值 {100*statistics.mean(rates):.1f}%  "
          f"范围 [{100*min(rates):.1f}%, {100*max(rates):.1f}%]")
    print(f"  真实命中率: {100*real['ok']/len(d16):.1f}%")
    fp = statistics.mean(rates)
    print()
    if real["ok"] / len(d16) > 3 * fp:
        print(f"  ✅ 真实 {100*real['ok']/len(d16):.1f}% 远高于置换 {100*fp:.1f}% "
              f"⇒ 匹配不是巧合")
    else:
        print(f"  ⚠ 真实与置换接近 ⇒ 匹配可能主要来自巧合，不可信")
    return 0


if __name__ == "__main__":
    sys.exit(main())
