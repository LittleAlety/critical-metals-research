# -*- coding: utf-8 -*-
"""C223：在相同样本上检验 n_ether 的增量贡献与共线性来源。

CALIBER_CARD（zip 7 字段）
1. 量: 组内中心化 logD 残差；预测变量 = 14 个非 n_ether 描述符 vs 15 个（加 n_ether）。
2. 比较方向: 增量 R² 与偏 F；正值表示加入 n_ether 后解释力提高。
3. 符号约定: log10 D；不取绝对值、不反转。
4. 统计:
   - **同一批样本、同一个组键**（C222 主分析口径：结构单位 + 严格条件）
   - 模型 A = 14 个描述符（去掉 n_ether）；模型 B = A + n_ether
   - 报 **ΔR²**、**偏 F 检验**（DOI 聚类 CR1 稳健版）
   - **共线性诊断**：n_ether 对其余 14 个描述符的组内 R²（VIF 等价量）
   - **逐描述符 leave-one-out ΔR²**：看每个变量单独贡献多少
5. 来源: 修正合并工作簿「修正后数据」；SMILES 经 RDKit canonical 化。
6. 独立 n: 独立单位 = DOI；结构级观测不是独立样本。
7. 阈值: 偏 F 用 DOI 聚类稳健协方差；只在 ΔR²>0 且稳健 p<0.05 时称「有增量贡献」。

可复现: python scripts/c223_incremental_n_ether.py
"""
import collections
import csv
import io
import math
import os
import statistics
import sys

import numpy as np
import openpyxl
from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors

RDLogger.DisableLog("rdApp.*")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX = r"C:/Users/Little Alety/Downloads/稀土溶剂萃取数据_文献修正合并版.xlsx"
OUT = os.path.join(ROOT, "outputs", "c223")

LANTH = {"La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"}

SMARTS_AMIDE = Chem.MolFromSmarts("[NX3][CX3](=[OX1])")
SMARTS_ETHER = Chem.MolFromSmarts("[OD2]([#6])[#6]")
SMARTS_ESTER = Chem.MolFromSmarts("[CX3](=O)[OX2H0][#6]")
SMARTS_ANH = Chem.MolFromSmarts("[CX3](=O)[OX2][CX3](=O)")

NAMES = ["MolWt", "MolLogP", "TPSA", "NumHDonors", "NumHAcceptors",
         "NumRotatableBonds", "RingCount", "FractionCSP3", "nO", "nN",
         "nS", "nP", "nC", "fr_amide", "n_ether"]


def s(v):
    return "" if v is None else str(v).strip()


def desc(m):
    ether = 0
    if not (m.HasSubstructMatch(SMARTS_ESTER) or m.HasSubstructMatch(SMARTS_ANH)):
        ether = len(m.GetSubstructMatches(SMARTS_ETHER))
    return {
        "MolWt": Descriptors.MolWt(m), "MolLogP": Descriptors.MolLogP(m),
        "TPSA": Descriptors.TPSA(m), "NumHDonors": Descriptors.NumHDonors(m),
        "NumHAcceptors": Descriptors.NumHAcceptors(m),
        "NumRotatableBonds": Descriptors.NumRotatableBonds(m),
        "RingCount": Descriptors.RingCount(m),
        "FractionCSP3": Descriptors.FractionCSP3(m),
        "nO": sum(a.GetSymbol() == "O" for a in m.GetAtoms()),
        "nN": sum(a.GetSymbol() == "N" for a in m.GetAtoms()),
        "nS": sum(a.GetSymbol() == "S" for a in m.GetAtoms()),
        "nP": sum(a.GetSymbol() == "P" for a in m.GetAtoms()),
        "nC": sum(a.GetSymbol() == "C" for a in m.GetAtoms()),
        "fr_amide": len(m.GetSubstructMatches(SMARTS_AMIDE)),
        "n_ether": ether,
    }


