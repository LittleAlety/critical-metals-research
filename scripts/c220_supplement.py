# -*- coding: utf-8 -*-
"""C220 补充：Holm 校正 + 留一文献 MAE 分布诊断 + n_ether 的稳健性。

CALIBER_CARD（zip 7 字段）
1. 量: 系数 t 值经 Holm 校正后的显著性；留一文献 MAE 的分布（中位/均值/分位）。
2. 比较方向: 同 c220_structure_within_doi.py。
3. 符号约定: log10。
4. 统计:
   - Holm-Bonferroni 校正（族 = 15 个描述符）
   - 留一文献 MAE 的**分布**（不只报均值，因均值被少数折拉高）
   - **n_ether 的稳健性**：只在「同 DOI 内 n_ether 有变异」的组内重估
5. 来源: 同主脚本。
6. 独立 n: 独立单位 = DOI（35）。
7. 阈值: Holm 校正后 p<0.05 才算显著；MAE 比较用**中位**（对长尾稳健）与**配对符号检验**。

可复现: python scripts/c220_supplement.py
"""
import collections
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
LANTH = {"La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"}

DESCS = [
    ("MolWt", lambda m: Descriptors.MolWt(m)),
    ("MolLogP", lambda m: Descriptors.MolLogP(m)),
    ("TPSA", lambda m: Descriptors.TPSA(m)),
    ("NumHDonors", lambda m: Descriptors.NumHDonors(m)),
    ("NumHAcceptors", lambda m: Descriptors.NumHAcceptors(m)),
    ("NumRotatableBonds", lambda m: Descriptors.NumRotatableBonds(m)),
    ("RingCount", lambda m: Descriptors.RingCount(m)),
    ("FractionCSP3", lambda m: Descriptors.FractionCSP3(m)),
    ("nO", lambda m: sum(1 for a in m.GetAtoms() if a.GetSymbol() == "O")),
    ("nN", lambda m: sum(1 for a in m.GetAtoms() if a.GetSymbol() == "N")),
    ("nS", lambda m: sum(1 for a in m.GetAtoms() if a.GetSymbol() == "S")),
    ("nP", lambda m: sum(1 for a in m.GetAtoms() if a.GetSymbol() == "P")),
    ("nC", lambda m: sum(1 for a in m.GetAtoms() if a.GetSymbol() == "C")),
    ("fr_amide", lambda m: len(m.GetSubstructMatches(Chem.MolFromSmarts("[NX3][CX3](=[OX1])")))),
    ("n_ether", lambda m: _ether(m)),
]


def _ether(m):
    pat = Chem.MolFromSmarts("[OD2]([#6])[#6]")
    if m.HasSubstructMatch(Chem.MolFromSmarts("[CX3](=O)[OX2H0][#6]")) or \
       m.HasSubstructMatch(Chem.MolFromSmarts("[CX3](=O)[OX2][CX3](=O)")):
        return 0
    return len(m.GetSubstructMatches(pat))


def s(v):
    return "" if v is None else str(v).strip()


def holm(pvals, names, alpha=0.05):
    m = len(pvals)
    order = np.argsort(pvals)
    out = []
    reject_all = True
    for rank, i in enumerate(order):
        adj = pvals[i] * (m - rank)
        adj = min(adj, 1.0)
        rej = adj < alpha and reject_all
        if not rej:
            reject_all = False
        out.append((names[i], pvals[i], adj, rej))
    return out


def t_to_p(t, dof):
    """双侧 p（t 分布，用正态近似 + Edgeworth 一阶修正）。"""
    # 用 scipy 若可用
    try:
        from scipy import stats
        return float(2 * stats.t.sf(abs(t), dof))
    except ImportError:
        # 正态近似
        from math import erf, sqrt
        z = abs(t)
        return float(2 * (1 - 0.5 * (1 + erf(z / sqrt(2)))))


