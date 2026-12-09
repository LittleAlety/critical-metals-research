# -*- coding: utf-8 -*-
"""C226：逐 DOI 的结构共线性诊断 —— n_ether 在该 DOI 内是否可独立识别。

CALIBER_CARD（zip 7 字段）
1. 量: 每个 DOI 内 n_ether 对其余 14 个描述符的组内回归 R²（辅助 R²）与 VIF。
2. 比较方向: 不适用（诊断）。
3. 符号约定: log10 D；不取绝对值。
4. 统计:
   - 对 C225 的 9 个 DOI 逐个：用该 DOI 的组内中心化观测，回归 n_ether ~ 其余描述符
   - 报 **辅助 R²**、**VIF**、**n**
   - 判定：VIF>10 或辅助 R²>0.9 ⇒ 该 DOI 的 n_ether 与其它结构变化不可分
   - 另做 **n_ether 与最相关单个描述符的组内相关**
5. 来源: 修正合并工作簿「修正后数据」（C222 过滤链）。
6. 独立 n: 独立单位 = DOI。
7. 阈值: 辅助 R² > 0.90 或 VIF > 10 ⇒ 标记「不可识别」。

可复现: python scripts/c226_per_doi_collinearity.py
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
OUT = os.path.join(ROOT, "outputs", "c226")

LANTH = {"La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"}
S_AMIDE = Chem.MolFromSmarts("[NX3][CX3](=[OX1])")
S_ETHER = Chem.MolFromSmarts("[OD2]([#6])[#6]")
S_ESTER = Chem.MolFromSmarts("[CX3](=O)[OX2H0][#6]")
S_ANH = Chem.MolFromSmarts("[CX3](=O)[OX2][CX3](=O)")

NAMES = ["MolWt", "MolLogP", "TPSA", "NumHDonors", "NumHAcceptors",
         "NumRotatableBonds", "RingCount", "FractionCSP3", "nO", "nN",
         "nS", "nP", "nC", "fr_amide", "n_ether"]
KEYS = ["doi", "metal", "acid_name", "acid", "solvent", "f_solvent", "temp", "ligconc"]


def s(v):
    return "" if v is None else str(v).strip()


def desc(m):
    ether = 0
    if not (m.HasSubstructMatch(S_ESTER) or m.HasSubstructMatch(S_ANH)):
        ether = len(m.GetSubstructMatches(S_ETHER))
    return {"MolWt": Descriptors.MolWt(m), "MolLogP": Descriptors.MolLogP(m),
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
            "fr_amide": len(m.GetSubstructMatches(S_AMIDE)), "n_ether": ether}


def collect():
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
            cache[smi] = None if m is None else (desc(m), Chem.MolToSmiles(m, canonical=True))
        if cache[smi] is None:
            continue
        feats, sid = cache[smi]
        try:
            av = float(s(r[ix["Acid_Concentration_M"]]).replace("M", "").strip())
        except (TypeError, ValueError):
            continue
        if av <= 0 or av > 15.8:
            continue
        rec = {"doi": s(r[ix["DOI_修正后"]]) or "<MISSING>", "structure_id": sid,
               "metal": s(r[ix["Metal_Name"]]),
               "acid_name": s(r[ix["Acid_Name"]]) or "<MISSING>",
               "acid": s(r[ix["Acid_Concentration_M"]]),
               "solvent": s(r[ix["Solvent_Name"]]) or "<MISSING>",
               "f_solvent": s(r[ix["f_Solvent_Name"]]) or "<MISSING>",
               "temp": s(r[ix["obsTempsValue"]]) + ":" + s(r[ix["obsTempUnit"]]),
               "ligconc": s(r[ix["Extractant_Concentration_M"]]) or "<MISSING>",
               "logD": math.log10(d)}
        rec.update(feats)
        rows.append(rec)
    wb.close()
    return rows


def centered_by_doi(rows):
    """返回 {doi: (X[n,15], y[n])}，组内中心化。"""
    gr = collections.defaultdict(lambda: collections.defaultdict(list))
    for x in rows:
        gr[tuple(x[k] for k in KEYS)][x["structure_id"]].append(x)

    per = collections.defaultdict(lambda: {"X": [], "y": [], "doi": None})
    for key, units in gr.items():
        recs = []
        for sid, rr in units.items():
            rec = {n: statistics.median(z[n] for z in rr) for n in NAMES}
            rec["logD"] = statistics.median(z["logD"] for z in rr)
            rec["doi"] = rr[0]["doi"]
            recs.append(rec)
        if len(recs) < 2:
            continue
        if len({r["n_ether"] for r in recs}) < 2:
            continue
        xm = {n: statistics.mean(r[n] for r in recs) for n in NAMES}
        ym = statistics.mean(r["logD"] for r in recs)
        for r in recs:
            per[recs[0]["doi"]]["X"].append([r[n] - xm[n] for n in NAMES])
            per[recs[0]["doi"]]["y"].append(r["logD"] - ym)
    return per


def main():
    rows = collect()
    per = centered_by_doi(rows)
    print(f"有组内 n_ether 变异的 DOI: {len(per)}")
    print()

    ie = NAMES.index("n_ether")
    out = []
    print("=" * 100)
    print(f'{"DOI":46s} {"n":>4s} {"辅助R²":>8s} {"VIF":>9s} {"最相关变量":>22s} {"r":>7s} {"判定":>8s}')
    print("=" * 100)
    for doi, d in sorted(per.items()):
        X = np.asarray(d["X"], float)
        n = X.shape[0]
        if n < 6:
            print(f'{doi[:44]:46s} {n:4d}  样本不足')
            out.append({"doi": doi, "n": n, "aux_r2": "", "vif": "", "verdict": "n<6"})
            continue
        yv = X[:, ie]
        Xo = np.delete(X, ie, axis=1)
        # 去掉零方差列
        keep = [i for i in range(Xo.shape[1]) if Xo[:, i].std() > 1e-12]
        Xo = Xo[:, keep]
        if Xo.shape[1] == 0:
            r2 = 0.0
        else:
            b = np.linalg.lstsq(Xo, yv, rcond=None)[0]
            pred = Xo @ b
            ss_res = float(np.sum((yv - pred) ** 2))
            ss_tot = float(np.sum(yv ** 2))
            r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0.0
        vif = 1 / (1 - r2) if r2 < 1 else float("inf")
        # 与最相关单个描述符的相关
        best = ("", 0.0)
        for i, nm in enumerate(NAMES):
            if nm == "n_ether":
                continue
            v = X[:, i]
            if v.std() <= 1e-12:
                continue
            r = float(np.corrcoef(v, yv)[0, 1])
            if abs(r) > abs(best[1]):
                best = (nm, r)
        flag = "不可识别" if (r2 > 0.90 or vif > 10) else "可识别"
        print(f'{doi[:44]:46s} {n:4d} {r2:8.3f} {vif:9.2f} {best[0]:>22s} {best[1]:+7.2f} {flag:>8s}')
        out.append({"doi": doi, "n": n, "aux_r2": round(r2, 4),
                    "vif": round(vif, 3) if vif != float("inf") else "inf",
                    "top_correlate": best[0], "top_r": round(best[1], 4),
                    "verdict": flag})

    n_unid = sum(1 for x in out if x.get("verdict") == "不可识别")
    n_ok = sum(1 for x in out if x.get("verdict") == "可识别")
    print()
    print("=" * 100)
    print(f"可识别 DOI: {n_ok}    不可识别 DOI: {n_unid}    样本不足: {sum(1 for x in out if x.get('verdict')=='n<6')}")
    print("=" * 100)

    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "C226_PER_DOI_COLLINEARITY.csv")
    with io.open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["doi", "n", "aux_r2", "vif",
                                          "top_correlate", "top_r", "verdict"])
        w.writeheader()
        w.writerows(out)
    print(f"已写 {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
