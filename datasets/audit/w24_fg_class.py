#!/usr/bin/env python3
# W24 用 RDKit 官能团描述符给 R06 的 93 个配体分类，检验「配体类别 → 方向」
#
# ## 口径卡
# 1. 量      ：D / logD；ΔlogD = mean(logD_A) − mean(logD_B)（同一严格条件键内）
# 2. 比较方向：ΔlogD > 0.02 ⇒ A 优先（D_A 更大）；< −0.02 ⇒ B 优先
# 3. 符号约定：logD 是 log10(D)，D 越大越好萃取。无反向。
# 4. 统计    ：类别内方向一致率 vs 随机类别对照；不做多重校正（探索性）
# 5. 来源    ：R06（D16），单一来源，45 篇文献
# 6. 独立 n  ：93 个配体；但每个 (ref, ligand, 条件键) 才是一个观测 ⇒ 按键算
# 7. 阈值    ：ΔlogD 阈值 0.02（沿用 G2–G5 口径）；类别归属按「最大官能团计数」
#
# 动机：
#   之前用 `ref`（论文）当「配体类别」代理，被 REV-10 指出不是真的类别。
#   R06 的 xlsx 里有 RDKit 的 fr_* 官能团计数 —— 那才是化学意义的分类。
#
#   用 fr_phos_acid / fr_phos_ester / fr_COO / fr_amide / fr_quatN / fr_ether 等
#   给每个配体定一个「给体类别」，再检验：
#     Q1 各类别的配体数分布
#     Q2 不同类别的 Nd/Dy 方向是否不同
#     Q3 C2 是否支持 H_O（给体类型 → 序型）
#
# 依赖：numpy + openpyxl + stdlib

import os
import collections
import statistics

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

PAIRS = [(60, 66, "Nd/Dy"), (57, 58, "La/Ce"), (59, 60, "Pr/Nd"), (64, 65, "Gd/Tb")]

# 用于分类的官能团列（RDKit）
FG_COLS = [
    "fr_phos_acid", "fr_phos_ester", "fr_COO", "fr_COO2", "fr_amide",
    "fr_quatN", "fr_NH0", "fr_NH1", "fr_NH2", "fr_ester", "fr_ether",
    "fr_ketone", "fr_pyridine", "fr_sulfonamd", "fr_sulfone", "fr_thiophene",
]


def load():
    import openpyxl
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    rows = []
    for sheet in ["training set", "validation set"]:
        ws = wb[sheet]
        it = ws.iter_rows(values_only=True)
        hdr = list(next(it))
        I = {h: i for i, h in enumerate(hdr) if h}
        for r in it:
            if r[I["log_D"]] is None:
                continue
            d = dict(
                fp=tuple(r[0:2048]), lig=r[I["ligand c.c./mM"]],
                acid=r[I["acid c.c./M"]], T=r[I["temperature"]],
                ra=r[I["volume ratio of solvent a"]], rb=r[I["volume ratio of solvent b"]],
                logD=float(r[I["log_D"]]), ref=r[I["reference"]],
                el=r[I["Atomic Number_metal "]])
            for c in FG_COLS:
                v = r[I[c]] if c in I else 0
                try:
                    d[c] = float(v) if v is not None else 0.0
                except (TypeError, ValueError):
                    d[c] = 0.0
            rows.append(d)
    return rows


def classify(fg):
    """按官能团计数给配体定一个类别。优先级：含磷 > 羧酸 > 胺 > 酰胺 > 醚/其他"""
    if fg.get("fr_phos_acid", 0) > 0 and fg.get("fr_phos_ester", 0) > 0:
        return "P-酸+酯(如 HDEHP/EHEHPA)"
    if fg.get("fr_phos_acid", 0) > 0:
        return "P-酸"
    if fg.get("fr_phos_ester", 0) > 0:
        return "P-酯(如 TBP)"
    if fg.get("fr_quatN", 0) > 0:
        return "季铵(阴离子交换)"
    if fg.get("fr_COO", 0) > 0 or fg.get("fr_COO2", 0) > 0:
        return "羧酸"
    if fg.get("fr_amide", 0) > 0:
        return "酰胺"
    if fg.get("fr_sulfone", 0) > 0 or fg.get("fr_sulfonamd", 0) > 0:
        return "含硫"
    if fg.get("fr_ether", 0) > 0:
        return "醚/其他中性"
    return "其他"