def main():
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
            cache[smi] = None if m is None else {k: float(f(m)) for k, f in DESCS}
        f = cache[smi]
        if f is None:
            continue
        rows.append({"doi": s(r[ix["DOI_修正后"]]), "metal": s(r[ix["Metal_Name"]]),
                     "acid": s(r[ix["Acid_Concentration_M"]]),
                     "ligand": s(r[ix["Extractant_Name"]]), "logD": math.log10(d), **f})
    wb.close()

    groups = collections.defaultdict(list)
    for x in rows:
        groups[(x["doi"], x["metal"], x["acid"])].append(x)

    usable = []
    for k, g in groups.items():
        by = collections.defaultdict(list)
        for x in g:
            by[x["ligand"]].append(x)
        if len(by) < 2:
            continue
        recs = []
        for lig, v in by.items():
            rec = {c: statistics.median([y[c] for y in v]) for c, _ in DESCS}
            rec["logD"] = statistics.median([y["logD"] for y in v])
            rec["ligand"] = lig
            recs.append(rec)
        if len({round(r["MolWt"], 3) for r in recs}) < 2:
            continue
        usable.append((k, recs))

    X, y, grp = [], [], []
    for k, recs in usable:
        xm = {c: statistics.mean([r[c] for r in recs]) for c, _ in DESCS}
        ym = statistics.mean([r["logD"] for r in recs])
        for r in recs:
            X.append([r[c] - xm[c] for c, _ in DESCS])
            y.append(r["logD"] - ym)
            grp.append(k[0])
    X = np.array(X, dtype=float)
    y = np.array(y, dtype=float)

    keep = [i for i in range(X.shape[1]) if X[:, i].std() > 1e-12]
    names = [DESCS[i][0] for i in keep]
    X = X[:, keep]
    n, p = X.shape

    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    pred = X @ beta
    ss_res, ss_tot = np.sum((y - pred) ** 2), np.sum(y ** 2)
    r2 = 1 - ss_res / ss_tot
    dof = max(n - p, 1)
    sigma2 = ss_res / dof
    cov = sigma2 * np.linalg.inv(X.T @ X)
    se = np.sqrt(np.diag(cov))
    t = beta / se
    pv = [t_to_p(ti, dof) for ti in t]

    print("=" * 86)
    print(f"【Holm 校正】n={n}, p={p}, R²={r2:.3f}, dof={dof}")
    print("=" * 86)
    print(f'{"描述符":22s} {"系数":>10s} {"t":>7s} {"p_raw":>10s} {"p_holm":>10s} {"显著":>4s}')
    print("-" * 86)
    res = holm(np.array(pv), names)
    res.sort(key=lambda x: -(abs(beta[names.index(x[0])] / se[names.index(x[0])])))
    for nm, praw, padj, rej in res:
        i = names.index(nm)
        print(f'{nm:22s} {beta[i]:+10.4f} {t[i]:+7.2f} {praw:10.4f} {padj:10.4f} '
              f'{"✅" if rej else "":>4s}')
    print()
    n_sig = sum(1 for _, _, _, r_ in res if r_)
    print(f"Holm 校正后显著: {n_sig}/{p}")

    # ---- LOO-DOI MAE 分布 ----
    dois = sorted(set(grp))
    maes, base = [], []
    for d in dois:
        mask = np.array([g != d for g in grp])
        if mask.sum() < 30:
            continue
        b2, *_ = np.linalg.lstsq(X[mask], y[mask], rcond=None)
        te = ~mask
        if te.sum() < 1:
            continue
        err = np.abs(X[te] @ b2 - y[te])
        maes.append(float(np.mean(err)))
        base.append(float(np.mean(np.abs(y[te]))))   # 常数基线（组均值 = 0）
    print()
    print("=" * 86)
    print("【留一文献 MAE 分布】描述符模型 vs 常数基线（组均值）")
    print("=" * 86)
    if maes:
        maes_a = np.array(maes)
        base_a = np.array(base)
        print(f"  折数 {len(maes)}")
        print(f"  {'':22s} {'中位':>8s} {'均值':>8s} {'P25':>8s} {'P75':>8s} {'最大':>8s}")
        for lab, arr in (("描述符模型", maes_a), ("常数基线", base_a)):
            print(f"  {lab:22s} {np.median(arr):8.3f} {arr.mean():8.3f} "
                  f"{np.percentile(arr,25):8.3f} {np.percentile(arr,75):8.3f} {arr.max():8.3f}")
        better = int(np.sum(maes_a < base_a))
        print(f"\n  模型优于基线的折数: {better}/{len(maes)}")
        # 配对符号检验
        from math import comb
        k = max(better, len(maes) - better)
        pv2 = sum(comb(len(maes), i) for i in range(k, len(maes) + 1)) / (2 ** len(maes))
        print(f"  配对符号检验 单尾 p = {pv2:.4f}")
        print(f"  ⇒ 中位 {'✅ 优于' if np.median(maes_a) < np.median(base_a) else '❌ 不优于'}基线；"
              f"均值 {'✅' if maes_a.mean() < base_a.mean() else '❌ 劣于'}")

    # ---- n_ether 稳健性 ----
    print()
    print("=" * 86)
    print("【n_ether 稳健性】只在「同 DOI 组内 n_ether 有变异」的组内重估")
    print("=" * 86)
    idx_e = names.index("n_ether") if "n_ether" in names else None
    if idx_e is not None:
        sub = []
        for k, recs in usable:
            vals = {r["n_ether"] for r in recs}
            if len(vals) >= 2:
                xm = {c: statistics.mean([r[c] for r in recs]) for c, _ in DESCS}
                ym = statistics.mean([r["logD"] for r in recs])
                for r in recs:
                    sub.append((r["n_ether"] - xm["n_ether"], r["logD"] - ym, k[0]))
        if sub:
            xs = np.array([a for a, _, _ in sub])
            ys = np.array([b for _, b, _ in sub])
            bb = float(np.sum(xs * ys) / np.sum(xs * xs))
            resid = ys - bb * xs
            s2 = float(np.sum(resid ** 2) / max(len(xs) - 1, 1))
            se_b = math.sqrt(s2 / float(np.sum(xs * xs)))
            print(f"  可用组内观测: {len(sub)}（涉及 DOI {len({c for _,_,c in sub})}）")
            print(f"  n_ether 单变量组内系数: {bb:+.4f}  SE {se_b:.4f}  t {bb/se_b:+.2f}")
            print(f"  ⇒ 扣掉其它描述符后（多变量模型）n_ether 系数 "
                  f"{beta[idx_e]:+.4f}, t {t[idx_e]:+.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
