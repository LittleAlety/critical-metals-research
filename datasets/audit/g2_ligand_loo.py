#!/usr/bin/env python3
# G2-② 阶段 2：留一配体的样本外预测检验（比相关性更严格）
#
# 问题：能不能「只凭留出配体的结构」，预测它对某金属对的 ΔlogD？
# 方法：对每个留出配体 j，找结构最相近的 k 个训练配体，用它们的 ΔlogD 加权均值作预测。
# 基线：用全体训练配体的均值作预测（这是「结构无用」的零模型）。
# 判定：只有当结构模型显著优于基线（MAE 下降），才可说「结构可转化」。
#
# 依赖：numpy + stdlib

import os
import sys
import collections
import statistics
from itertools import combinations

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

PAIRS = [(59, 60, "Pr/Nd"), (65, 66, "Tb/Dy"), (60, 66, "Nd/Dy"),
         (68, 67, "Er/Ho"), (57, 58, "La/Ce"), (60, 65, "Nd/Tb"),
         (63, 64, "Eu/Gd"), (64, 65, "Gd/Tb")]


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
                fp=tuple(r[0:2048]), lig=r[I["ligand c.c./mM"]],
                acid=r[I["acid c.c./M"]], T=r[I["temperature"]],
                ra=r[I["volume ratio of solvent a"]], rb=r[I["volume ratio of solvent b"]],
                logD=float(r[I["log_D"]]), ref=r[I["reference"]],
                el=r[I["Atomic Number_metal "]]))
    return rows


def main():
    rows = load()
    fp2rows = collections.defaultdict(list)
    for r in rows:
        fp2rows[r["fp"]].append(r)
    ligs = list(fp2rows.keys())
    X = np.array(ligs, dtype=np.float64)

    # 每个配体的 (14 金属) 剖面：在同一键内取均值，再跨键取均值
    def lig_delta(fp, a, b):
        ds = []
        perkey = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in fp2rows[fp]:
            k = (r["ref"], r["lig"], r["acid"], r["T"], r["ra"], r["rb"])
            perkey[k][r["el"]].append(r["logD"])
        for k, prof in perkey.items():
            if a in prof and b in prof:
                ds.append(statistics.mean(prof[a]) - statistics.mean(prof[b]))
        return statistics.mean(ds) if ds else None

    # Tanimoto 矩阵（93x93）
    print("computing Tanimoto matrix (93x93)...")
    n = len(ligs)
    S = np.zeros((n, n))
    sums = X.sum(axis=1)
    D = np.dot(X, X.T)
    for i in range(n):
        for j in range(i, n):
            u = sums[i] + sums[j] - D[i, j]
            t = D[i, j] / u if u > 0 else 0.0
            S[i, j] = S[j, i] = t
    off = S[~np.eye(n, dtype=bool)]
    print(f"Tanimoto off-diag: mean={off.mean():.3f} median={np.median(off):.3f} "
          f"min={off.min():.3f} max={off.max():.3f}")
    for thr in (0.35, 0.5, 0.7):
        print(f"  pairs with T>={thr}: {(off>=thr).sum()}/{len(off)} = {(off>=thr).mean():.1%}")

    print(f"\n=== 留一配体样本外预测（LOO），k=近邻数 ===")
    print("基线 = 用训练集全体均值预测；结构模型 = 用 k 个最相似训练配体的加权均值")
    print("只有 MAE 显著低于基线（改善 >10%），才可说「结构可转化」\n")
    print(f"{'pair':8} {'n_lig':>5} {'k':>3} {'MAE_struct':>11} {'MAE_base':>10} {'改善':>8}  判定")
    summary = {}
    for a, b, name in PAIRS:
        vals = {}
        for i, fp in enumerate(ligs):
            d = lig_delta(fp, a, b)
            if d is not None:
                vals[i] = d
        if len(vals) < 10:
            print(f"{name:8} 可用配体 {len(vals)}，跳过")
            continue
        idxs = np.array(sorted(vals))
        y = np.array([vals[i] for i in idxs])
        best = None
        for k in (1, 3, 5):
            err_s, err_b = [], []
            for pos in range(len(idxs)):
                tr = np.delete(np.arange(len(idxs)), pos)
                y_tr = y[tr]
                # 基线
                err_b.append(abs(y[pos] - y_tr.mean()))
                # 结构：取 k 个最相似
                sims = S[idxs[pos], idxs[tr]]
                order = np.argsort(-sims)[:k]
                w = sims[order]
                if w.sum() <= 0:
                    pred = y_tr.mean()
                else:
                    pred = float(np.dot(w, y_tr[order]) / w.sum())
                err_s.append(abs(y[pos] - pred))
            mae_s, mae_b = statistics.mean(err_s), statistics.mean(err_b)
            imp = (mae_b - mae_s) / mae_b if mae_b else 0
            if best is None or mae_s < best[1]:
                best = (k, mae_s, mae_b, imp)
        k, mae_s, mae_b, imp = best
        verdict = "结构可转化" if imp > 0.10 else "结构不可转化"
        summary[name] = (imp, k, mae_s, mae_b)
        print(f"{name:8} {len(vals):5} {k:3} {mae_s:11.4f} {mae_b:10.4f} {imp:+7.1%}  {verdict}")

    print("\n=== 判定 ===")
    good = [k for k, (imp, *_ ) in summary.items() if imp > 0.10]
    print(f"结构可转化（改善>10%）: {good if good else '无'}")
    if not good:
        print("\n**结论：仅凭配体 ECFP 结构，无法在样本外预测 ΔlogD。**")
        print("这与 G1 的 C2（配体与条件共线）不矛盾：共线性是「无法分解方差」，")
        print("而这里是更强的负面结论——「即使不分解，结构本身也不含可用的选择性信息」。")
        print("但注意：本检验的因变量是「配体在该数据中已记录的多条件平均 ΔlogD」，")
        print("若某配体只有一个条件，其 ΔlogD 本身含条件噪声，这是本检验的天花板。")

    # 报告近邻是否真的「结构相近」
    print("\n=== 近邻质量检查（k=1 时最近邻的 Tanimoto）===")
    for a, b, name in PAIRS[:3]:
        vals = {}
        for i, fp in enumerate(ligs):
            d = lig_delta(fp, a, b)
            if d is not None:
                vals[i] = d
        if len(vals) < 5:
            continue
        idxs = np.array(sorted(vals))
        nn = []
        for pos in range(len(idxs)):
            tr = np.delete(np.arange(len(idxs)), pos)
            sims = S[idxs[pos], idxs[tr]]
            nn.append(sims.max())
        print(f"{name:8} 最近邻 Tanimoto: mean={statistics.mean(nn):.3f} "
              f"median={statistics.median(nn):.3f} min={min(nn):.3f}")


if __name__ == "__main__":
    main()
