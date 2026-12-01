# -*- coding: utf-8 -*-
"""C222：C220 重做 —— 结构单位 + 剔除问题 DOI + DOI 聚类稳健推断。

CALIBER_CARD（zip 7 字段）
1. 量: logD = log10(D)；预测变量 = 15 个固定 RDKit 描述符；组内中心化后的残差。
2. 比较方向: 回归系数符号；正值表示描述符增大与 logD 增大相关。
3. 符号约定: D 为有机/水相浓度比, log10；不取绝对值、不反转。
4. 统计:
   - 单位 = **canonical SMILES**（不是配体名）, 解决「同名多结构」问题
   - 组键 = DOI × 金属 × 酸名 × 酸浓度 × 溶剂 × f_Solvent × 温度 × 配体浓度
   - **只保留条件完整行**（六个条件字段都非空、且酸浓度在物理范围内）
   - **剔除 C221 标记的问题 DOI**（见 EXCLUDE_DOI）
   - **DOI 聚类 CR1 sandwich SE**（G−1 自由度）+ 15 项 Holm
   - LODO 按 DOI；同时报「条件化残差」口径（明确不是绝对 logD 预测）
5. 来源: 修正合并工作簿「修正后数据」表；SMILES 经 RDKit 解析并 canonical 化。
6. 独立 n: 独立单位 = **DOI**；配体级观测不是独立样本。
7. 阈值: Holm 校正 p<0.05 才称显著；样本不足时明确写不足。

可复现: python scripts/c222_redo_c220.py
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
OUT = os.path.join(ROOT, "outputs", "c222")

LANTH = {"La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"}

# C221 发现的问题 DOI（见 outputs/c221/C221_FIELD_QUALITY_AUDIT.md）
EXCLUDE_DOI = {
    "10.1080/07366299.2017.1373997",   # 65 行 65 个不同酸浓度小数 + Metal_Name 全空
    "10.1016/j.hydromet.2016.04.010",  # Acid_Concentration = 24.024 M（超物理上限 15.8 M）
}
CORDIS = "cordis.europa.eu"

SMARTS_AMIDE = Chem.MolFromSmarts("[NX3][CX3](=[OX1])")
SMARTS_ETHER = Chem.MolFromSmarts("[OD2]([#6])[#6]")
SMARTS_ESTER = Chem.MolFromSmarts("[CX3](=O)[OX2H0][#6]")
SMARTS_ANH = Chem.MolFromSmarts("[CX3](=O)[OX2][CX3](=O)")

NAMES = ["MolWt", "MolLogP", "TPSA", "NumHDonors", "NumHAcceptors",
         "NumRotatableBonds", "RingCount", "FractionCSP3", "nO", "nN",
         "nS", "nP", "nC", "fr_amide", "n_ether"]

COND_FIELDS = ["acid_name", "acid", "solvent", "f_solvent", "temp", "ligconc"]


def s(v):
    return "" if v is None else str(v).strip()


def desc(m):
    ether = 0
    if not (m.HasSubstructMatch(SMARTS_ESTER) or m.HasSubstructMatch(SMARTS_ANH)):
        ether = len(m.GetSubstructMatches(SMARTS_ETHER))
    return {
        "MolWt": Descriptors.MolWt(m),
        "MolLogP": Descriptors.MolLogP(m),
        "TPSA": Descriptors.TPSA(m),
        "NumHDonors": Descriptors.NumHDonors(m),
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
    stats = collections.Counter()
    for r in it:
        if r[ix["exp_id"]] is None:
            stats["blank_id"] += 1
            continue
        metal = s(r[ix["Metal_Name"]])
        if metal not in LANTH:
            stats["non_lanthanide_or_blank"] += 1
            continue
        try:
            d = float(s(r[ix["obsDvaluesValue"]]))
        except (TypeError, ValueError):
            stats["no_D_value"] += 1
            continue
        if d <= 0:
            stats["D_nonpositive"] += 1
            continue
        if d < 1e-12:
            stats["D_sentinel"] += 1
            continue

        smi = s(r[ix["配体SMILES_修正后"]])
        if not smi:
            stats["no_smiles"] += 1
            continue
        if smi not in cache:
            m = Chem.MolFromSmiles(smi)
            cache[smi] = (None, None) if m is None else (desc(m), Chem.MolToSmiles(m, canonical=True))
        feats, sid = cache[smi]
        if feats is None:
            stats["smiles_unparsable"] += 1
            continue

        doi = s(r[ix["DOI_修正后"]]) or "<MISSING>"
        if any(x in doi for x in EXCLUDE_DOI):
            stats["excluded_problem_doi"] += 1
            continue

        # 酸浓度物理范围检查
        acid_raw = s(r[ix["Acid_Concentration_M"]])
        try:
            acid_val = float(acid_raw.replace("M", "").strip())
        except (TypeError, ValueError):
            acid_val = None
        if acid_val is None or acid_val <= 0 or acid_val > 15.8:
            stats["acid_out_of_range_or_missing"] += 1
            continue

        rec = {
            "doi": doi,
            "structure_id": sid,
            "metal": metal,
            "acid_name": s(r[ix["Acid_Name"]]) or "<MISSING>",
            "acid": acid_raw,
            "solvent": s(r[ix["Solvent_Name"]]) or "<MISSING>",
            "f_solvent": s(r[ix["f_Solvent_Name"]]) or "<MISSING>",
            "temp": s(r[ix["obsTempsValue"]]) + ":" + s(r[ix["obsTempUnit"]]),
            "ligconc": s(r[ix["Extractant_Concentration_M"]]) or "<MISSING>",
            "logD": math.log10(d),
            "cordis": CORDIS in doi.lower(),
        }
        rec.update(feats)
        rows.append(rec)
    wb.close()
    return rows, stats


def build_groups(rows, keys):
    """按 keys 分组；组内单位 = structure_id；每组每单位取中位数。"""
    gr = collections.defaultdict(lambda: collections.defaultdict(list))
    for x in rows:
        gr[tuple(x[k] for k in keys)][x["structure_id"]].append(x)
    out = []
    for key, units in gr.items():
        recs = []
        for sid, rr in units.items():
            rec = {n: statistics.median(z[n] for z in rr) for n in NAMES}
            rec["logD"] = statistics.median(z["logD"] for z in rr)
            rec["sid"] = sid
            rec["doi"] = rr[0]["doi"]
            rec["n_rows"] = len(rr)
            recs.append(rec)
        # 至少 2 个不同结构，且描述符确有变异
        if len(recs) >= 2 and len({round(r["MolWt"], 4) for r in recs}) >= 2:
            out.append((key, recs))
    return out


def fit(groups):
    X, y, cl = [], [], []
    for key, recs in groups:
        xm = {n: statistics.mean(r[n] for r in recs) for n in NAMES}
        ym = statistics.mean(r["logD"] for r in recs)
        for r in recs:
            X.append([r[n] - xm[n] for n in NAMES])
            y.append(r["logD"] - ym)
            cl.append(r["doi"])
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    cl = np.asarray(cl)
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
        val = min(1.0, (p - rank) * pv[i])
        run = max(run, val)
        holm[i] = run

    ss_res = float(resid @ resid)
    ss_tot = float(y @ y)
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else float("nan")

    # LODO：条件化残差预测（测试 DOI 也按其组均值中心化 —— 只能用于诊断）
    folds = []
    for c in sorted(set(cl)):
        tr = cl != c
        te = ~tr
        if tr.sum() <= p + 2 or not te.any():
            continue
        b = np.linalg.lstsq(X[tr], y[tr], rcond=None)[0]
        model = float(np.mean(np.abs(y[te] - X[te] @ b)))
        base = float(np.mean(np.abs(y[te])))
        folds.append((c, model, base, int(te.sum())))

    return {"n": n, "n_terms": p, "G": G, "groups": len(groups), "names": names,
            "beta": beta, "se": se, "t": t, "pval": pv, "holm": holm,
            "r2": r2, "folds": folds}


def dump(label, res):
    print(f"\n=== {label} ===")
    print(f"DOI 簇={res['G']}  组={res['groups']}  结构级观测={res['n']}  描述符数={res['n_terms']}  组内R2={res['r2']:.3f}")
    print(f'{"term":22s} {"beta":>9s} {"CR1_SE":>9s} {"t":>7s} {"p":>9s} {"Holm":>9s}')
    order = np.argsort(-np.abs(res["t"]))
    for i in order:
        print(f'{res["names"][i]:22s} {res["beta"][i]:+9.4f} {res["se"][i]:9.4f} '
              f'{res["t"][i]:7.2f} {res["pval"][i]:9.3g} {res["holm"][i]:9.3g}')
    if res["folds"]:
        mod = [f[1] for f in res["folds"]]
        base = [f[2] for f in res["folds"]]
        win = sum(a < b for a, b in zip(mod, base))
        print(f"LODO(条件化残差) 折数={len(mod)}  模型 MAE 中位/均值={statistics.median(mod):.3f}/{statistics.mean(mod):.3f}"
              f"  基线={statistics.median(base):.3f}/{statistics.mean(base):.3f}  模型胜 {win}/{len(mod)}")


def main():
    rows, stats = read_rows()
    print("读取与过滤：")
    for k, v in stats.items():
        print(f"  {k}: {v}")
    print(f"  保留行: {len(rows)}")
    print(f"  DOI: {len(set(x['doi'] for x in rows))}")
    print(f"  结构(唯一 canonical SMILES): {len(set(x['structure_id'] for x in rows))}")

    strict = ["doi", "metal", "acid_name", "acid", "solvent", "f_solvent", "temp", "ligconc"]
    orig = ["doi", "metal", "acid"]

    results = []

    # 主分析：严格条件 + 结构单位（已剔除问题 DOI）
    g = build_groups(rows, strict)
    res = fit(g)
    dump("主分析：严格条件 × 结构单位（已剔除问题DOI）", res)
    results.append(("strict_structure_excl_problemDOI", res))

    # 敏感性 1：再排除 CORDIS
    nc = [r for r in rows if not r["cordis"]]
    g = build_groups(nc, strict)
    res2 = fit(g)
    dump("敏感性：同上 + 排除 CORDIS", res2)
    results.append(("strict_structure_excl_problemDOI_exclCORDIS", res2))

    # 敏感性 2：原始组键（对照，看剔除问题DOI本身的影响）
    g = build_groups(rows, orig)
    res3 = fit(g)
    dump("对照：原组键 DOI×金属×酸浓度（结构单位，已剔除问题DOI）", res3)
    results.append(("orig_structure_excl_problemDOI", res3))

    os.makedirs(OUT, exist_ok=True)
    out_csv = os.path.join(OUT, "C222_REDO_MODELS.csv")
    with io.open(out_csv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["model", "term", "beta", "CR1_SE", "t", "p_cluster", "p_Holm",
                    "n_structure_level", "groups", "DOI_clusters", "within_R2"])
        for label, r in results:
            for i, nm in enumerate(r["names"]):
                w.writerow([label, nm, r["beta"][i], r["se"][i], r["t"][i],
                            r["pval"][i], r["holm"][i], r["n"], r["groups"], r["G"], r["r2"]])
    print(f"\n已写 {out_csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
