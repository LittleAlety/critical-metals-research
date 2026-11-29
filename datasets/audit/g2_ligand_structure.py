#!/usr/bin/env python3
# G2-② 配体维度可转化性检验
# 目标：只用配体结构（R06 表中已有的 2048 位 ECFP）预测某金属对的 ΔlogD 方向/量级。
# 这是绕开 C2「配体与条件完全共线」的唯一可行路径：
#   共线性使得「配体 vs 条件」的方差无法分解，但若把「配体结构」当自变量、
#   「ΔlogD」当因变量，则不需要分解——直接问"结构能不能预测选择性"。
# 依赖：numpy + stdlib（无 rdkit / scipy / sklearn）
# 用法：<bundled python> g2_ligand_structure.py

import os
import sys
import csv
import ast
import collections
import statistics

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

AN = {57: "La", 58: "Ce", 59: "Pr", 60: "Nd", 62: "Sm", 63: "Eu", 64: "Gd",
      65: "Tb", 66: "Dy", 67: "Ho", 68: "Er", 69: "Tm", 70: "Yb", 71: "Lu"}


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
            fp = tuple(r[0:2048])
            rows.append(dict(
                fp=fp,
                lig=r[I["ligand c.c./mM"]],
                acid=r[I["acid c.c./M"]],
                T=r[I["temperature"]],
                ra=r[I["volume ratio of solvent a"]],
                rb=r[I["volume ratio of solvent b"]],
                logD=float(r[I["log_D"]]),
                ref=r[I["reference"]],
                el=r[I["Atomic Number_metal "]],
            ))
    return rows


def main():
    rows = load()
    print(f"rows loaded: {len(rows)}")

    # ---- 1. 配体指纹矩阵 ----
    # 用 2048 位 ECFP 去重得到配体身份
    fp2ids = collections.defaultdict(list)
    for r in rows:
        fp2ids[r["fp"]].append(r)
    ligs = list(fp2ids.keys())
    print(f"distinct ligands (ECFP 2048-bit): {len(ligs)}")

    X = np.array(ligs, dtype=np.float64)   # (n_lig, 2048)
    print(f"fingerprint matrix: {X.shape}, density={X.mean():.4f}")

    # ---- 2. 每个配体计算它在各「14 金属齐全键」上的 ΔlogD ----
    # 目标对（G1 里出现过的）
    PAIRS = [(59, 60, "Pr/Nd"), (65, 66, "Tb/Dy"), (60, 66, "Nd/Dy"),
             (68, 67, "Er/Ho"), (57, 58, "La/Ce"), (60, 65, "Nd/Tb")]
    # 按 (配体指纹, ref, 条件) 聚合，取同键同金属均值
    keyf = lambda r: (r["fp"], r["ref"], r["lig"], r["acid"], r["T"], r["ra"], r["rb"])
    perkey = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        perkey[keyf(r)][r["el"]].append(r["logD"])
    # 每个配体在每个键上的 14 维剖面
    lig_profiles = collections.defaultdict(dict)   # fp -> key -> {el: mean}
    for k, prof in perkey.items():
        fp = k[0]
        lig_profiles[fp][k] = {el: statistics.mean(v) for el, v in prof.items()}

    # ---- 3. 核心检验：配体结构距离 vs 选择性差异 ----
    # 对每个目标对，构造 (配体 A, 配体 B, 结构相似度, ΔlogD_A - ΔlogD_B) 的样本对
    # 若结构相似度能预测选择性差异，则「配体结构 -> 选择性」可转化。
    from itertools import combinations

    def tanimoto(i, j):
        a, b = X[i], X[j]
        inter = float(np.dot(a, b))
        union = float(a.sum() + b.sum() - inter)
        return inter / union if union > 0 else 0.0

    print("\n=== 核心检验：配体结构相似度(Tanimoto) vs 选择性差异 ===")
    print("逻辑：若两个配体结构相近，它们对同一金属对的 ΔlogD 应相近（正值相关）。")
    print("若相关性缺失或为负，则「结构 -> 选择性」不可转化。\n")

    results = {}
    for a, b, name in PAIRS:
        # 每个配体的对该金属对的 ΔlogD（在其所有含双金属的键上取均值）
        lig_delta = {}
        for li, fp in enumerate(ligs):
            ds = []
            for k, prof in lig_profiles[fp].items():
                if a in prof and b in prof:
                    ds.append(prof[a] - prof[b])
            if ds:
                lig_delta[li] = statistics.mean(ds)
        if len(lig_delta) < 6:
            print(f"{name:8} 可用配体 {len(lig_delta)} 个，样本太少跳过")
            continue

        idxs = sorted(lig_delta)
        sims, difs = [], []
        for i, j in combinations(idxs, 2):
            sims.append(tanimoto(i, j))
            difs.append(abs(lig_delta[i] - lig_delta[j]))
        sims = np.array(sims)
        difs = np.array(difs)
        if len(sims) < 10:
            print(f"{name:8} 配体对 {len(sims)} 组，样本太少跳过")
            continue

        # Spearman（自己实现，避免依赖 scipy）
        def rank(v):
            order = np.argsort(v, kind="mergesort")
            r = np.empty(len(v))
            i = 0
            while i < len(v):
                j = i
                while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                    j += 1
                r[order[i:j + 1]] = (i + j) / 2.0 + 1
                i = j + 1
            return r
        rs = rank(sims)
        rd = rank(difs)
        # 预期：相似度高 -> 差异小 => 负相关
        rho = float(np.corrcoef(rs, rd)[0, 1])
        results[name] = (rho, len(lig_delta), len(sims))
        verdict = "结构可预测选择性（负相关，符合预期）" if rho < -0.3 else "结构不能预测选择性"
        print(f"{name:8} 配体={len(lig_delta):2} 对={len(sims):4} "
              f"Spearman(相似度, |Δ选择性|) = {rho:+.3f}   → {verdict}")

    # ---- 4. 配体家族聚类（纯 numpy，层次聚类近似：按 Tanimoto 连边）----
    print("\n=== 配体结构家族（Tanimoto >= 0.35 连通分量，无 rdkit）===")
    n = len(ligs)
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x, y):
        rx, ry = find(x), find(y)
        if rx != ry:
            parent[rx] = ry

    # 只对出现过的配体两两比较（93 个，可控）
    edges = 0
    for i in range(n):
        for j in range(i + 1, n):
            if tanimoto(i, j) >= 0.35:
                union(i, j)
                edges += 1
    fams = collections.defaultdict(list)
    for i in range(n):
        fams[find(i)].append(i)
    sizes = sorted((len(v) for v in fams.values()), reverse=True)
    print(f"边数(Tanimoto>=0.35): {edges}")
    print(f"家族数: {len(fams)}   最大 {sizes[:8]}")

    # ---- 5. 结论 ----
    print("\n=== 判定 ===")
    good = [k for k, (rho, _, _) in results.items() if rho < -0.3]
    bad = [k for k, (rho, _, _) in results.items() if rho >= -0.3]
    print(f"结构可预测选择性的对: {good if good else '无'}")
    print(f"结构不可预测的对:     {bad if bad else '无'}")
    print("\n注：这是相关性检验，不是因果。即使有负相关，也需留出配体做样本外验证才算转化成功。")


if __name__ == "__main__":
    main()