def main():
    rows = load()
    print("=" * 92)
    print("W24 用 RDKit 官能团给 R06 的配体分类")
    print("=" * 92)

    # 每个 fp 的官能团（同一 fp 应相同，取第一个）
    fp_fg = {}
    for r in rows:
        if r["fp"] not in fp_fg:
            fp_fg[r["fp"]] = {c: r[c] for c in FG_COLS}
    cls = {fp: classify(fg) for fp, fg in fp_fg.items()}

    print(f"配体数: {len(fp_fg)}")
    print("\n=== 类别分布 ===")
    cnt = collections.Counter(cls.values())
    for k, v in cnt.most_common():
        print(f"  {k:28} {v:3} 个配体")

    print("\n=== 各类别的官能团特征（中位计数） ===")
    print(f"{'类别':28}{'phos_acid':>10}{'phos_ester':>11}{'COO':>6}{'amide':>7}{'quatN':>7}")
    print("-" * 74)
    for k in cnt:
        fps = [fp for fp, c in cls.items() if c == k]
        med = {c: statistics.median([fp_fg[fp][c] for fp in fps]) for c in
               ["fr_phos_acid", "fr_phos_ester", "fr_COO", "fr_amide", "fr_quatN"]}
        print(f"{k:28}{med['fr_phos_acid']:10.0f}{med['fr_phos_ester']:11.0f}"
              f"{med['fr_COO']:6.0f}{med['fr_amide']:7.0f}{med['fr_quatN']:7.0f}")

    # ---- 按类别看方向 ----
    print("\n" + "=" * 92)
    print("各类别下的 ΔlogD 方向")
    print("=" * 92)
    for a, b, nm in PAIRS:
        pk = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in rows:
            k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
            pk[k][r["el"]].append(r["logD"])
        bycls = collections.defaultdict(list)
        for k, p in pk.items():
            if a in p and b in p:
                d = statistics.mean(p[a]) - statistics.mean(p[b])
                bycls[cls[k[1]]].append(d)
        print(f"\n### {nm}")
        print(f"{'类别':28}{'n键':>5}{'Δ中位':>9}{'正/负':>8}  方向")
        print("-" * 62)
        for k in sorted(bycls, key=lambda x: -len(bycls[x])):
            v = bycls[k]
            if len(v) < 3:
                continue
            pos = sum(1 for x in v if x > 0.02)
            neg = sum(1 for x in v if x < -0.02)
            med = statistics.median(v)
            if pos > 0 and neg == 0:
                dr = "**全 +**"
            elif neg > 0 and pos == 0:
                dr = "**全 −**"
            elif pos > 0 and neg > 0:
                dr = f"混合（{pos}/{neg}）"
            else:
                dr = "无"
            print(f"{k:28}{len(v):5}{med:+9.3f}{f'{pos}/{neg}':>8}  {dr}")

    print("\n" + "=" * 92)
    print("判读")
    print("=" * 92)
    print("  若不同类别给出不同方向 ⇒ 支持「配体类别（给体类型）影响方向」")
    print("  若所有类别同向 ⇒ 支持「方向近似普适」（H_O 的「同类给体数同序」）")
    print()
    print("⚠ 局限：")
    print("  1. **官能团分类是粗的**：同一类别内给体数仍可能不同（如 P-酸+酯 类含 HDEHP 与 EHEHPA）。")
    print("  2. **配体浓度未纳入分类**（0.024 M vs 1 M 可能改变络合物组成）。")
    print("  3. 部分配体的 fr_* 全为 0（可能是 RDKit 未识别的结构）⇒ 归入「其他」。")
    print("  4. 未做显著性检验，只有描述统计。")
    print("  5. **未按 ref 聚类** ⇒ 同一论文的多个观测不独立。")


if __name__ == "__main__":
    main()
