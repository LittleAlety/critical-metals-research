# -*- coding: utf-8 -*-
"""C225：n_ether 效应在 DOI 间的方向一致性（逐文献系数）。

CALIBER_CARD（zip 7 字段）
1. 量: 每个 DOI 内的组内中心化 n_ether 系数（log10 D per ether O）。
2. 比较方向: 系数符号；负值表示同组内醚氧增多与 logD 下降相关。
3. 符号约定: log10 D；不取绝对值、不反转。
4. 统计:
   - **逐 DOI 分别拟合**（组内中心化，只用 n_ether 单变量，避免 p>n）
   - 报告每个 DOI 的 β、n、组数
   - **符号一致性**：正/负各多少个 DOI；二项检验
   -  pooled 估计（固定效应加权）与 **随机效应**（DerSimonian-Laird）对照
   - I²（异质性比例）
5. 来源: 修正合并工作簿「修正后数据」（C222 过滤链）。
6. 独立 n: 独立单位 = **DOI**；配体级/结构级观测不是独立样本。
7. 阈值: 二项单尾 p<0.05 才称方向一致；I²>50% 记为「实质异质性」。

可复现: python scripts/c225_per_doi_effect.py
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
OUT = os.path.join(ROOT, "outputs", "c225")

LANTH = {"La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb", "Lu"}
SMARTS_ESTER = Chem.MolFromSmarts("[CX3](=O)[OX2H0][#6]")
SMARTS_ANH = Chem.MolFromSmarts("[CX3](=O)[OX2][CX3](=O)")
SMARTS_ETHER = Chem.MolFromSmarts("[OD2]([#6])[#6]")

KEYS = ["doi", "metal", "acid_name", "acid", "solvent", "f_solvent", "temp", "ligconc"]


def s(v):
    return "" if v is None else str(v).strip()


def n_ether(m):
    if m.HasSubstructMatch(SMARTS_ESTER) or m.HasSubstructMatch(SMARTS_ANH):
        return 0
    return len(m.GetSubstructMatches(SMARTS_ETHER))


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
            cache[smi] = None if m is None else (n_ether(m), Chem.MolToSmiles(m, canonical=True))
        if cache[smi] is None:
            continue
        ne, sid = cache[smi]
        try:
            av = float(s(r[ix["Acid_Concentration_M"]]).replace("M", "").strip())
        except (TypeError, ValueError):
            continue
        if av <= 0 or av > 15.8:
            continue
        rows.append({
            "doi": s(r[ix["DOI_修正后"]]) or "<MISSING>",
            "structure_id": sid, "n_ether": ne,
            "metal": s(r[ix["Metal_Name"]]),
            "acid_name": s(r[ix["Acid_Name"]]) or "<MISSING>",
            "acid": s(r[ix["Acid_Concentration_M"]]),
            "solvent": s(r[ix["Solvent_Name"]]) or "<MISSING>",
            "f_solvent": s(r[ix["f_Solvent_Name"]]) or "<MISSING>",
            "temp": s(r[ix["obsTempsValue"]]) + ":" + s(r[ix["obsTempUnit"]]),
            "ligconc": s(r[ix["Extractant_Concentration_M"]]) or "<MISSING>",
            "logD": math.log10(d),
        })
    wb.close()
    return rows


def centered(rows):
    """组内中心化：返回 [(doi, dn_ether, dlogD)]"""
    gr = collections.defaultdict(lambda: collections.defaultdict(list))
    for x in rows:
        gr[tuple(x[k] for k in KEYS)][x["structure_id"]].append(x)
    out = []
    for key, units in gr.items():
        recs = []
        for sid, rr in units.items():
            recs.append({
                "ne": statistics.median(z["n_ether"] for z in rr),
                "logD": statistics.median(z["logD"] for z in rr),
                "doi": rr[0]["doi"],
            })
        if len(recs) < 2:
            continue
        # 组内 n_ether 无变异则无信息
        if len({r["ne"] for r in recs}) < 2:
            continue
        mne = statistics.mean(r["ne"] for r in recs)
        my = statistics.mean(r["logD"] for r in recs)
        for r in recs:
            out.append((r["doi"], r["ne"] - mne, r["logD"] - my))
    return out


def ols(x, y):
    """无截距 OLS（已中心化）：返回 beta, se。"""
    if len(x) < 3:
        return None, None
    xx = float(np.sum(x * x))
    if xx <= 1e-12:
        return None, None
    b = float(np.sum(x * y) / xx)
    resid = y - b * x
    s2 = float(np.sum(resid ** 2) / max(len(x) - 1, 1))
    se = math.sqrt(s2 / xx) if xx > 0 else float("nan")
    return b, se


def main():
    rows = collect()
    cen = centered(rows)
    print(f"可用结构级观测: {len(rows)}   中心化后观测: {len(cen)}")
    per = collections.defaultdict(list)
    for doi, dx, dy in cen:
        per[doi].append((dx, dy))
    print(f"有组内 n_ether 变异的 DOI: {len(per)}")
    print()

    recs = []
    for doi, obs in sorted(per.items()):
        x = np.array([o[0] for o in obs], float)
        y = np.array([o[1] for o in obs], float)
        b, se = ols(x, y)
        if b is None:
            continue
        recs.append({"doi": doi, "beta": b, "se": se, "n": len(obs)})

    print("=" * 92)
    print(f'{"DOI":50s} {"n":>4s} {"beta":>9s} {"SE":>8s} {"权重":>7s}')
    print("=" * 92)
    for r in sorted(recs, key=lambda z: z["beta"]):
        w = 1 / (r["se"] ** 2) if r["se"] and r["se"] > 0 else 0.0
        print(f'{r["doi"][:48]:50s} {r["n"]:4d} {r["beta"]:+9.4f} {r["se"]:8.4f} {w:7.1f}')

    pos = sum(1 for r in recs if r["beta"] > 0)
    neg = sum(1 for r in recs if r["beta"] < 0)
    n = len(recs)
    print()
    print("=" * 92)
    print("【方向一致性】")
    print("=" * 92)
    print(f"  DOI 数: {n}   正: {pos}   负: {neg}")
    k = max(pos, neg)
    p_binom = sum(math.comb(n, i) for i in range(k, n + 1)) / (2 ** n) if n else float("nan")
    print(f"  二项检验（H0 正负各半）单尾 p = {p_binom:.4g}")
    print(f"  ⇒ 方向{'一致' if p_binom < 0.05 else '**不一致**'}（显著性门槛 p<0.05）")

    # 固定效应 + 随机效应
    ws_ = [1 / (r["se"] ** 2) for r in recs if r["se"] and r["se"] > 0]
    bs = [r["beta"] for r in recs if r["se"] and r["se"] > 0]
    if len(bs) >= 3:
        wsum = sum(ws_)
        b_fe = sum(w * b for w, b in zip(ws_, bs)) / wsum
        Q = sum(w * (b - b_fe) ** 2 for w, b in zip(ws_, bs))
        df = len(bs) - 1
        I2 = max(0.0, (Q - df) / Q) * 100 if Q > 0 else 0.0
        print()
        print("=" * 92)
        print("【合并估计与异质性】")
        print("=" * 92)
        print(f"  固定效应 β = {b_fe:+.4f}")
        print(f"  Q = {Q:.2f}  df = {df}  **I² = {I2:.1f}%**")
        print(f"  {'（I²>50% ⇒ 实质异质性）' if I2 > 50 else '（I²≤50% ⇒ 异质性可接受）'}")
        # DerSimonian-Laird
        C = wsum - sum(w * w for w in ws_) / wsum
        tau2 = max(0.0, (Q - df) / C) if C > 0 else 0.0
        wr = [1 / (r["se"] ** 2 + tau2) for r in recs if r["se"] and r["se"] > 0]
        wrs = sum(wr)
        b_re = sum(w * b for w, b in zip(wr, bs)) / wrs
        se_re = math.sqrt(1 / wrs)
        print(f"  随机效应 β = {b_re:+.4f}  (tau²={tau2:.4f}, SE={se_re:.4f})")

    os.makedirs(OUT, exist_ok=True)
    p1 = os.path.join(OUT, "C225_PER_DOI.csv")
    with io.open(p1, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["doi", "n", "beta", "se"])
        w.writeheader()
        w.writerows(sorted(recs, key=lambda z: z["beta"]))
    p2 = os.path.join(OUT, "C225_SUMMARY.csv")
    with io.open(p2, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item", "value"])
        w.writerow(["n_doi", n])
        w.writerow(["n_positive", pos])
        w.writerow(["n_negative", neg])
        w.writerow(["binom_p", p_binom])
        if len(bs) >= 3:
            w.writerow(["beta_fixed_effect", b_fe])
            w.writerow(["I2_pct", I2])
            w.writerow(["beta_random_effect", b_re])
            w.writerow(["tau2", tau2])
    print(f"\n已写 {p1}")
    print(f"已写 {p2}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
