# -*- coding: utf-8 -*-
"""C224：TWE 同名多结构核查 + 剔除敏感性。

CALIBER_CARD（zip 7 字段）
1. 量: 含 "TWE" 的配体行数、同名多 SMILES 的个数、每名的分子式。
2. 比较方向: 不适用（核查 + 回归系数敏感性）。
3. 符号约定: log10 D。
4. 统计:
   - 盘点所有含 TWE 的配体名与 SMILES 对应关系
   - 复现 C222 过滤链，确认这些行是否进入回归
   - **剔除敏感性**：把 5 个同名多结构名字的所有行整体剔除，重跑 C222 主分析
   - DOI 聚类 CR1 + 15 项 Holm
5. 来源: 修正合并工作簿「修正后数据」。
6. 独立 n: 独立单位 = DOI。
7. 阈值: 比较剔除前后 `n_ether` 的 β 变化；变化 <5% 视为「无实质影响」。

可复现: python scripts/c224_twe_sensitivity.py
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
from rdkit.Chem import Descriptors, rdMolDescriptors

RDLogger.DisableLog("rdApp.*")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX = r"C:/Users/Little Alety/Downloads/稀土溶剂萃取数据_文献修正合并版.xlsx"
OUT = os.path.join(ROOT, "outputs", "c224")

LANTH = {"La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"}

SMARTS_AMIDE = Chem.MolFromSmarts("[NX3][CX3](=[OX1])")
SMARTS_ETHER = Chem.MolFromSmarts("[OD2]([#6])[#6]")
SMARTS_ESTER = Chem.MolFromSmarts("[CX3](=O)[OX2H0][#6]")
SMARTS_ANH = Chem.MolFromSmarts("[CX3](=O)[OX2][CX3](=O)")

NAMES = ["MolWt", "MolLogP", "TPSA", "NumHDonors", "NumHAcceptors",
         "NumRotatableBonds", "RingCount", "FractionCSP3", "nO", "nN",
         "nS", "nP", "nC", "fr_amide", "n_ether"]

KEYS = ["doi", "metal", "acid_name", "acid", "solvent", "f_solvent", "temp", "ligconc"]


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


def collect():
    """返回 (通过过滤的 rows, TWE 诊断信息)。"""
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    ws = wb["修正后数据"]
    it = ws.iter_rows(values_only=True)
    h = list(next(it))
    ix = {n: i for i, n in enumerate(h)}

    twe_names = collections.defaultdict(set)   # name -> set(SMILES)
    twe_rows_total = 0
    twe_rows_lanth = 0

    cache = {}
    rows = []
    for r in it:
        if r[ix["exp_id"]] is None:
            continue
        nm = s(r[ix["Extractant_Name"]])
        smi = s(r[ix["配体SMILES_修正后"]])
        metal = s(r[ix["Metal_Name"]])

        if "TWE" in nm:
            twe_rows_total += 1
            if metal in LANTH:
                twe_rows_lanth += 1
            if smi:
                twe_names[nm].add(smi)

        if metal not in LANTH:
            continue
        try:
            d = float(s(r[ix["obsDvaluesValue"]]))
        except (TypeError, ValueError):
            continue
        if d <= 0 or d < 1e-12:
            continue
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
            "structure_id": sid, "name": nm, "metal": metal,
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
    diag = {"names": twe_names, "total": twe_rows_total, "lanth": twe_rows_lanth}
    return rows, diag


def build(rows):
    gr = collections.defaultdict(lambda: collections.defaultdict(list))
    for x in rows:
        gr[tuple(x[k] for k in KEYS)][x["structure_id"]].append(x)
    X, y, cl = [], [], []
    ng = 0
    for key, units in gr.items():
        recs = []
        for sid, rr in units.items():
            rec = {n: statistics.median(z[n] for z in rr) for n in NAMES}
            rec["logD"] = statistics.median(z["logD"] for z in rr)
            rec["doi"] = rr[0]["doi"]
            recs.append(rec)
        if len(recs) < 2 or len({round(r["MolWt"], 4) for r in recs}) < 2:
            continue
        ng += 1
        xm = {n: statistics.mean(r[n] for r in recs) for n in NAMES}
        ym = statistics.mean(r["logD"] for r in recs)
        for r in recs:
            X.append([r[n] - xm[n] for n in NAMES])
            y.append(r["logD"] - ym)
            cl.append(r["doi"])
    return np.asarray(X, float), np.asarray(y, float), np.asarray(cl), ng


def fit(X, y, cl):
    keep = [i for i in range(X.shape[1]) if X[:, i].std() > 1e-12]
    names = [NAMES[i] for i in keep]
    X = X[:, keep]
    n, p = X.shape
    G = len(set(cl))
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    resid = y - X @ beta
    bread = np.linalg.pinv(X.T @ X)
    meat = np.zeros((p, p))
    for c in set(cl):
        m = cl == c
        sc = X[m].T @ resid[m]
        meat += np.outer(sc, sc)
    corr = (G / (G - 1)) * ((n - 1) / max(n - p, 1)) if G > 1 else 1.0
    cov = corr * bread @ meat @ bread
    se = np.sqrt(np.maximum(np.diag(cov), 0.0))
    t = beta / np.where(se > 0, se, np.nan)
    dof = max(G - 1, 1)
    try:
        from scipy.stats import t as tdist
        pv = 2 * tdist.sf(np.abs(t), dof)
    except Exception:
        from math import erf, sqrt
        pv = np.array([2 * (1 - 0.5 * (1 + erf(abs(v) / sqrt(2)))) for v in t])
    order = np.argsort(pv)
    holm = np.ones(p)
    run = 0.0
    for rank, i in enumerate(order):
        v = min(1.0, (p - rank) * pv[i])
        run = max(run, v)
        holm[i] = run
    ss_res = float(resid @ resid)
    ss_tot = float(y @ y)
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    return {"n": n, "p": p, "G": G, "names": names, "beta": beta, "se": se,
            "t": t, "pval": pv, "holm": holm, "r2": r2}


def report(label, res):
    i = res["names"].index("n_ether")
    print(f'\n=== {label} ===')
    print(f'  n={res["n"]}  p={res["p"]}  G={res["G"]}  R²={res["r2"]:.4f}')
    print(f'  n_ether: β={res["beta"][i]:+.4f}  CR1 SE={res["se"][i]:.4f}  '
          f't={res["t"][i]:+.2f}  p={res["pval"][i]:.4g}  Holm={res["holm"][i]:.4g}')
    nsig = int(np.sum(res["holm"] < 0.05))
    print(f'  Holm 显著项: {nsig}/{res["p"]}')
    return res["beta"][i]


def main():
    rows, diag = collect()

    print("=" * 78)
    print("【TWE 盘点】")
    print("=" * 78)
    print(f'  含 "TWE" 的行: {diag["total"]}   其中 14 镧系: {diag["lanth"]}')
    print(f'  不同 TWE 配体名: {len(diag["names"])}')

    multi = {}
    for nm, smis in diag["names"].items():
        if len(smis) > 1:
            forms = []
            for smi in smis:
                m = Chem.MolFromSmiles(smi)
                forms.append(rdMolDescriptors.CalcMolFormula(m) if m else "FAIL")
            multi[nm] = forms
    print(f'  **同名多 SMILES: {len(multi)} 个**')
    for nm, forms in sorted(multi.items()):
        print(f'    {nm:22s} → {forms}')

    print()
    print("=" * 78)
    print("【这些行是否进入 C222 回归】")
    print("=" * 78)
    in_filter = [x for x in rows if "TWE" in x["name"]]
    print(f'  通过行级过滤链的 TWE 行: {len(in_filter)}')
    if in_filter:
        print(f'    涉及名字: {len({x["name"] for x in in_filter})}')
        print(f'    涉及 DOI: {len({x["doi"] for x in in_filter})}')
        print(f'    涉及金属: {sorted({x["metal"] for x in in_filter})}')

    # 真正进入回归的：其所属组键必须满足「组内≥2结构且MolWt有变异」
    _gr = collections.defaultdict(list)
    for x in rows:
        _gr[tuple(x[k] for k in KEYS)].append(x)
    _qual_keys = {k for k, v in _gr.items()
                  if len({x["structure_id"] for x in v}) >= 2
                  and len({round(x["MolWt"], 4) for x in v}) >= 2}
    in_reg = [x for x in in_filter if tuple(x[k] for k in KEYS) in _qual_keys]
    print(f'  **真正进入回归的 TWE 行: {len(in_reg)}**（组内需≥2结构）')
    if not in_reg:
        print('    ⇒ 全部 TWE 行都落在「组内仅 1 结构」的组键里，无法进入组内中心化回归')

    # ---- 基准模型（C222 主分析口径）----
    X, y, cl, ng = build(rows)
    base = fit(X, y, cl)
    b0 = report("基准（C222 主分析口径，含全部 TWE）", base)

    # ---- 剔除 5 个同名多结构名字 ----
    drop_names = set(multi.keys())
    rows2 = [x for x in rows if x["name"] not in drop_names]
    X2, y2, cl2, ng2 = build(rows2)
    res2 = fit(X2, y2, cl2)
    b1 = report(f"剔除 {len(drop_names)} 个同名多结构名字的所有行", res2)

    # ---- 报告 ----
    delta = b1 - b0
    pct = 100 * delta / b0 if b0 != 0 else float("nan")
    print()
    print("=" * 78)
    print("【剔除敏感性】")
    print("=" * 78)
    print(f'  β 基准      = {b0:+.4f}')
    print(f'  β 剔除后    = {b1:+.4f}')
    print(f'  Δ           = {delta:+.4f}  ({pct:+.1f}%)')
    print(f'  判定: {"无实质影响（<5%）" if abs(pct) < 5 else "**有实质影响（≥5%）**"}')

    os.makedirs(OUT, exist_ok=True)
    p1 = os.path.join(OUT, "C224_TWE_INVENTORY.csv")
    with io.open(p1, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["name", "n_smiles", "formulas"])
        for nm, forms in sorted(multi.items()):
            w.writerow([nm, len(forms), " | ".join(forms)])
    p2 = os.path.join(OUT, "C224_SUMMARY.csv")
    with io.open(p2, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item", "value"])
        w.writerow(["twe_rows_total", diag["total"]])
        w.writerow(["twe_rows_lanthanide", diag["lanth"]])
        w.writerow(["twe_names", len(diag["names"])])
        w.writerow(["twe_multi_smiles_names", len(multi)])
        w.writerow(["twe_rows_passing_row_filter", len(in_filter)])
        w.writerow(["twe_rows_actually_in_regression", len(in_reg)])
        w.writerow(["beta_base", b0])
        w.writerow(["beta_dropped", b1])
        w.writerow(["delta_pct", pct])
    print(f'\n已写 {p1}')
    print(f'已写 {p2}')
    return 0


if __name__ == "__main__":
    sys.exit(main())
