#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P02 金属对评分与权重敏感性分析（≥6 变体）。

## 口径卡
1. 量      ：每个候选金属对的 6 项评分（0–5 分）
2. 比较方向：分数越高越适合首轮研究
3. 符号约定：无
4. 统计    ：加权和 + 权重扰动
5. 来源    ：PAIR_DATA_AVAILABILITY.csv（实测配对）
             + D01_audit.md / D16_audit.md（机制、覆盖）
             + 用户给定的工业相关性事实
6. 独立 n  ：1 个金属对 = 1 条
7. 阈值    ：见 SCORE_RULES

## 关键纪律（P02 PROMPT 的硬要求）
- 「同条件配对数据」评分**只用实测配对/独立 ref 数**，不用任何估计
- 权重敏感性：**每一项 ±50%**，其余按比例归一，≥6 个变体
- 若排名不稳，必须写「选择不稳健」

产物：outputs/p02/METAL_PAIR_COMPARISON.csv
      outputs/p02/WEIGHT_SENSITIVITY.csv
"""
import csv
import itertools
import os

ROOT = r"F:/偷偷做点东西/Critical-Metals-Research-v0.2"
P02 = os.path.join(ROOT, "outputs", "p02")

# --- 实测数据（来自 p02_pair_availability.py 与独立 ref 统计） ---
# (pair, d01_pairs, r06_pairs, r06_indep_refs)
DATA = [
    ("Pr/Nd",  24, 65, 23),
    ("Tb/Dy",   8, 65, 23),
    ("Nd/Dy",  11, 78, 26),
    ("La/Ce",   5, 67, 23),
    ("Eu/Gd",   1, 75, 26),
    ("Gd/Tb",   1, 65, 23),
    ("Er/Ho",  23, 62, 21),
    ("Sm/Eu",   1, 77, 26),
    ("Tm/Yb",   0, 57, 20),
    ("La/Nd",  12, 79, 26),
    ("Nd/Sm",   0, 79, 26),
    ("Dy/Ho",   0, 63, 21),
]

# 机制清晰度（0–5）：基于文献量与本项目已读证据
MECHANISM = {
    "Pr/Nd": 5,   # 相邻最难，机制研究最多（D2EHPA/EHEHPA/离子液体）
    "Tb/Dy": 4,
    "Nd/Dy": 5,   # 本项目主用对，证据最厚
    "La/Ce": 3,
    "Eu/Gd": 4,   # 近简并，但有专门研究
    "Gd/Tb": 3,
    "Er/Ho": 3,
    "Sm/Eu": 4,
    "Tm/Yb": 2,
    "La/Nd": 4,
    "Nd/Sm": 4,
    "Dy/Ho": 3,
}

# 工业相关性（0–5）
INDUSTRY = {
    "Pr/Nd": 5,   # NdFeB 磁体必须先分 Pr/Nd
    "Tb/Dy": 4,   # 重稀土，磁体添加剂
    "Nd/Dy": 4,
    "La/Ce": 2,   # 相对易分，工业上不是瓶颈
    "Eu/Gd": 2,
    "Gd/Tb": 3,
    "Er/Ho": 2,
    "Sm/Eu": 3,
    "Tm/Yb": 2,
    "La/Nd": 3,
    "Nd/Sm": 4,
    "Dy/Ho": 3,
}

WEIGHTS = {
    "data_volume": 0.30,
    "paired_data": 0.20,
    "doi_count": 0.15,
    "mechanism": 0.15,
    "challenge": 0.10,
    "industry": 0.10,
}


def score_pair(row):
    pair, d01, r06, refs = row[:, :4] if False else (row[0], row[1], row[2], row[3])
    # 1 数据量：用 max(单源配对) 的分位映射到 0–5
    maxp = max(d01, r06)
    data_volume = min(5.0, maxp / 16.0)   # 80 对 => 5
    # 2 配对数据：以**独立 ref 数**为准（反虚高），20 个 => 5
    paired = min(5.0, refs / 4.0)
    # 3 DOI 数：R06 的独立 ref（同一数字，但语义不同）
    doi_count = min(5.0, refs / 5.0)      # 25 => 5
    # 4 机制清晰度
    mechanism = float(MECHANISM.get(pair, 2))
    # 5 科学挑战性：相邻对最难 => 5
    adjacent = {"Pr/Nd": 5, "Tb/Dy": 5, "La/Ce": 5, "Eu/Gd": 5, "Gd/Tb": 5,
                "Er/Ho": 5, "Sm/Eu": 5, "Tm/Yb": 5, "Dy/Ho": 5,
                "Nd/Dy": 3, "La/Nd": 2, "Nd/Sm": 3}
    challenge = float(adjacent.get(pair, 3))
    # 6 工业
    industry = float(INDUSTRY.get(pair, 2))
    return {
        "pair": pair,
        "d01_pairs": d01,
        "r06_pairs": r06,
        "r06_indep_refs": refs,
        "s_data_volume": round(data_volume, 2),
        "s_paired_data": round(paired, 2),
        "s_doi_count": round(doi_count, 2),
        "s_mechanism": mechanism,
        "s_challenge": challenge,
        "s_industry": industry,
    }


def total(s, w):
    """权重键名 -> 评分字段名的映射"""
    M = {"data_volume": "s_data_volume", "paired_data": "s_paired_data",
         "doi_count": "s_doi_count", "mechanism": "s_mechanism",
         "challenge": "s_challenge", "industry": "s_industry"}
    return round(sum(s[M[k]] * w[k] for k in w), 4)


def main():
    os.makedirs(P02, exist_ok=True)
    scored = [score_pair(r) for r in DATA]

    base = {}
    for s in scored:
        base[s["pair"]] = total(s, WEIGHTS)
    rank_base = {p: i + 1 for i, (p, _) in enumerate(
        sorted(base.items(), key=lambda x: -x[1]))}

    for s in scored:
        s["S_base"] = base[s["pair"]]
        s["rank_base"] = rank_base[s["pair"]]

    # ---- 权重敏感性：每项 ±50% ----
    variants = []
    for k in WEIGHTS:
        for f in (0.5, 1.5):
            w = dict(WEIGHTS)
            w[k] = WEIGHTS[k] * f
            tot = sum(w.values())
            w = {kk: vv / tot for kk, vv in w.items()}
            variants.append((f"{k}×{f}", w))

    sens_rows = []
    ranks = {s["pair"]: [] for s in scored}
    for name, w in variants:
        tot = {s["pair"]: total(s, w) for s in scored}
        order = sorted(tot.items(), key=lambda x: -x[1])
        for i, (p, v) in enumerate(order):
            ranks[p].append(i + 1)
            sens_rows.append({"variant": name, "pair": p,
                              "S": round(v, 4), "rank": i + 1})

    # ---- 排名稳定性 ----
    print("=" * 92)
    print("P02 权重敏感性分析（12 个变体：6 项 × ±50%）")
    print("=" * 92)
    print(f"{'金属对':9}{'S_base':>9}{'基准排名':>9}{'最差排名':>9}{'最好排名':>9}{'排名波动':>9}{'稳定?':>8}")
    print("-" * 66)
    for s in sorted(scored, key=lambda x: -x["S_base"]):
        p = s["pair"]
        r = ranks[p]
        spread = max(r) - min(r)
        stable = "稳定" if spread <= 2 else ("波动" if spread <= 5 else "**不稳**")
        print(f"{p:9}{s['S_base']:>9.3f}{rank_base[p]:>9}{max(r):>9}{min(r):>9}{spread:>9}{stable:>8}")

    # ---- 输出 ----
    keys = ["pair", "d01_pairs", "r06_pairs", "r06_indep_refs",
            "s_data_volume", "s_paired_data", "s_doi_count",
            "s_mechanism", "s_challenge", "s_industry", "S_base", "rank_base"]
    dst = os.path.join(P02, "METAL_PAIR_COMPARISON.csv")
    with open(dst, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, quoting=csv.QUOTE_ALL,
                           extrasaction="ignore")
        w.writeheader()
        for s in sorted(scored, key=lambda x: -x["S_base"]):
            w.writerow(s)

    dst2 = os.path.join(P02, "WEIGHT_SENSITIVITY.csv")
    with open(dst2, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["variant", "pair", "S", "rank"],
                           quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(sens_rows)

    print()
    print("权重（基准）：", {k: round(v, 2) for k, v in WEIGHTS.items()})
    print(f"\n→ {dst}")
    print(f"→ {dst2}")

    # 前 3 名在 12 个变体里进前 3 的次数
    print("\n=== 稳健性：前 3 名在 12 个变体中进入前 3 的次数 ===")
    top3 = [p for p, _ in sorted(base.items(), key=lambda x: -x[1])[:5]]
    for p in top3:
        cnt = sum(1 for name, w in variants
                  if sorted(((s["pair"], total(s, w)) for s in scored),
                            key=lambda x: -x[1])[:3] and
                  p in [x[0] for x in sorted(((s["pair"], total(s, w)) for s in scored),
                                             key=lambda x: -x[1])[:3]])
        print(f"  {p:9} {cnt}/12")


if __name__ == "__main__":
    main()
