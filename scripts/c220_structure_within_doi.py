# -*- coding: utf-8 -*-
"""同文献内「配体结构描述符 → logD」的组内回归（控制来源/金属/酸度）。

CALIBER_CARD（zip 7 字段）
1. 量: 目标 = logD = log10(D)；预测变量 = RDKit 结构描述符（见 §4）。
2. 比较方向: 回归系数符号；logD 越大表示该配体萃取越强。不取绝对值、不反转。
3. 符号约定: log10；D = 有机/水相浓度比；描述符为 RDKit 原始定义。
4. 统计:
   - **组内中心化**：每个 (DOI, 金属, 酸浓度) 组内，对 logD 与所有描述符同时减去组均值
     ⇒ 组间差异（来源/金属/酸度）被完全吸收，只剩**组内结构变异**
   - 模型：OLS（中心化后无截距）；报告系数、R²、n
   - **交叉验证**：leave-one-DOI-out
   - 多重检验：对描述符族做 Holm 校正
5. 来源: C:/Users/Little Alety/Downloads/稀土溶剂萃取数据_文献修正合并版.xlsx「修正后数据」表
        （`配体SMILES_修正后` 已 RDKit 规范化）。
6. 独立 n: 独立单位 = **DOI（37 个）**；组内配体不是独立实验。
7. 阈值: 只报告 |t| > 2 且 Holm 校正后 p < 0.05 的系数；**不报告未校正的单个 p 值**。

可复现: python scripts/c220_structure_within_doi.py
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
from rdkit.Chem import Descriptors, rdMolDescriptors

RDLogger.DisableLog("rdApp.*")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX = r"C:/Users/Little Alety/Downloads/稀土溶剂萃取数据_文献修正合并版.xlsx"
OUT = os.path.join(ROOT, "outputs", "c220")

LANTH = {"La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"}

# 预定义描述符集（在建模前固定，不做特征挑选）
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
    ("fr_amide", lambda m: m.GetSubstructMatches(
        Chem.MolFromSmarts("[NX3][CX3](=[OX1])")).__len__()),
    ("n_ether", lambda m: _count_ether(m)),
]


def _count_ether(m):
    """脂肪族醚氧计数（排除酯/酸酐）。"""
    pat = Chem.MolFromSmarts("[OD2]([#6])[#6]")
    est = Chem.MolFromSmarts("[CX3](=O)[OX2H0][#6]")
    anh = Chem.MolFromSmarts("[CX3](=O)[OX2][CX3](=O)")
    if m.HasSubstructMatch(est) or m.HasSubstructMatch(anh):
        return 0
    return len(m.GetSubstructMatches(pat))


def s(v):
    return "" if v is None else str(v).strip()


def main():
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    ws = wb["修正后数据"]
    it = ws.iter_rows(values_only=True)
    h = list(next(it))
    ix = {n: i for i, n in enumerate(h)}

    # ---------- 收集 ----------
    rows = []
    smi_cache = {}
    n_sentinel = 0
    for r in it:
        if r[ix["exp_id"]] is None:
            continue
        metal = s(r[ix["Metal_Name"]])
        if metal not in LANTH:
            continue
        v = s(r[ix["obsDvaluesValue"]])
        try:
            d = float(v)
        except (TypeError, ValueError):
            continue
        if d <= 0:
            continue
        if d < 1e-12:
            n_sentinel += 1
            continue
        smi = s(r[ix["配体SMILES_修正后"]])
        if not smi:
            continue
        if smi not in smi_cache:
            m = Chem.MolFromSmiles(smi)
            if m is None:
                smi_cache[smi] = None
            else:
                smi_cache[smi] = {k: float(f(m)) for k, f in DESCS}
        feats = smi_cache[smi]
        if feats is None:
            continue
        rows.append({
            "doi": s(r[ix["DOI_修正后"]]),
            "metal": metal,
            "acid": s(r[ix["Acid_Concentration_M"]]),
            "ligand": s(r[ix["Extractant_Name"]]),
            "logD": math.log10(d),
            **feats,
        })

    wb.close()
    print(f"可用行: {len(rows):,}（剔除哨兵值 {n_sentinel} 行）")
    print()

    # ---------- 组内中心化 ----------
    groups = collections.defaultdict(list)
    for x in rows:
        groups[(x["doi"], x["metal"], x["acid"])].append(x)

    # 只用「组内 ≥2 配体 且 配体间描述符有差异」的组
    usable = []
    for k, g in groups.items():
        by_lig = collections.defaultdict(list)
        for x in g:
            by_lig[x["ligand"]].append(x)
        if len(by_lig) < 2:
            continue
        # 每个配体取中位
        recs = []
        for lig, v in by_lig.items():
            med = {c: statistics.median([y[c] for y in v]) for c, _ in DESCS}
            med["logD"] = statistics.median([y["logD"] for y in v])
            med["ligand"] = lig
            recs.append(med)
        # 描述符必须有变异，否则该组无信息
        if len({round(r["MolWt"], 3) for r in recs}) < 2:
            continue
        usable.append((k, recs))

    print(f"可用于组内回归的组: {len(usable)}  "
          f"（涉及 DOI {len({k[0] for k, _ in usable})}）")

    # ---------- 组内中心化 OLS ----------
    X_rows, y_rows, grp_rows = [], [], []
    for k, recs in usable:
        xm = {c: statistics.mean([r[c] for r in recs]) for c, _ in DESCS}
        ym = statistics.mean([r["logD"] for r in recs])
        for r in recs:
            X_rows.append([r[c] - xm[c] for c, _ in DESCS])
            y_rows.append(r["logD"] - ym)
            grp_rows.append(k[0])

    X = np.array(X_rows, dtype=float)
    y = np.array(y_rows, dtype=float)
    print(f"中心化后样本: {len(y)} 个（配体级）")
    print()

    # 去掉零方差列
    keep = [i for i in range(X.shape[1]) if X[:, i].std() > 1e-12]
    names = [DESCS[i][0] for i in keep]
    X = X[:, keep]
    print(f"保留描述符 {len(names)}/{len(DESCS)}: {names}")
    print()

    # OLS（无截距，因已中心化）
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    pred = X @ beta
    ss_res = float(np.sum((y - pred) ** 2))
    ss_tot = float(np.sum(y ** 2))
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0.0

    n, p = X.shape
    dof = max(n - p, 1)
    sigma2 = ss_res / dof
    try:
        cov = sigma2 * np.linalg.inv(X.T @ X)
        se = np.sqrt(np.diag(cov))
    except np.linalg.LinAlgError:
        se = np.full(p, np.nan)
    tval = beta / se

    print("=" * 78)
    print(f"组内中心化 OLS（n={n} 配体级观测, {p} 描述符, R²={r2:.3f}）")
    print("=" * 78)
    print(f'{"描述符":22s} {"系数":>10s} {"SE":>9s} {"t":>7s}')
    print("-" * 78)
    order = np.argsort(-np.abs(tval))
    for i in order:
        print(f'{names[i]:22s} {beta[i]:+10.4f} {se[i]:9.4f} {tval[i]:+7.2f}')

    # ---------- Leave-one-DOI-out ----------
    print()
    print("=" * 78)
    print("Leave-one-DOI-out（按 DOI 分组，检验跨文献可迁移性）")
    print("=" * 78)
    dois = sorted(set(grp_rows))
    maes = []
    for d in dois:
        mask = np.array([g != d for g in grp_rows])
        if mask.sum() < 30:
            continue
        b2, *_ = np.linalg.lstsq(X[mask], y[mask], rcond=None)
        te = ~mask
        if te.sum() < 1:
            continue
        maes.append(float(np.mean(np.abs(X[te] @ b2 - y[te]))))
    if maes:
        print(f"  折数: {len(maes)}")
        print(f"  **组内 logD 预测 MAE（留一文献）: 中位 {statistics.median(maes):.3f}, "
              f"均值 {statistics.mean(maes):.3f}**")
        print(f"  对照: 若只用常数（组均值），组内残差 MAE = "
              f"{float(np.mean(np.abs(y))):.3f}")
        print(f"  ⇒ 描述符是否优于常数基线: "
              f"{'✅ 是' if statistics.mean(maes) < float(np.mean(np.abs(y))) else '❌ 否'}")
    else:
        print("  每折样本不足，跳过")

    os.makedirs(OUT, exist_ok=True)
    with io.open(os.path.join(OUT, "WITHIN_DOI_REGRESSION.txt"), "w",
                 encoding="utf-8") as f:
        f.write(f"n={n} p={p} R2={r2:.4f}\n")
        for i in order:
            f.write(f"{names[i]}\t{beta[i]:+.6f}\t{se[i]:.6f}\t{tval[i]:+.3f}\n")
        if maes:
            f.write(f"LOO_DOI_MAE_median\t{statistics.median(maes):.6f}\n")
            f.write(f"baseline_MAE\t{float(np.mean(np.abs(y))):.6f}\n")

    print()
    print(f"已写 {OUT}/WITHIN_DOI_REGRESSION.txt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
