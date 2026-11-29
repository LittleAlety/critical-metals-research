#!/usr/bin/env python3
# W23 R06 内「控制条件下换配体」——直接检验结构是否影响方向
#
# 上一轮（W22）发现：R06 没有「同配体同论文、只换溶剂」的子集（0/110），
# 所以溶剂效应无法与论文效应分离。
#
# 但 R06 有 **28 个「同 ref + 同酸度 + 同温度、≥2 个不同配体」的组**。
# 这是 R06 内唯一能做的「控制条件下换配体」设计——**直接检验结构是否影响方向**。
#
# 逻辑：
#   若「结构不影响方向」⇒ 同一组内不同配体的 ΔlogD 应该几乎相同（差异在噪声内）
#   若「结构影响方向」 ⇒ 组内不同配体的 ΔlogD 应显著不同
#
# 注意：这里只能测「ΔlogD 的散布」，不能测「方向的符号」——
#   因为组内配体数通常 2–4 个，符号分析功效太低。
#   **⇒ 本文件测的是「结构对 ΔlogD 幅度的影响」，不是「对方向的影响」。**
#
# 依赖：openpyxl + stdlib

import os
import collections
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

PAIRS = [(60, 66, "Nd/Dy"), (57, 58, "La/Ce"), (59, 60, "Pr/Nd"), (64, 65, "Gd/Tb")]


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
            rows.append(dict(
                fp=tuple(r[0:2048]), ref=r[I["reference"]],
                acid=r[I["acid c.c./M"]], T=r[I["temperature"]],
                ra=r[I["volume ratio of solvent a"]], rb=r[I["volume ratio of solvent b"]],
                logD=float(r[I["log_D"]]), el=r[I["Atomic Number_metal "]]))
    return rows


def main():
    rows = load()
    print("=" * 92)
    print("W23 R06 内「控制条件下换配体」：结构是否影响 ΔlogD？")
    print("=" * 92)
    print("分组：同 ref + 同酸度 + 同温度 + 同相比 + 同溶剂，≥2 个不同配体")
    print("⚠ 测的是「ΔlogD 的散布」，不是「方向的符号」（组内配体太少，符号功效不足）\n")

    for a, b, nm in PAIRS:
        # 每 (ref, acid, T, ra, rb, fp) 的 ΔlogD
        cell = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in rows:
            k = (r["ref"], r["acid"], r["T"], r["ra"], r["rb"])
            cell[k][r["fp"]].append(None)  # 占位
        # 重算：按 ref/acid/T/ra/rb 分组，组内按 fp 分，取每 fp 的 Δ
        bygk = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))
        for r in rows:
            gk = (r["ref"], r["acid"], r["T"], r["ra"], r["rb"])
            bygk[gk][r["fp"]][r["el"]].append(r["logD"])

        groups = []
        for gk, fpmap in bygk.items():
            deltas = {}
            for fp, elmap in fpmap.items():
                if a in elmap and b in elmap:
                    d = statistics.mean(elmap[a]) - statistics.mean(elmap[b])
                    deltas[fp] = d
            if len(deltas) >= 2:
                groups.append(deltas)

        if not groups:
            print(f"### {nm}: 没有符合条件的组")
            continue

        # 每组的组内散布（max-min）
        spreads = []
        for d in groups:
            v = list(d.values())
            spreads.append(max(v) - min(v))

        print(f"### {nm}: {len(groups)} 个可用组")
        print(f"  组内 ΔlogD 散布（max−min）：中位 {statistics.median(spreads):.3f}，"
              f"范围 {min(spreads):.3f}–{max(spreads):.3f}")
        print(f"  组内配体数：{dict(collections.Counter(len(g) for g in groups))}")
        # 对照：随机抽同样多配体的散布
        import random
        rng = random.Random(20261129)
        all_deltas = []
        for gk, fpmap in bygk.items():
            for fp, elmap in fpmap.items():
                if a in elmap and b in elmap:
                    all_deltas.append(statistics.mean(elmap[a]) - statistics.mean(elmap[b]))
        rand_spreads = []
        for _ in range(2000):
            n = rng.choice([len(g) for g in groups])
            if n > len(all_deltas):
                continue
            v = rng.sample(all_deltas, n)
            rand_spreads.append(max(v) - min(v))
        print(f"  随机抽同样大小的散布：中位 {statistics.median(rand_spreads):.3f}")
        ratio = statistics.median(spreads) / statistics.median(rand_spreads) if rand_spreads else float("nan")
        print(f"  **组内散布 / 随机散布 = {ratio:.2f}**")
        medsp = statistics.median(spreads)
        if ratio < 0.7:
            print(f"  ⇒ 组内散布是随机的 {ratio:.2f} 倍（**小于随机**），")
            print(f"     但绝对量 {medsp:.2f} log 单位 **远大于零**（≈ {10**medsp:.1f} 倍的 D 比）")
            print(f"     ⇒ **换配体确实改变 ΔlogD，只是幅度小于随机配体对**")
        elif ratio > 1.3:
            print(f"  ⇒ 组内散布是随机的 {ratio:.2f} 倍（**大于随机**）⇒ 结构影响明显")
        else:
            print(f"  ⇒ 组内散布 {medsp:.2f} log 单位，与随机相当（{ratio:.2f}×）⇒ 结构效应与随机变异量级相同")
        print()

    print("=" * 92)
    print("判读说明")
    print("=" * 92)
    print("  比值 <0.7：同一论文同一条件下的不同配体，ΔlogD 比随机配体更接近")
    print("             ⇒ 该条件下「换配体」不改变 ΔlogD ⇒ 结构影响有限")
    print("  比值 >1.3：同条件下的配体差异大于随机 ⇒ 结构影响明显")
    print()
    print("⚠ 局限：")
    print("  1. **组内配体数通常 2–4**，散布估计很不稳。")
    print("  2. 只测 ΔlogD 的幅度，**不测方向符号**——后者功效更低。")
    print("  3. 「同论文」不等于「同条件」：酸度/T/相比相同，但配体浓度可能不同（未纳入分组）。")
    print("  4. 随机对照未匹配配体多样性，只是粗基线。")
    print("  5. 未做显著性检验（只有点估计比值）。")


if __name__ == "__main__":
    main()