def read_rows():
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    ws = wb["修正后数据"]
    it = ws.iter_rows(values_only=True)
    h = list(next(it))
    ix = {n: i for i, n in enumerate(h)}
    cache = {}
    rows = []
    for r in it:
        if r[ix["exp_id"]] is None:
            continue
        if s(r[ix["Metal_Name"]]) not in LANTH:
            continue
        try:
            d = float(s(r[ix["obsDvaluesValue"]]))
        except (TypeError, ValueError):
            continue
        if d <= 0 or d < 1e-12:
            continue
        smi = s(r[ix["配体SMILES_修正后"]])
        if not smi:
            continue
        if smi not in cache:
            m = Chem.MolFromSmiles(smi)
            cache[smi] = (None, None) if m is None else (desc(m), Chem.MolToSmiles(m, canonical=True))
        feats, sid = cache[smi]
        if feats is None:
            continue
        try:
            av = float(s(r[ix["Acid_Concentration_M"]]).replace("M", "").strip())
        except (TypeError, ValueError):
            continue
        if av <= 0 or av > 15.8:
            continue
        rec = {
            "doi": s(r[ix["DOI_修正后"]]) or "<MISSING>",
            "structure_id": sid,
            "metal": s(r[ix["Metal_Name"]]),
            "acid_name": s(r[ix["Acid_Name"]]) or "<MISSING>",
            "acid": s(r[ix["Acid_Concentration_M"]]),
            "solvent": s(r[ix["Solvent_Name"]]) or "<MISSING>",
            "f_solvent": s(r[ix["f_Solvent_Name"]]) or "<MISSING>",
            "temp": s(r[ix["obsTempsValue"]]) + ":" + s(r[ix["obsTempUnit"]]),
            "ligconc": s(r[ix["Extractant_Concentration_M"]]) or "<MISSING>",
            "logD": math.log10(d),
        }
        rec.update(feats)
        rows.append(rec)
    wb.close()
    return rows


KEYS = ["doi", "metal", "acid_name", "acid", "solvent", "f_solvent", "temp", "ligconc"]


def build(rows):
    """返回中心化后的 X(全部15), y, cluster(doi)。"""
    gr = collections.defaultdict(lambda: collections.defaultdict(list))
    for x in rows:
        gr[tuple(x[k] for k in KEYS)][x["structure_id"]].append(x)
    X, y, cl = [], [], []
    used_groups = 0
    for key, units in gr.items():
        recs = []
        for sid, rr in units.items():
            rec = {n: statistics.median(z[n] for z in rr) for n in NAMES}
            rec["logD"] = statistics.median(z["logD"] for z in rr)
            rec["doi"] = rr[0]["doi"]
            recs.append(rec)
        if len(recs) < 2 or len({round(r["MolWt"], 4) for r in recs}) < 2:
            continue
        used_groups += 1
        xm = {n: statistics.mean(r[n] for r in recs) for n in NAMES}
        ym = statistics.mean(r["logD"] for r in recs)
        for r in recs:
            X.append([r[n] - xm[n] for n in NAMES])
            y.append(r["logD"] - ym)
            cl.append(r["doi"])
    return np.asarray(X, float), np.asarray(y, float), np.asarray(cl), used_groups


def cr1_cov(X, resid, cl):
    n, p = X.shape
    G = len(set(cl))
    bread = np.linalg.pinv(X.T @ X)
    meat = np.zeros((p, p))
    for c in set(cl):
        m = cl == c
        sc = X[m].T @ resid[m]
        meat += np.outer(sc, sc)
    corr = (G / (G - 1)) * ((n - 1) / max(n - p, 1)) if G > 1 else 1.0
    return corr * bread @ meat @ bread, G


def fit_r2(X, y, cl):
    """返回 beta, resid, R², G, n。"""
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    resid = y - X @ beta
    ss_res = float(resid @ resid)
    ss_tot = float(y @ y)
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    return beta, resid, r2, len(set(cl)), X.shape[0]


def main():
    rows = read_rows()
    X, y, cl, ngroups = build(rows)
    print(f"结构级观测: {len(y)}   组: {ngroups}   DOI 簇: {len(set(cl))}")
    print(f"描述符: {len(NAMES)}")
    print()

    i_e = NAMES.index("n_ether")

    # ---- 模型 A: 去掉 n_ether ----
    keepA = [i for i in range(len(NAMES)) if i != i_e]
    # 去掉零方差列
    def prune(Xs, idxs):
        cols = [i for i in idxs if Xs[:, i].std() > 1e-12]
        return Xs[:, cols], cols

    XA, colsA = prune(X, keepA)
    betaA, resA, r2A, G, n = fit_r2(XA, y, cl)
    print("=" * 78)
    print("【模型 A】14 个描述符（不含 n_ether）")
    print("=" * 78)
    print(f"  n={n}  p={XA.shape[1]}  G={G}  **R²={r2A:.4f}**")
    print()

    # ---- 模型 B: 全部 15 ----
    XB, colsB = prune(X, list(range(len(NAMES))))
    betaB, resB, r2B, _, _ = fit_r2(XB, y, cl)
    print("=" * 78)
    print("【模型 B】15 个描述符（含 n_ether）")
    print("=" * 78)
    print(f"  n={n}  p={XB.shape[1]}  G={G}  **R²={r2B:.4f}**")
    print(f"  **ΔR² = {r2B - r2A:+.4f}**（加入 n_ether 的解释力增量）")
    print()

    # ---- 偏 F（DOI 聚类稳健）----
    # 用 CR1 协方差对完整模型做 Wald 检验（n_ether 系数 = 0）
    if "n_ether" in [NAMES[c] for c in colsB]:
        j = [NAMES[c] for c in colsB].index("n_ether")
        covB, G = cr1_cov(XB, resB, cl)
        se = math.sqrt(max(covB[j, j], 0))
        t = betaB[j] / se if se > 0 else float("nan")
        from math import erf, sqrt
        pv = 2 * (1 - 0.5 * (1 + erf(abs(t) / sqrt(2))))
        print("=" * 78)
        print("【Wald 检验】H0: n_ether 系数 = 0（其余 14 个已在模型中）")
        print("=" * 78)
        print(f"  beta={betaB[j]:+.4f}  CR1 SE={se:.4f}  t={t:+.2f}  p(正态近似)={pv:.4g}")
        print(f"  **⇒ 在控制其余 14 个描述符后，n_ether 的增量贡献 "
              f"{'显著' if pv < 0.05 else '不显著'}**")
        print()

    # ---- 共线性诊断：n_ether 对其余 14 个的组内 R² ----
    Xo, _ = prune(X, keepA)
    b_o = np.linalg.lstsq(Xo, X[:, i_e], rcond=None)[0]
    pred = Xo @ b_o
    ss_res = float(np.sum((X[:, i_e] - pred) ** 2))
    ss_tot = float(np.sum(X[:, i_e] ** 2))
    r2_aux = 1 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    vif = 1 / (1 - r2_aux) if r2_aux < 1 else float("inf")
    print("=" * 78)
    print("【共线性诊断】n_ether 对其余 14 个描述符的组内回归")
    print("=" * 78)
    print(f"  **R²_aux = {r2_aux:.4f}**   ⇒ **VIF = {vif:.2f}**")
    print(f"  {'（VIF>10 通常视为严重共线）' if vif > 10 else '（VIF ≤ 10，共线不算严重）'}")
    print()

    # ---- 逐描述符 leave-one-out ΔR² ----
    print("=" * 78)
    print("【逐描述符增量】去掉该描述符后 R² 下降多少（同一样本）")
    print("=" * 78)
    print(f'{"描述符":22s} {"去掉后R²":>10s} {"ΔR²":>9s}')
    full_names = [NAMES[c] for c in colsB]
    drops = []
    for k, nm in enumerate(full_names):
        keep = [i for i in range(len(NAMES)) if NAMES[i] != nm]
        Xk, _ = prune(X, keep)
        _, _, r2k, _, _ = fit_r2(Xk, y, cl)
        drops.append((nm, r2k, r2B - r2k))
    for nm, r2k, dr in sorted(drops, key=lambda x: -x[2]):
        print(f'{nm:22s} {r2k:10.4f} {dr:+9.4f}')
    print()

    # ---- 保存 ----
    os.makedirs(OUT, exist_ok=True)
    p1 = os.path.join(OUT, "C223_INCREMENTAL.csv")
    with io.open(p1, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["term", "r2_without", "delta_r2"])
        for nm, r2k, dr in drops:
            w.writerow([nm, r2k, dr])
    p2 = os.path.join(OUT, "C223_SUMMARY.csv")
    with io.open(p2, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item", "value"])
        w.writerow(["n_structure_level", n])
        w.writerow(["DOI_clusters", G])
        w.writerow(["R2_without_n_ether", r2A])
        w.writerow(["R2_with_n_ether", r2B])
        w.writerow(["delta_R2", r2B - r2A])
        w.writerow(["n_ether_aux_R2", r2_aux])
        w.writerow(["n_ether_VIF", vif])
    print(f"已写 {p1}")
    print(f"已写 {p2}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
